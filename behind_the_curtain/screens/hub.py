"""
hub.py - The investigation hub.

  left    the tools: one button for every room of the investigation
  middle  the clue viewer: one clue at a time, Next and Back walk the
          inventory's doubly linked list (node.next / node.prev)
  right   the lead desk (circular queue of 3 folders, fed by the urgent
          priority queue and the routine queue) and the newest notes (deque)
  top     the case, the evidence count, tries left, and a Hint button: a
          hint costs points (see game/hints.py and game/scoring.py)
"""

import pygame

from game.scoring import HINT_PENALTY
from screens.base_screen import Screen
from support import audio, theme
from support.button import Button


class HubScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        self.suspects = Button("Suspects", (44, 134, 250, 44), size=20)
        self.search = Button("Search Lab", (44, 186, 250, 44), size=20)
        self.timeline = Button("Timeline Wall", (44, 238, 250, 44), size=20)
        self.interrogation = Button("Interrogation", (44, 290, 250, 44), size=20)
        self.board = Button("Evidence Board", (44, 342, 250, 44), size=20)
        self.lead_desk = Button("Lead Desk", (44, 394, 250, 44), size=20)
        self.notebook = Button("Notebook", (44, 446, 250, 44), size=20)
        self.briefing = Button("Case briefing", (44, 498, 250, 44), "quiet", 20)
        self.accuse = Button("Accuse", (44, 556, 250, 48), "danger")
        self.leave = Button("Leave case", (44, 640, 250, 46), "quiet")
        self.tools = (self.suspects, self.search, self.timeline, self.interrogation, self.board,
                      self.lead_desk, self.notebook, self.briefing, self.accuse, self.leave)
        self.previous = Button("< Back", (354, 640, 150, 46), "quiet")
        self.next = Button("Next >", (756, 640, 150, 46), "quiet")
        self.follow = Button("Follow the first lead", (962, 374, 278, 40), size=18)
        self.hint = Button(f"Hint  (-{HINT_PENALTY})", (1100, 24, 148, 44), "quiet", 18)
        self.got_it = Button("Got it", (560, 470, 160, 46), size=20)
        self.hint_text = ""         # the hint on show ("" when none)
        self.viewing = None         # the node of the clue on show
        self.seen_count = 0         # clues found when we last looked

    def on_enter(self):
        inventory = self.app.investigation.inventory
        if self.viewing is None:
            self.viewing = inventory.viewer.head
        elif inventory.count() > self.seen_count:
            self.viewing = inventory.viewer.tail    # show the newest clue
        self.seen_count = inventory.count()

    def handle_event(self, event):
        if self.hint_text != "":            # a hint card is open: only "Got it" works
            if self.got_it.is_clicked(event):
                self.hint_text = ""
            return
        if self.hint.is_clicked(event):
            self.hint_text = self.app.investigation.ask_for_hint()
            audio.play("hint")
        elif self.suspects.is_clicked(event):
            self.app.open_suspects()
        elif self.search.is_clicked(event):
            self.app.open_search_lab()
        elif self.timeline.is_clicked(event):
            self.app.open_timeline_wall()
        elif self.interrogation.is_clicked(event):
            self.app.open_interrogation()
        elif self.board.is_clicked(event):
            self.app.open_evidence_board()
        elif self.lead_desk.is_clicked(event):
            self.app.open_lead_desk()
        elif self.notebook.is_clicked(event):
            self.app.open_notebook()
        elif self.briefing.is_clicked(event):
            self.app.reread_briefing()
        elif self.accuse.is_clicked(event):
            self.app.open_accusation()
        elif self.leave.is_clicked(event):
            self.app.go_back()
        elif self.previous.is_clicked(event):
            if self.viewing is not None and self.viewing.prev is not None:
                self.viewing = self.viewing.prev
        elif self.next.is_clicked(event):
            if self.viewing is not None and self.viewing.next is not None:
                self.viewing = self.viewing.next
        elif self.follow.is_clicked(event):
            self.follow_lead()

    def follow_lead(self):
        investigation = self.app.investigation
        lead = investigation.follow_next_lead()
        if lead is None:
            self.app.notify("No leads left on the desk.")
            return
        self.app.notify("Lead followed: " + lead.title)
        self.app.announce_new_evidence()
        if investigation.just_found.size > 0:
            self.viewing = investigation.inventory.viewer.tail
            self.seen_count = investigation.inventory.count()

    # ----- drawing -----

    def draw(self, surface):
        investigation = self.app.investigation
        theme.draw_background(surface, "backgrounds/desk.png", theme.DARK_WOOD)
        self.draw_top_bar(surface, investigation)
        self.draw_tools(surface)
        self.draw_clue_viewer(surface, investigation)
        self.draw_lead_desk(surface, investigation)
        self.draw_notes(surface, investigation)
        if self.hint_text != "":
            self.draw_hint(surface)

    def draw_hint(self, surface):
        shade = pygame.Surface((theme.WIDTH, theme.HEIGHT), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 150))
        surface.blit(shade, (0, 0))
        card = pygame.Rect(390, 210, 500, 330)
        theme.draw_paper(surface, card)
        theme.draw_text(surface, "HINT", 24, theme.BLOOD_RED, (card.left + 30, card.top + 24), bold=True)
        theme.draw_text(surface, f"-{HINT_PENALTY} points. It is in your notebook too.", 14, theme.FADED_INK,
                        (card.right - 30, card.top + 32), "sans", align="right")
        theme.draw_wrapped(surface, self.hint_text, 21, theme.INK,
                           pygame.Rect(card.left + 30, card.top + 76, card.width - 60, 170))
        self.got_it.draw(surface)

    def draw_top_bar(self, surface, investigation):
        bar = pygame.Rect(24, 16, 1232, 60)
        theme.draw_panel(surface, bar)
        theme.draw_text(surface, investigation.case.title, 26, theme.OLD_GOLD, (48, 28), bold=True)
        stats = (f"Evidence {investigation.inventory.count()} of {investigation.case.evidence.count()}"
                 f"     Tries left {investigation.tries_left()}     Hints {investigation.hints_used}")
        theme.draw_text(surface, stats, 19, theme.CREAM, (1080, 34), "sans", align="right")
        self.hint.enabled = not investigation.is_over()
        self.hint.draw(surface)

    def draw_tools(self, surface):
        theme.draw_panel(surface, pygame.Rect(24, 92, 290, 612))
        theme.draw_text(surface, "TOOLS", 15, theme.OLD_GOLD, (44, 106), "sans", True)
        for button in self.tools:
            button.draw(surface)

    def draw_clue_viewer(self, surface, investigation):
        sheet = pygame.Rect(330, 92, 600, 612)
        theme.draw_paper(surface, sheet)
        theme.draw_text(surface, "EVIDENCE", 15, theme.FADED_INK, (354, 108), "sans", True)
        if self.viewing is None:
            return
        evidence = self.viewing.value
        position = investigation.inventory.items.index_of(evidence) + 1
        theme.draw_text(surface, f"{position} of {investigation.inventory.count()}", 15,
                        theme.FADED_INK, (906, 108), "sans", True, "right")
        theme.draw_clue_picture(surface, pygame.Rect(354, 136, 552, 250), evidence)
        theme.draw_text(surface, evidence.evidence_id + "   " + evidence.kind.upper(), 15,
                        theme.BLOOD_RED, (354, 402), "sans", True)
        theme.draw_text(surface, evidence.name, 30, theme.INK, (354, 424), bold=True)
        theme.draw_wrapped(surface, evidence.description, 19, theme.INK, pygame.Rect(354, 470, 552, 160))
        self.previous.enabled = self.viewing.prev is not None
        self.next.enabled = self.viewing.next is not None
        self.previous.draw(surface)
        self.next.draw(surface)

    def draw_lead_desk(self, surface, investigation):
        panel = pygame.Rect(946, 92, 310, 330)
        theme.draw_panel(surface, panel)
        theme.draw_text(surface, "LEAD DESK", 15, theme.OLD_GOLD, (966, 106), "sans", True)
        theme.draw_text(surface, "3 folders fit", 13, theme.MUTED, (1236, 108), "sans", align="right")
        desk = investigation.leads
        y = 134
        if desk.desk.is_empty():
            theme.draw_text(surface, "The desk is empty.", 17, theme.MUTED, (966, y), "sans")
        number = 0
        for lead in desk.desk:
            number += 1
            folder = pygame.Rect(962, y, 278, 62)
            pygame.draw.rect(surface, (196, 154, 82), (folder.left + 8, folder.top - 6, 60, 10), border_radius=3)
            pygame.draw.rect(surface, theme.PAPER, folder, border_radius=5)
            pygame.draw.rect(surface, theme.OLD_GOLD, folder, width=2, border_radius=5)
            theme.draw_text(surface, str(number), 18, theme.BLOOD_RED, (folder.left + 10, folder.top + 8), bold=True)
            theme.draw_wrapped(surface, lead.title, 16, theme.INK,
                               pygame.Rect(folder.left + 32, folder.top + 6, folder.width - 42, 40), bold=True)
            if lead.urgency > 0:
                theme.draw_text(surface, "urgency", 13, theme.FADED_INK, (folder.left + 32, folder.bottom - 20), "sans")
                for dot in range(lead.urgency):
                    pygame.draw.circle(surface, theme.BLOOD_RED, (folder.left + 96 + dot * 14, folder.bottom - 12), 5)
            else:
                theme.draw_text(surface, "routine", 13, theme.FADED_INK, (folder.left + 32, folder.bottom - 20), "sans")
            y += 72
        waiting = f"waiting: {len(desk.urgent)} urgent, {len(desk.routine)} routine"
        theme.draw_text(surface, waiting, 14, theme.MUTED, (966, 348), "sans")
        self.follow.enabled = not desk.desk.is_empty()
        self.follow.draw(surface)

    def draw_notes(self, surface, investigation):
        sheet = pygame.Rect(946, 438, 310, 266)
        theme.draw_paper(surface, sheet)
        theme.draw_text(surface, "NOTEBOOK  (newest first)", 14, theme.FADED_INK, (964, 452), "sans", True)
        y = 478
        for note in investigation.notebook:
            box = pygame.Rect(980, y, 260, sheet.bottom - y - 10)
            if box.height < 20:
                break
            pygame.draw.circle(surface, theme.BLOOD_RED, (968, y + 9), 3)
            y = theme.draw_wrapped(surface, note, 15, theme.INK, box, "sans") + 6
