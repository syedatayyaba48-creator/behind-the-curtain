"""
suspects_panel.py - Every suspect's profile card. Pick a name on the left
to read their file on the right. Cleared suspects are stamped CLEARED.
"""

import pygame

from screens.base_screen import Screen
from support import theme
from support.button import Button

ROW_HEIGHT = 122            # rows shrink when a case has more than five suspects
LIST_HEIGHT = 610


class SuspectsScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        self.back = Button("Back", (1096, 646, 160, 50), "quiet")
        self.chosen = 0             # position of the suspect being read

    def row_rect(self, position):
        step = min(ROW_HEIGHT, LIST_HEIGHT // self.app.investigation.case.suspects.count())
        return pygame.Rect(40, 76 + position * step, 348, step - 12)

    def handle_event(self, event):
        if self.back.is_clicked(event):
            self.app.go_back()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for position in range(self.app.investigation.case.suspects.count()):
                if self.row_rect(position).collidepoint(event.pos):
                    self.chosen = position

    def draw(self, surface):
        investigation = self.app.investigation
        suspects = investigation.case.suspects
        theme.draw_background(surface, "backgrounds/desk.png", theme.DARK_WOOD)
        theme.draw_panel(surface, pygame.Rect(24, 24, 380, 672))
        theme.draw_text(surface, "SUSPECTS", 15, theme.OLD_GOLD, (44, 42), "sans", True)
        for position in range(suspects.count()):
            self.draw_row(surface, position, suspects.in_order.get(position), investigation)
        self.draw_file(surface, suspects.in_order.get(self.chosen), investigation)
        self.back.draw(surface)

    def draw_row(self, surface, position, suspect, investigation):
        row = self.row_rect(position)
        if position == self.chosen:
            pygame.draw.rect(surface, theme.MIDNIGHT, row, border_radius=8)
            pygame.draw.rect(surface, theme.OLD_GOLD, row, width=2, border_radius=8)
        elif row.collidepoint(pygame.mouse.get_pos()):
            pygame.draw.rect(surface, theme.MUTED, row, width=1, border_radius=8)
        theme.draw_portrait(surface, pygame.Rect(row.left + 10, row.top + 8, 74, row.height - 16),
                            suspect.photo, suspect.name)
        theme.draw_text(surface, suspect.name, 22, theme.CREAM, (row.left + 100, row.top + 14), bold=True)
        theme.draw_text(surface, suspect.role, 15, theme.MUTED, (row.left + 100, row.top + 44), "sans")
        if investigation.is_cleared(suspect.suspect_id):
            theme.draw_stamp(surface, "CLEARED", (row.left + 160, row.bottom - 22), theme.GREEN, 15)

    def draw_file(self, surface, suspect, investigation):
        sheet = pygame.Rect(424, 24, 832, 608)
        theme.draw_paper(surface, sheet)
        left = sheet.left + 36
        theme.draw_portrait(surface, pygame.Rect(left, sheet.top + 36, 180, 220), suspect.photo, suspect.name)
        text_left = left + 210
        theme.draw_text(surface, suspect.name, 36, theme.INK, (text_left, sheet.top + 36), bold=True)
        theme.draw_text(surface, f"{suspect.age}   |   {suspect.role}", 18, theme.FADED_INK,
                        (text_left, sheet.top + 86), "sans")
        theme.draw_wrapped(surface, suspect.profile, 19, theme.INK,
                           pygame.Rect(text_left, sheet.top + 120, sheet.right - text_left - 36, 70))
        theme.draw_text(surface, "BACKGROUND", 14, theme.FADED_INK, (text_left, sheet.top + 190), "sans", True)
        theme.draw_wrapped(surface, suspect.background, 18, theme.INK,
                           pygame.Rect(text_left, sheet.top + 210, sheet.right - text_left - 36, 70))
        width = sheet.width - 72
        y = sheet.top + 280
        theme.draw_text(surface, "STATEMENT", 14, theme.FADED_INK, (left, y), "sans", True)
        y = theme.draw_wrapped(surface, '"' + suspect.statement + '"', 19, theme.INK,
                               pygame.Rect(left, y + 22, width, 100)) + 12
        theme.draw_text(surface, "WHY SUSPECTED", 14, theme.BLOOD_RED, (left, y), "sans", True)
        y = theme.draw_wrapped(surface, suspect.why_suspected, 19, theme.INK,
                               pygame.Rect(left, y + 22, width, 100)) + 12
        if investigation.is_cleared(suspect.suspect_id):
            theme.draw_stamp(surface, "CLEARED", (sheet.right - 110, sheet.top + 50), theme.GREEN, 24)
            theme.draw_text(surface, "WHY THEY ARE INNOCENT", 14, theme.GREEN, (left, y), "sans", True)
            theme.draw_wrapped(surface, suspect.cleared_reason, 19, theme.INK,
                               pygame.Rect(left, y + 22, width, sheet.bottom - y - 30))
