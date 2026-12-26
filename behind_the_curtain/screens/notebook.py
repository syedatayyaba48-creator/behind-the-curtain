"""
notebook.py - Your notebook and the trail of everything you did.

Notes tab   the notebook is a DEQUE: you can add or tear out a note at
            either end (top = newest, bottom = oldest). Torn-out notes go
            on a STACK, so "Put back" undoes the latest tear-out first.
Trail tab   every action so far, oldest first, walked from the head of a
            singly linked list.

Scroll with the mouse wheel.
"""

import pygame

from game.investigation import NOTEBOOK_SIZE
from screens.base_screen import Screen
from support import theme
from support.button import Button
from support.text_box import TextBox

PAPER_AREA = pygame.Rect(24, 108, 860, 530)
WRITING_AREA = pygame.Rect(96, 148, 768, 476)
LINE_HEIGHT = 28        # one written line per ruled line


class NotebookScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        self.notes_tab = Button("Notes", (962, 26, 130, 40), size=19)
        self.trail_tab = Button("Trail", (1104, 26, 130, 40), "quiet", 19)
        self.add_top = Button("Add at the top", (920, 186, 316, 44), size=19)
        self.add_bottom = Button("Add at the bottom", (920, 238, 316, 44), "quiet", 19)
        self.tear_top = Button("Tear out the top note", (920, 326, 316, 44), "danger", 19)
        self.tear_bottom = Button("Tear out the bottom note", (920, 378, 316, 44), "danger", 19)
        self.put_back = Button("Put back the last torn note", (920, 466, 316, 44), "quiet", 19)
        self.writing = TextBox((190, 652, 694, 48), "Write a note, then press Enter", 56)
        self.back = Button("Back", (24, 652, 150, 48), "quiet")
        self.showing_trail = False
        self.first = 0              # index of the first line shown (for scrolling)

    def handle_event(self, event):
        if self.back.is_clicked(event):
            self.app.go_back()
        elif self.notes_tab.is_clicked(event):
            self.switch(False)
        elif self.trail_tab.is_clicked(event):
            self.switch(True)
        elif event.type == pygame.MOUSEWHEEL:
            self.scroll(-event.y)
        elif not self.showing_trail:
            self.handle_notes_event(event)

    def handle_notes_event(self, event):
        investigation = self.app.investigation
        if self.writing.handle_event(event) or self.add_top.is_clicked(event):
            self.write(True)
        elif self.add_bottom.is_clicked(event):
            self.write(False)
        elif self.tear_top.is_clicked(event):
            self.tear(True)
        elif self.tear_bottom.is_clicked(event):
            self.tear(False)
        elif self.put_back.is_clicked(event):
            if investigation.undo_tear():
                self.app.notify("The note is back in the notebook.")

    def switch(self, trail):
        self.showing_trail = trail
        self.first = 0
        if trail:
            self.notes_tab.style = "quiet"
            self.trail_tab.style = "normal"
            self.first = max(0, self.app.investigation.trail.size - 14)   # show the latest actions
        else:
            self.notes_tab.style = "normal"
            self.trail_tab.style = "quiet"

    def scroll(self, amount):
        investigation = self.app.investigation
        count = len(investigation.notebook)
        if self.showing_trail:
            count = investigation.trail.size
        self.first = max(0, min(self.first + amount, count - 1))

    def write(self, at_top):
        text = self.writing.text.strip()
        if text == "":
            self.app.notify("Type a note first.")
            return
        if at_top:
            self.app.investigation.add_note(text)
            self.first = 0
        elif not self.app.investigation.add_note_at_back(text):
            self.app.notify(f"The notebook is full ({NOTEBOOK_SIZE} notes). Tear one out first.")
            return
        self.writing.text = ""

    def tear(self, from_top):
        text = self.app.investigation.tear_out(from_top)
        if text is None:
            self.app.notify("The notebook is empty.")
        else:
            self.app.notify("Torn out: " + shorten(text, 50))

    # ----- drawing -----

    def draw(self, surface):
        investigation = self.app.investigation
        theme.draw_background(surface, "backgrounds/desk.png", theme.DARK_WOOD)
        top = pygame.Rect(24, 16, 1232, 76)
        theme.draw_panel(surface, top)
        theme.draw_text(surface, "NOTEBOOK", 28, theme.OLD_GOLD, (48, 26), bold=True)
        if self.showing_trail:
            subtitle = "The trail: every action you took, in order (a singly linked list)."
        else:
            subtitle = "Newest note at the top. A deque lets you add and remove at both ends."
        theme.draw_text(surface, subtitle, 17, theme.CREAM, (48, 62), "sans")
        self.notes_tab.draw(surface)
        self.trail_tab.draw(surface)
        self.draw_paper(surface)
        if self.showing_trail:
            self.draw_lines(surface, investigation.trail, True)
        else:
            self.draw_lines(surface, investigation.notebook, False)
        self.draw_side_panel(surface, investigation)
        self.back.draw(surface)
        if not self.showing_trail:
            self.writing.draw(surface)

    def draw_paper(self, surface):
        theme.draw_paper(surface, PAPER_AREA)
        for y in range(WRITING_AREA.top + LINE_HEIGHT - 2, PAPER_AREA.bottom - 8, LINE_HEIGHT):
            pygame.draw.line(surface, (190, 196, 214), (PAPER_AREA.left + 8, y), (PAPER_AREA.right - 8, y), 1)
        pygame.draw.line(surface, (196, 110, 110), (80, PAPER_AREA.top + 4), (80, PAPER_AREA.bottom - 4), 2)

    def draw_lines(self, surface, lines, numbered):
        """Draw the notes (or trail) from line number `first`. Lines that run
        past the bottom of the page are cut off: scroll to see them."""
        count = 0
        for text in lines:
            count += 1
        if count == 0:
            empty = "No actions yet." if numbered else "The notebook is empty."
            theme.draw_text(surface, empty, 20, theme.FADED_INK, (WRITING_AREA.left, WRITING_AREA.top), "sans")
            return
        gap = LINE_HEIGHT - theme.font(18, "sans").get_height()
        surface.set_clip(WRITING_AREA)
        y = WRITING_AREA.top
        number = 0
        last_shown = 0
        for text in lines:
            number += 1
            if number <= self.first or y > WRITING_AREA.bottom:
                continue
            label = str(number) + "." if numbered else "-"
            theme.draw_text(surface, label, 17, theme.BLOOD_RED, (WRITING_AREA.left - 4, y), "sans", True, "right")
            box = pygame.Rect(WRITING_AREA.left + 6, y, WRITING_AREA.width - 10, 400)
            y = theme.draw_wrapped(surface, text, 18, theme.INK, box, "sans", gap=gap)
            last_shown = number
        surface.set_clip(None)
        shown = f"lines {self.first + 1}-{last_shown} of {count}"
        if count > last_shown - self.first:
            shown += "   (scroll for more)"
        theme.draw_text(surface, shown, 14, theme.FADED_INK, (PAPER_AREA.right - 18, PAPER_AREA.top + 12),
                        "sans", align="right")

    def draw_side_panel(self, surface, investigation):
        panel = pygame.Rect(900, 108, 356, 530)
        theme.draw_panel(surface, panel)
        if self.showing_trail:
            theme.draw_text(surface, "THE TRAIL", 16, theme.OLD_GOLD, (920, 124), "sans", True)
            text = ("Each action is a node that links to the next one. Walking the list from "
                    "the head replays your investigation in order. Adding at the tail is "
                    f"O(1).\n\nActions so far: {investigation.trail.size}")
            theme.draw_wrapped(surface, text, 17, theme.CREAM, pygame.Rect(920, 156, 316, 460), "sans")
            return
        theme.draw_text(surface, f"NOTES  ({len(investigation.notebook)} of {NOTEBOOK_SIZE})",
                        16, theme.OLD_GOLD, (920, 124), "sans", True)
        theme.draw_text(surface, "Write in the box below the page, then:", 14, theme.MUTED, (920, 156), "sans")
        self.add_top.draw(surface)
        self.add_bottom.draw(surface)
        theme.draw_text(surface, "TEAR OUT", 16, theme.OLD_GOLD, (920, 298), "sans", True)
        empty = investigation.notebook.is_empty()
        self.tear_top.enabled = not empty
        self.tear_bottom.enabled = not empty
        self.tear_top.draw(surface)
        self.tear_bottom.draw(surface)
        theme.draw_text(surface, f"UNDO  (torn notes on the stack: {len(investigation.torn_notes)})",
                        16, theme.OLD_GOLD, (920, 438), "sans", True)
        self.put_back.enabled = not investigation.torn_notes.is_empty()
        self.put_back.draw(surface)
        text = ("Torn-out notes go on a stack, so the last one torn out is the first "
                "put back. When the notebook is full, a new note at the top pushes the "
                "oldest one off the bottom.")
        theme.draw_wrapped(surface, text, 15, theme.MUTED, pygame.Rect(920, 528, 316, 104), "sans")


def shorten(text, most):
    if len(text) <= most:
        return text
    return text[:most - 3] + "..."
