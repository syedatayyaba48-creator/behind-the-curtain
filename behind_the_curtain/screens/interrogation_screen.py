"""
interrogation_screen.py - Question the witnesses.

Each witness's dialogue is a BINARY TREE. Asking question A moves to the
left child, question B to the right child. A leaf ends that line of
questioning. "Go back a question" pops the previous node off a STACK
(backtracking), and "Start over" returns to the root. The small tree on
the right shows which answers you have heard (gold) and where you are (red).
"""

import pygame

from screens.base_screen import Screen
from support import theme
from support.button import Button

TREE_TOP = 188
LEVEL_GAP = 84
FIRST_SPREAD = 68


class InterrogationScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        self.ask_a = Button("", (350, 432, 560, 46), size=17)
        self.ask_b = Button("", (350, 486, 560, 46), size=17)
        self.go_back = Button("Go back a question", (350, 576, 270, 44), "quiet", 18)
        self.start_over = Button("Start over", (640, 576, 270, 44), "quiet", 18)
        self.back = Button("Back", (24, 652, 150, 48), "quiet")
        self.conversation = None
        witnesses = app.investigation.case.witnesses
        if witnesses.size > 0:
            self.conversation = app.investigation.talk_to(witnesses.get(0).witness_id)

    def witness_card(self, number):
        return pygame.Rect(40, 140 + number * 124, 258, 112)

    # ----- input -----

    def handle_event(self, event):
        if self.back.is_clicked(event):
            self.app.go_back()
            return
        if self.conversation is None:
            return
        if self.ask_a.is_clicked(event):
            self.ask("a")
        elif self.ask_b.is_clicked(event):
            self.ask("b")
        elif self.go_back.is_clicked(event):
            self.conversation.go_back()
        elif self.start_over.is_clicked(event):
            self.conversation.restart()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            witnesses = self.app.investigation.case.witnesses
            for number in range(witnesses.size):
                if self.witness_card(number).collidepoint(event.pos):
                    witness = witnesses.get(number)
                    self.conversation = self.app.investigation.talk_to(witness.witness_id)

    def ask(self, side):
        investigation = self.app.investigation
        line = investigation.ask_question(self.conversation, side)
        if line is None:
            return
        for evidence in investigation.just_found:
            self.app.notify("New evidence: " + evidence.name)

    # ----- drawing -----

    def draw(self, surface):
        theme.draw_background(surface, "backgrounds/desk.png", theme.DARK_WOOD)
        top = pygame.Rect(24, 16, 1232, 76)
        theme.draw_panel(surface, top)
        theme.draw_text(surface, "INTERROGATION ROOM", 28, theme.OLD_GOLD, (48, 26), bold=True)
        theme.draw_text(surface, "Each answer opens two new questions: a binary tree. "
                        "Going back uses a stack.", 17, theme.CREAM, (48, 62), "sans")
        self.draw_witnesses(surface)
        if self.conversation is None:
            theme.draw_text(surface, "Nobody to question in this case.", 20, theme.CREAM, (350, 130), "sans")
        else:
            self.draw_conversation(surface)
            self.draw_tree_map(surface)
        self.back.draw(surface)

    def draw_witnesses(self, surface):
        panel = pygame.Rect(24, 108, 290, 530)
        theme.draw_panel(surface, panel)
        theme.draw_text(surface, "WITNESSES", 15, theme.OLD_GOLD, (40, 118), "sans", True)
        witnesses = self.app.investigation.case.witnesses
        for number in range(witnesses.size):
            witness = witnesses.get(number)
            card = self.witness_card(number)
            chosen = self.conversation is not None and self.conversation.witness is witness
            theme.draw_paper(surface, card, theme.BLOOD_RED if chosen else theme.OLD_GOLD)
            if chosen:
                pygame.draw.rect(surface, theme.BLOOD_RED, card, width=4, border_radius=6)
            theme.draw_portrait(surface, pygame.Rect(card.left + 10, card.top + 12, 70, 88),
                                witness.photo, witness.name)
            theme.draw_text(surface, witness.name, 19, theme.INK, (card.left + 92, card.top + 12), bold=True)
            theme.draw_wrapped(surface, witness.role, 14, theme.FADED_INK,
                               pygame.Rect(card.left + 92, card.top + 40, 156, 36), "sans")
            heard = self.app.investigation.conversations.get(witness.witness_id)
            count = 0
            if heard is not None:
                count = heard.heard_count()
            theme.draw_text(surface, f"heard {count} of {witness.tree.size()}", 14, theme.BLOOD_RED,
                            (card.left + 92, card.bottom - 24), "sans", True)

    def draw_conversation(self, surface):
        conversation = self.conversation
        line = conversation.current.value
        sheet = pygame.Rect(330, 108, 600, 530)
        theme.draw_paper(surface, sheet)
        theme.draw_text(surface, "QUESTIONING " + conversation.witness.name.upper(), 15,
                        theme.FADED_INK, (350, 124), "sans", True)
        if line.ask == "":
            asked = "Opening statement"
        else:
            asked = "You asked: " + line.ask
        theme.draw_wrapped(surface, asked, 18, theme.BLOOD_RED, pygame.Rect(350, 150, 560, 44), "sans", True)
        bubble = pygame.Rect(350, 200, 560, 196)
        pygame.draw.polygon(surface, (250, 246, 236), [(380, bubble.bottom - 2), (372, bubble.bottom + 22),
                                                         (420, bubble.bottom - 2)])
        pygame.draw.rect(surface, (250, 246, 236), bubble, border_radius=14)
        pygame.draw.rect(surface, theme.FADED_INK, bubble, width=2, border_radius=14)
        theme.draw_wrapped(surface, line.line, 20, theme.INK, bubble.inflate(-36, -32))
        if line.reveals is not None:
            evidence = self.app.investigation.case.evidence.get(line.reveals)
            theme.draw_text(surface, "This answer proves: " + evidence.name, 15, theme.BLOOD_RED,
                            (910, 404), "sans", True, "right")
        self.update_question(self.ask_a, "A", conversation.question("a"))
        self.update_question(self.ask_b, "B", conversation.question("b"))
        if conversation.is_finished():
            theme.draw_wrapped(surface, "No more questions down this path. Go back a question, "
                               "or start over.", 18, theme.FADED_INK, pygame.Rect(350, 440, 560, 60), "sans")
        else:
            self.ask_a.draw(surface)
            self.ask_b.draw(surface)
        self.go_back.enabled = not conversation.earlier.is_empty()
        self.start_over.enabled = not conversation.earlier.is_empty()
        self.go_back.draw(surface)
        self.start_over.draw(surface)

    def update_question(self, button, letter, question):
        button.enabled = question != ""
        button.label = letter + ":  " + question

    def draw_tree_map(self, surface):
        panel = pygame.Rect(946, 108, 310, 530)
        theme.draw_panel(surface, panel)
        theme.draw_text(surface, "QUESTION TREE", 15, theme.OLD_GOLD, (962, 118), "sans", True)
        theme.draw_text(surface, "left = A    right = B", 14, theme.MUTED, (962, 142), "sans")
        path = self.conversation.path()
        root = self.conversation.witness.tree.root
        self.draw_tree_node(surface, root, panel.centerx, TREE_TOP, FIRST_SPREAD, path)
        conversation = self.conversation
        theme.draw_text(surface, f"Heard {conversation.heard_count()} of {conversation.line_count()} answers",
                        17, theme.CREAM, (962, 452), "sans", True)
        steps = ""
        for line in path:
            if steps != "":
                steps += " > "
            steps += line.code
        theme.draw_wrapped(surface, "Path on the stack: " + steps, 15, theme.CREAM,
                           pygame.Rect(962, 480, 280, 44), "sans")
        theme.draw_wrapped(surface, "Gold = heard, red ring = you are here. A leaf ends "
                           "that line of questioning.", 14, theme.MUTED, pygame.Rect(962, 540, 280, 80), "sans")

    def draw_tree_node(self, surface, node, x, y, spread, path):
        """Draw a node's branches, then the node itself (recursion: each
        child draws its own subtree, half as wide)."""
        children = ((node.left, x - spread), (node.right, x + spread))
        for child, child_x in children:
            if child is None:
                continue
            color = theme.BLOOD_RED if path.contains(child.value) else theme.MUTED
            pygame.draw.line(surface, color, (x, y), (child_x, y + LEVEL_GAP), 3)
            self.draw_tree_node(surface, child, child_x, y + LEVEL_GAP, spread // 2, path)
        heard = self.conversation.heard.contains(node.value.code)
        fill = theme.OLD_GOLD if heard else theme.SLATE
        pygame.draw.circle(surface, fill, (x, y), 14)
        pygame.draw.circle(surface, theme.CREAM if heard else theme.MUTED, (x, y), 14, 2)
        if node is self.conversation.current:
            pygame.draw.circle(surface, theme.BLOOD_RED, (x, y), 20, 4)
