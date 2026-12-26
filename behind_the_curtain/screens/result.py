"""
result.py - The end of a case.

Solved: page 1 replays the solution one step at a time (press Next step or
Space); page 2 explains why every innocent suspect was cleared, shows how
the investigation went and unlocks the next case.
Failed: the thief got away; try again with a fresh investigation.
(Scores and S/A/B/C ranks arrive in Phase 6.)
"""

import pygame

from screens.base_screen import Screen
from support import theme
from support.button import Button


class ResultScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        self.investigation = app.investigation
        self.case = app.investigation.case
        self.solved = app.investigation.rules.solved
        self.unlocked = None
        if self.solved:
            self.unlocked = app.cases.mark_solved(self.case.case_id)
        self.steps_shown = 1
        self.page = 1
        self.next_step = Button("Next step", (880, 646, 260, 50))
        self.case_select = Button("Case select", (140, 646, 220, 50), "quiet")
        self.menu = Button("Main menu", (376, 646, 200, 50), "quiet")
        self.retry = Button("Try again", (880, 646, 260, 50), "danger")

    def handle_event(self, event):
        if self.case_select.is_clicked(event):
            self.app.back_to_case_select()
        elif self.menu.is_clicked(event):
            self.app.open_main_menu()
        elif not self.solved and self.retry.is_clicked(event):
            self.app.restart_case()
        elif self.solved and self.page == 1:
            space = event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE
            if self.next_step.is_clicked(event) or space:
                self.reveal_next()

    def reveal_next(self):
        if self.steps_shown < self.case.solution.steps.size:
            self.steps_shown += 1
        else:
            self.page = 2

    def draw(self, surface):
        theme.draw_background(surface, "backgrounds/desk.png", theme.DARK_WOOD)
        sheet = pygame.Rect(140, 28, 1000, 600)
        theme.draw_paper(surface, sheet)
        if not self.solved:
            self.draw_failed(surface, sheet)
        elif self.page == 1:
            self.draw_replay(surface, sheet)
        else:
            self.draw_innocents(surface, sheet)
        self.case_select.draw(surface)
        self.menu.draw(surface)

    def draw_header(self, surface, sheet, stamp, color):
        theme.draw_stamp(surface, stamp, (sheet.right - 150, sheet.top + 52), color, 26)
        theme.draw_text(surface, self.case.title, 34, theme.INK, (sheet.left + 44, sheet.top + 34), bold=True)
        pygame.draw.line(surface, theme.OLD_GOLD, (sheet.left + 44, sheet.top + 92),
                         (sheet.right - 44, sheet.top + 92), 2)

    def draw_replay(self, surface, sheet):
        self.draw_header(surface, sheet, "CASE SOLVED", theme.GREEN)
        left = sheet.left + 44
        width = sheet.width - 88
        y = theme.draw_wrapped(surface, self.case.solution.summary, 21, theme.INK,
                               pygame.Rect(left, sheet.top + 108, width, 60), bold=True) + 12
        theme.draw_text(surface, "HOW IT HAPPENED", 14, theme.FADED_INK, (left, y), "sans", True)
        y += 26
        for number in range(self.steps_shown):
            pygame.draw.circle(surface, theme.BLOOD_RED, (left + 8, y + 11), 6)
            y = theme.draw_wrapped(surface, self.case.solution.steps.get(number), 18, theme.INK,
                                   pygame.Rect(left + 26, y, width - 26, 70)) + 8
        if self.steps_shown < self.case.solution.steps.size:
            self.next_step.label = "Next step"
        else:
            self.next_step.label = "Why the others were innocent"
            self.next_step.rect.width = 320
            self.next_step.rect.right = 1140
        self.next_step.draw(surface)

    def draw_innocents(self, surface, sheet):
        self.draw_header(surface, sheet, "CASE SOLVED", theme.GREEN)
        left = sheet.left + 44
        width = sheet.width - 88
        theme.draw_text(surface, "WHY THE OTHERS WERE INNOCENT", 14, theme.FADED_INK,
                        (left, sheet.top + 108), "sans", True)
        y = sheet.top + 134
        for suspect in self.case.suspects:
            if suspect.suspect_id == self.case.solution.culprit:
                continue
            theme.draw_text(surface, suspect.name, 19, theme.INK, (left, y), bold=True)
            y = theme.draw_wrapped(surface, suspect.cleared_reason, 17, theme.INK,
                                   pygame.Rect(left + 170, y + 1, width - 170, 80)) + 12
        investigation = self.investigation
        tries_used = self.case.tries_allowed() - investigation.tries_left()
        stats = (f"Clues found: {investigation.inventory.count()} of {self.case.evidence.count()}"
                 f"     Actions: {investigation.actions}     Tries used: {tries_used}")
        theme.draw_text(surface, stats, 18, theme.FADED_INK, (left, sheet.bottom - 84), "sans", True)
        if self.unlocked is not None:
            message = "NEW CASE UNLOCKED: " + self.unlocked.case.title
        else:
            message = "More cases are on their way."
        theme.draw_text(surface, message, 20, theme.BLOOD_RED, (left, sheet.bottom - 50), "sans", True)

    def draw_failed(self, surface, sheet):
        self.draw_header(surface, sheet, "CASE FAILED", theme.BLOOD_RED)
        left = sheet.left + 44
        theme.draw_wrapped(surface, "You ran out of tries, and the thief walked free. "
                           "Try again to start a fresh investigation of the same case.",
                           21, theme.INK, pygame.Rect(left, sheet.top + 110, sheet.width - 88, 80))
        theme.draw_text(surface, "YOUR ACCUSATIONS", 14, theme.FADED_INK, (left, sheet.top + 200), "sans", True)
        y = sheet.top + 228
        for verdict in self.investigation.rules.history:
            suspect = self.case.suspects.get(verdict.accusation.suspect_id)
            theme.draw_text(surface, f"{suspect.name}  -  {outcome_text(verdict)}", 18, theme.INK, (left, y))
            y += 30
        self.retry.draw(surface)


def outcome_text(verdict):
    """A few words about how one accusation went."""
    if verdict.outcome == "cleared":
        return "wrong suspect, cleared"
    if verdict.outcome == "not proven":
        return "right person, but the evidence did not hold up"
    return verdict.outcome
