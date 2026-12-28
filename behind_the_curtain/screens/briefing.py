"""
briefing.py - The case file: the story of the crime and the objective,
on a sheet of paper. Also used to re-read the briefing from the hub.
"""

import pygame

from screens.base_screen import Screen
from support import theme
from support.button import Button


class BriefingScreen(Screen):
    def __init__(self, app, entry, rereading):
        super().__init__(app)
        self.entry = entry
        self.case = entry.case
        self.rereading = rereading          # True when opened from the hub
        self.back = Button("Back", (150, 646, 170, 50), "quiet")
        self.begin = Button("Begin investigation", (880, 646, 300, 50), "danger")
        if rereading:
            self.back.label = "Back to the hub"
            self.back.rect.width = 230

    def on_enter(self):
        if self.app.has_open_case() and self.app.entry is self.entry:
            self.begin.label = "Continue investigation"
        else:
            self.begin.label = "Begin investigation"

    def handle_event(self, event):
        if self.back.is_clicked(event):
            self.app.go_back()
        elif not self.rereading and self.begin.is_clicked(event):
            if self.app.has_open_case() and self.app.entry is self.entry:
                self.app.continue_investigation()
            else:
                self.app.begin_investigation(self.entry)

    def draw(self, surface):
        case = self.case
        theme.draw_background(surface, "backgrounds/desk.png", theme.DARK_WOOD)
        sheet = pygame.Rect(150, 28, 980, 600)
        theme.draw_paper(surface, sheet)
        theme.draw_text(surface, f"CASE FILE No. {case.number}", 15, theme.FADED_INK,
                        (sheet.left + 44, sheet.top + 30), "sans", True)
        theme.draw_stamp(surface, "CONFIDENTIAL", (sheet.right - 130, sheet.top + 44), theme.BLOOD_RED, 20)
        theme.draw_text(surface, case.title, 40, theme.INK, (sheet.left + 44, sheet.top + 58), bold=True)
        theme.draw_text(surface, case.location + "   |   " + case.date, 17, theme.FADED_INK,
                        (sheet.left + 46, sheet.top + 112), "sans")
        pygame.draw.line(surface, theme.OLD_GOLD, (sheet.left + 44, sheet.top + 142),
                         (sheet.right - 44, sheet.top + 142), 2)
        y = sheet.top + 160
        for paragraph in case.briefing:
            box = pygame.Rect(sheet.left + 44, y, sheet.width - 88, 200)
            y = theme.draw_wrapped(surface, paragraph, 19, theme.INK, box) + 10
        objective = pygame.Rect(sheet.left + 44, sheet.bottom - 112, sheet.width - 88, 74)
        if y + 126 <= objective.top - 4:            # room for the suspects?
            self.draw_suspects(surface, sheet.left + 44, y + 2)
        pygame.draw.rect(surface, theme.PAPER_SHADE, objective, border_radius=4)
        pygame.draw.rect(surface, theme.BLOOD_RED, (objective.left, objective.top, 8, objective.height))
        theme.draw_text(surface, "OBJECTIVE", 15, theme.BLOOD_RED, (objective.left + 22, objective.top + 10),
                        "sans", True)
        theme.draw_wrapped(surface, case.objective, 19, theme.INK,
                           pygame.Rect(objective.left + 22, objective.top + 34, objective.width - 40, 60))
        facts = (f"{case.suspects.count()} suspects   |   {case.tries_allowed()} tries   |   "
                 f"{case.evidence.count()} clues to find")
        theme.draw_text(surface, facts, 16, theme.FADED_INK, (sheet.centerx, sheet.bottom - 30),
                        "sans", align="center")
        self.back.draw(surface)
        if not self.rereading:
            self.begin.draw(surface)

    def draw_suspects(self, surface, left, top):
        """A row of small portraits: the persons of interest."""
        theme.draw_text(surface, "PERSONS OF INTEREST", 14, theme.FADED_INK, (left, top), "sans", True)
        step = min(180, 892 // self.case.suspects.count())     # narrower with more suspects
        x = left
        for suspect in self.case.suspects:
            theme.draw_portrait(surface, pygame.Rect(x, top + 22, 56, 64), suspect.photo, suspect.name)
            theme.draw_wrapped(surface, suspect.name, 15, theme.INK,
                               pygame.Rect(x, top + 90, step - 14, 40), "sans", True)
            x += step
