"""
result.py - The end of a case.

Solved: page 1 replays the solution one step at a time (press Next step or
Space); page 2 explains why every innocent suspect was cleared; page 3 shows
the score, its rank (S, A, B or C, see game/scoring.py) and the next case,
which is now unlocked.
Failed: the thief got away; try again with a fresh investigation.
"""

import pygame

from game.scoring import score_investigation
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
        self.score = None
        self.new_best = False
        if self.solved:
            self.unlocked = app.cases.mark_solved(self.case.case_id)
            self.score = score_investigation(app.investigation)
            self.new_best = app.cases.record_score(self.case.case_id, self.score)
            app.save()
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
        elif self.solved and self.page < 3:
            space = event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE
            if self.next_step.is_clicked(event) or space:
                self.reveal_next()

    def reveal_next(self):
        if self.page == 1 and self.steps_shown < self.case.solution.steps.size:
            self.steps_shown += 1
        else:
            self.page += 1

    def draw(self, surface):
        theme.draw_background(surface, "backgrounds/desk.png", theme.DARK_WOOD)
        sheet = pygame.Rect(140, 28, 1000, 600)
        theme.draw_paper(surface, sheet)
        if not self.solved:
            self.draw_failed(surface, sheet)
        elif self.page == 1:
            self.draw_replay(surface, sheet)
        elif self.page == 2:
            self.draw_innocents(surface, sheet)
        else:
            self.draw_score(surface, sheet)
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
                                   pygame.Rect(left + 190, y + 1, width - 190, 80)) + 10
        self.next_step.label = "See your score"
        self.next_step.draw(surface)

    def draw_score(self, surface, sheet):
        self.draw_header(surface, sheet, "CASE SOLVED", theme.GREEN)
        left = sheet.left + 44
        theme.draw_text(surface, "YOUR SCORE", 14, theme.FADED_INK, (left, sheet.top + 108), "sans", True)
        y = sheet.top + 140
        for line in self.score.lines:
            theme.draw_text(surface, line.label, 20, theme.INK, (left, y))
            points = str(line.points)
            if line.points > 0:
                points = "+" + points
            theme.draw_text(surface, points, 20, theme.INK, (left + 520, y), "mono", True, "right")
            y += 34
        pygame.draw.line(surface, theme.INK, (left, y + 4), (left + 520, y + 4), 2)
        theme.draw_text(surface, "Total", 24, theme.INK, (left, y + 14), bold=True)
        theme.draw_text(surface, str(self.score.points), 24, theme.INK, (left + 520, y + 14), "mono", True, "right")
        investigation = self.investigation
        stats = (f"Clues found: {investigation.inventory.count()} of {self.case.evidence.count()}"
                 f"     Actions: {investigation.actions} (par {self.case.par_actions})"
                 f"     Hints: {investigation.hints_used}")
        theme.draw_text(surface, stats, 17, theme.FADED_INK, (left, y + 64), "sans", True)
        theme.draw_text(surface, "Ranks:  S 900+   A 750+   B 550+   C below", 15, theme.FADED_INK,
                        (left, y + 92), "sans")
        self.draw_rank(surface, (sheet.right - 190, sheet.top + 280))
        if self.unlocked is not None:
            message = "NEW CASE UNLOCKED: " + self.unlocked.case.title
        else:
            message = "That was the last case. Can you beat your best ranks?"
        theme.draw_text(surface, message, 20, theme.BLOOD_RED, (left, sheet.bottom - 50), "sans", True)

    def draw_rank(self, surface, center):
        """A big round stamp with the rank letter."""
        color = rank_color(self.score.rank)
        pygame.draw.circle(surface, color, center, 96, 6)
        pygame.draw.circle(surface, color, center, 84, 2)
        theme.draw_text(surface, "RANK", 18, color, (center[0], center[1] - 70), "sans", True, "center")
        image = theme.font(110, "serif", True).render(self.score.rank, True, color)
        surface.blit(image, image.get_rect(center=(center[0], center[1] + 8)))
        if self.new_best:
            best = "New best score!"
        else:
            entry = self.app.cases.find(self.case.case_id)
            best = f"Best so far: {entry.best_points} ({entry.best_rank})"
        theme.draw_text(surface, best, 17, theme.INK, (center[0], center[1] + 110), "sans", True, "center")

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


def rank_color(rank):
    if rank == "S":
        return (176, 132, 40)       # gold
    if rank == "A":
        return (60, 110, 64)        # green
    if rank == "B":
        return (52, 84, 120)        # blue
    return (110, 70, 60)            # brown
