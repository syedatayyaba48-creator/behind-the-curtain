"""
search_lab.py - The records computer.

  Search by name   runs a LINEAR search (records in filing order) and a
                   BINARY search (records sorted A-Z) and compares the cost
  Look up a number searches the plain BST index and the AVL index by record
                   number and compares the cost (the BST is 15 levels tall,
                   the AVL only 4)
Records that prove a clue add it to your evidence.
"""

import pygame

from dsa.array import Array
from dsa.counter import StepCounter
from screens.base_screen import Screen
from support import theme
from support.button import Button
from support.text_box import TextBox

SCREEN_GREEN = (12, 26, 22)


class SearchLabScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        self.name_box = TextBox((60, 138, 400, 46), "Type a name...")
        self.search = Button("Search", (476, 138, 150, 46))
        self.number_box = TextBox((60, 400, 200, 46), "e.g. 1010", 6, True)
        self.look_up = Button("Look up", (276, 400, 150, 46))
        self.back = Button("Back", (40, 646, 160, 50), "quiet")
        self.results = Array()
        self.heading = "Results appear here."
        self.name_costs = None      # (linear, binary) comparisons of the last name search
        self.number_costs = None    # (plain BST, AVL) comparisons of the last look-up

    def handle_event(self, event):
        if self.back.is_clicked(event):
            self.app.go_back()
            return
        if self.name_box.handle_event(event) or self.search.is_clicked(event):
            self.search_by_name()
        if self.number_box.handle_event(event) or self.look_up.is_clicked(event):
            self.look_up_number()

    def search_by_name(self):
        name = self.name_box.text.strip()
        if name == "":
            self.app.notify("Type a name to search for.")
            return
        investigation = self.app.investigation
        linear = StepCounter()
        binary = StepCounter()
        investigation.case.records.search_by_name(name, False, linear)   # measure linear search
        self.results = investigation.search_records(name, True, binary)  # the real search
        self.name_costs = (linear.comparisons, binary.comparisons)
        self.heading = f"{self.results.size} record(s) about '{name}'"
        self.announce_new_evidence()

    def look_up_number(self):
        if self.number_box.text == "":
            self.app.notify("Type a record number.")
            return
        number = int(self.number_box.text)
        records = self.app.investigation.case.records
        records.plain_index.counter.reset()
        records.balanced_index.counter.reset()
        records.look_up(number, False)                                   # measure the plain BST
        record = self.app.investigation.look_up_record(number, True)    # the real look-up (AVL)
        self.number_costs = (records.plain_index.counter.comparisons,
                             records.balanced_index.counter.comparisons)
        self.results = Array()
        if record is None:
            self.heading = f"No record number {number}"
        else:
            self.results.append(record)
            self.heading = f"Record number {number}"
        self.announce_new_evidence()

    def announce_new_evidence(self):
        for evidence in self.app.investigation.just_found:
            self.app.notify("New evidence: " + evidence.name)

    # ----- drawing -----

    def draw(self, surface):
        theme.draw_background(surface, "backgrounds/desk.png", theme.DARK_WOOD)
        monitor = pygame.Rect(24, 24, 1232, 604)
        theme.draw_shadow(surface, monitor, 6, 160, 16)
        pygame.draw.rect(surface, SCREEN_GREEN, monitor, border_radius=16)
        pygame.draw.rect(surface, theme.OLD_GOLD, monitor, width=3, border_radius=16)
        theme.draw_text(surface, "HARROW RECORDS COMPUTER  >  SEARCH LAB", 18, theme.OLD_GOLD,
                        (60, 48), "mono", True)
        records = self.app.investigation.case.records
        theme.draw_text(surface, f"{records.count()} records on file", 15, theme.MUTED, (1220, 50),
                        "mono", align="right")
        pygame.draw.line(surface, theme.OLD_GOLD, (60, 80), (1220, 80), 1)
        self.draw_name_search(surface, records)
        self.draw_number_search(surface, records)
        self.draw_results(surface)
        self.back.draw(surface)
        theme.draw_text(surface, "Tip: names turn up in suspect files, leads, notes and other records.",
                        15, theme.CREAM, (230, 664), "sans")

    def draw_name_search(self, surface, records):
        theme.draw_text(surface, "SEARCH BY NAME", 16, theme.CREAM, (60, 108), "mono", True)
        self.name_box.draw(surface)
        self.search.draw(surface)
        if self.name_costs is not None:
            most = records.count()
            draw_cost_bar(surface, "linear search, filing order", self.name_costs[0], most, 210)
            draw_cost_bar(surface, "binary search, sorted A-Z", self.name_costs[1], most, 268)
            theme.draw_text(surface, "Binary search only works because a copy is kept sorted by name.",
                            14, theme.MUTED, (60, 326), "sans")

    def draw_number_search(self, surface, records):
        theme.draw_text(surface, "LOOK UP A RECORD NUMBER", 16, theme.CREAM, (60, 370), "mono", True)
        self.number_box.draw(surface)
        self.look_up.draw(surface)
        if self.number_costs is not None:
            most = records.plain_index.height()
            draw_cost_bar(surface, f"plain BST index (height {records.plain_index.height()})",
                          self.number_costs[0], most, 472)
            draw_cost_bar(surface, f"AVL index (height {records.balanced_index.height()})",
                          self.number_costs[1], most, 530)
            theme.draw_text(surface, "Filed in number order, the plain BST is a tall stick; the AVL "
                            "tree rotates to stay short.", 14, theme.MUTED, (60, 588), "sans")

    def draw_results(self, surface):
        area = pygame.Rect(680, 108, 540, 496)
        pygame.draw.rect(surface, theme.MIDNIGHT, area, border_radius=8)
        pygame.draw.rect(surface, theme.MUTED, area, width=1, border_radius=8)
        theme.draw_text(surface, self.heading, 17, theme.OLD_GOLD, (area.left + 18, area.top + 14), "mono", True)
        y = area.top + 50
        inventory = self.app.investigation.inventory
        for record in self.results:
            theme.draw_text(surface, f"#{record.number}  {record.subject}  -  {record.kind}", 16,
                            theme.CREAM, (area.left + 18, y), "mono", True)
            y = theme.draw_wrapped(surface, record.text, 17, theme.CREAM,
                                   pygame.Rect(area.left + 18, y + 26, area.width - 36, 120), "mono") + 4
            if record.reveals is not None and inventory.has(record.reveals):
                clue = inventory.get(record.reveals)
                theme.draw_text(surface, f"EVIDENCE: {clue.evidence_id} {clue.name}", 15,
                                theme.OLD_GOLD, (area.left + 18, y), "sans", True)
                y += 26
            y += 14


def draw_cost_bar(surface, label, comparisons, most, y):
    """A labelled bar: the longer the bar, the more comparisons were needed."""
    theme.draw_text(surface, f"{label}: {comparisons} comparisons", 15, theme.CREAM, (60, y), "sans")
    track = pygame.Rect(60, y + 24, 560, 16)
    pygame.draw.rect(surface, theme.MIDNIGHT, track, border_radius=4)
    if most > 0:
        filled = track.copy()
        filled.width = max(6, min(track.width, track.width * comparisons // most))
        pygame.draw.rect(surface, theme.OLD_GOLD, filled, border_radius=4)
    pygame.draw.rect(surface, theme.MUTED, track, width=1, border_radius=4)
