"""
accusation_screen.py - Build an accusation and make it.

  1. pick a suspect on the left
  2. click a slot (motive, means or opportunity), then click a clue to put
     it there (the next empty slot is selected for you)
  3. Undo steps back one change (the Accusation keeps a Stack of earlier
     versions), Clear empties everything
  4. Make the accusation: the rules in game/accusation.py decide the verdict
"""

import pygame

from game.accusation import Accusation, slot_names
from screens.base_screen import Screen
from support import theme
from support.button import Button

SLOT_HINTS = ("why they did it", "how they could do it", "when and where they had the chance")
CARD_WIDTH = 100
CARD_HEIGHT = 146
CARDS_PER_ROW = 8
CARDS_PER_PAGE = 16     # two rows; "More clues" turns the page if you have more


class AccusationScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        self.accusation = Accusation()
        self.slot = slot_names().get(0)     # the slot the next clue goes into
        self.verdict = None                 # the verdict on show, if any
        self.back = Button("Back", (344, 646, 140, 50), "quiet")
        self.undo = Button("Undo", (496, 646, 140, 50), "quiet")
        self.clear = Button("Clear", (648, 646, 140, 50), "quiet")
        self.accuse = Button("Make the accusation", (936, 646, 320, 50), "danger")
        self.carry_on = Button("Continue", (520, 476, 240, 50))
        self.more = Button("More clues >", (1100, 284, 140, 26), "quiet", 15)
        self.page = 0

    # ----- where things are -----

    def suspect_rect(self, position):
        """Rows shrink when a case has more than five suspects."""
        step = min(92, 460 // self.app.investigation.case.suspects.count())
        return pygame.Rect(36, 64 + position * step, 276, step - 8)

    def slot_rect(self, position):
        return pygame.Rect(344 + position * 308, 24, 296, 236)

    def card_rect(self, position):
        """Where a clue goes on the page: `position` counts from the page's first card."""
        row = position // CARDS_PER_ROW
        column = position % CARDS_PER_ROW
        return pygame.Rect(364 + column * (CARD_WIDTH + 10), 314 + row * (CARD_HEIGHT + 6),
                           CARD_WIDTH, CARD_HEIGHT)

    def page_range(self):
        """Inventory positions on the page on show: from `first` up to (not
        including) `last`."""
        first = self.page * CARDS_PER_PAGE
        last = min(first + CARDS_PER_PAGE, self.app.investigation.inventory.count())
        return first, last

    # ----- input -----

    def handle_event(self, event):
        if self.verdict is not None:
            if self.carry_on.is_clicked(event):
                self.close_verdict()
            return
        if self.back.is_clicked(event):
            self.app.go_back()
        elif self.undo.is_clicked(event):
            if self.accusation.undo():
                self.select_next_empty_slot()
            else:
                self.app.notify("Nothing to undo.")
        elif self.clear.is_clicked(event):
            self.accusation.clear()
            self.slot = slot_names().get(0)
        elif self.accuse.is_clicked(event):
            self.verdict = self.app.investigation.accuse(self.accusation)
        elif self.more.is_clicked(event):
            self.page += 1
            if self.page * CARDS_PER_PAGE >= self.app.investigation.inventory.count():
                self.page = 0                       # back to the first page
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.click(event.pos)

    def click(self, position):
        investigation = self.app.investigation
        suspects = investigation.case.suspects
        for number in range(suspects.count()):
            suspect = suspects.in_order.get(number)
            if self.suspect_rect(number).collidepoint(position):
                if investigation.is_cleared(suspect.suspect_id):
                    self.app.notify(suspect.name + " has already been cleared.")
                else:
                    self.accusation.choose_suspect(suspect.suspect_id)
        names = slot_names()
        for number in range(names.size):
            if self.slot_rect(number).collidepoint(position):
                self.slot = names.get(number)
        inventory = investigation.inventory
        first, last = self.page_range()
        for number in range(first, last):
            if self.card_rect(number - first).collidepoint(position):
                self.accusation.attach(self.slot, inventory.items.get(number).evidence_id)
                self.select_next_empty_slot()

    def select_next_empty_slot(self):
        missing = self.accusation.missing_slots()
        if missing.size > 0:
            self.slot = missing.get(0)

    def close_verdict(self):
        verdict = self.verdict
        self.verdict = None
        if verdict.outcome == "solved" or verdict.case_failed:
            self.app.open_result()
        elif verdict.outcome != "rejected":
            self.app.go_back()          # back to the hub to keep investigating

    # ----- drawing -----

    def draw(self, surface):
        investigation = self.app.investigation
        theme.draw_background(surface, "backgrounds/desk.png", theme.DARK_WOOD)
        self.draw_suspects(surface, investigation)
        self.draw_slots(surface, investigation)
        self.draw_evidence(surface, investigation)
        self.undo.enabled = self.accusation.can_undo()
        for button in (self.back, self.undo, self.clear, self.accuse):
            button.draw(surface)
        theme.draw_text(surface, f"Tries left: {investigation.tries_left()}", 20, theme.CREAM,
                        (920, 658), "sans", True, "right")
        if self.verdict is not None:
            self.draw_verdict(surface)

    def draw_suspects(self, surface, investigation):
        theme.draw_panel(surface, pygame.Rect(24, 24, 300, 672))
        theme.draw_text(surface, "ACCUSE WHO?", 15, theme.OLD_GOLD, (44, 38), "sans", True)
        suspects = investigation.case.suspects
        for number in range(suspects.count()):
            suspect = suspects.in_order.get(number)
            row = self.suspect_rect(number)
            cleared = investigation.is_cleared(suspect.suspect_id)
            if suspect.suspect_id == self.accusation.suspect_id:
                pygame.draw.rect(surface, theme.BLOOD_RED, row, border_radius=8)
                pygame.draw.rect(surface, theme.OLD_GOLD, row, width=2, border_radius=8)
            elif row.collidepoint(pygame.mouse.get_pos()) and not cleared:
                pygame.draw.rect(surface, theme.MUTED, row, width=1, border_radius=8)
            theme.draw_portrait(surface, pygame.Rect(row.left + 8, row.top + 6, 56, row.height - 12),
                                suspect.photo, suspect.name)
            color = theme.MUTED if cleared else theme.CREAM
            theme.draw_text(surface, suspect.name, 19, color, (row.left + 76, row.top + 14), bold=True)
            theme.draw_text(surface, suspect.role, 13, theme.MUTED, (row.left + 76, row.top + 42), "sans")
            if cleared:
                theme.draw_stamp(surface, "CLEARED", (row.right - 52, row.bottom - 16), theme.GREEN, 12)
        self.draw_history(surface, investigation)

    def draw_history(self, surface, investigation):
        theme.draw_text(surface, "PAST ACCUSATIONS (latest first)", 13, theme.OLD_GOLD, (44, 538), "sans", True)
        past = []
        for verdict in investigation.rules.history:     # the Stack runs oldest to newest
            past.append(verdict)
        if len(past) == 0:
            theme.draw_text(surface, "none yet", 15, theme.MUTED, (44, 562), "sans")
        y = 562
        for verdict in reversed(past):
            suspect = investigation.case.suspects.get(verdict.accusation.suspect_id)
            theme.draw_text(surface, f"{suspect.name}: {verdict.outcome}", 15, theme.CREAM, (44, y), "sans")
            y += 24

    def draw_slots(self, surface, investigation):
        names = slot_names()
        for number in range(names.size):
            slot = names.get(number)
            box = self.slot_rect(number)
            theme.draw_panel(surface, box, 235, theme.OLD_GOLD if slot == self.slot else theme.MUTED)
            if slot == self.slot:
                pygame.draw.rect(surface, theme.OLD_GOLD, box, width=4, border_radius=10)
            theme.draw_text(surface, slot.upper(), 18, theme.OLD_GOLD, (box.left + 16, box.top + 14), "sans", True)
            theme.draw_text(surface, SLOT_HINTS[number], 13, theme.MUTED, (box.left + 16, box.top + 40), "sans")
            evidence = investigation.inventory.get(self.accusation.get(slot))
            if evidence is None:
                theme.draw_wrapped(surface, "Click here, then pick a clue below.", 16, theme.MUTED,
                                   pygame.Rect(box.left + 16, box.top + 110, box.width - 32, 60), "sans")
            else:
                theme.draw_clue_picture(surface, pygame.Rect(box.left + 16, box.top + 66, box.width - 32, 100),
                                        evidence)
                theme.draw_wrapped(surface, evidence.evidence_id + "  " + evidence.name, 17, theme.CREAM,
                                   pygame.Rect(box.left + 16, box.top + 174, box.width - 32, 52), bold=True)

    def draw_evidence(self, surface, investigation):
        panel = pygame.Rect(344, 276, 912, 350)
        theme.draw_panel(surface, panel)
        theme.draw_text(surface, f"YOUR EVIDENCE  -  click a clue to put it in the {self.slot.upper()} slot",
                        15, theme.OLD_GOLD, (364, 290), "sans", True)
        inventory = investigation.inventory
        self.more.enabled = inventory.count() > CARDS_PER_PAGE
        if self.more.enabled:
            self.more.draw(surface)
        mouse = pygame.mouse.get_pos()
        first, last = self.page_range()
        for number in range(first, last):
            evidence = inventory.items.get(number)
            card = self.card_rect(number - first)
            if card.collidepoint(mouse):
                card = card.move(0, -4)
            pygame.draw.rect(surface, theme.PAPER, card, border_radius=6)
            used = False
            for slot in slot_names():
                if self.accusation.get(slot) == evidence.evidence_id:
                    used = True
            pygame.draw.rect(surface, theme.OLD_GOLD if used else theme.PAPER_SHADE, card, width=3, border_radius=6)
            theme.draw_clue_picture(surface, pygame.Rect(card.left + 6, card.top + 6, card.width - 12, 56), evidence)
            theme.draw_text(surface, evidence.evidence_id, 12, theme.BLOOD_RED, (card.left + 7, card.top + 68), "sans", True)
            theme.draw_wrapped(surface, evidence.name, 14, theme.INK,
                               pygame.Rect(card.left + 7, card.top + 86, card.width - 12, 56), bold=True)

    def draw_verdict(self, surface):
        dim = pygame.Surface((theme.WIDTH, theme.HEIGHT), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 170))
        surface.blit(dim, (0, 0))
        verdict = self.verdict
        box = pygame.Rect(290, 150, 700, 400)
        theme.draw_panel(surface, box, 250)
        if verdict.outcome == "solved":
            color = (120, 180, 112)         # green
        elif verdict.outcome == "rejected":
            color = theme.OLD_GOLD
        else:
            color = (214, 96, 90)           # a red that reads well on the dark panel
        theme.draw_wrapped(surface, verdict.headline, 28, color,
                           pygame.Rect(box.left + 36, box.top + 30, box.width - 72, 80), bold=True)
        y = box.top + 112
        for line in verdict.lines:
            y = theme.draw_wrapped(surface, line, 19, theme.CREAM,
                                   pygame.Rect(box.left + 36, y, box.width - 72, 120)) + 8
        if verdict.costs_try:
            theme.draw_text(surface, f"Tries left: {verdict.tries_left}", 19, theme.OLD_GOLD,
                            (box.left + 36, box.bottom - 120), "sans", True)
        self.carry_on.draw(surface)
