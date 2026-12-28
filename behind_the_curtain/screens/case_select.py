"""
case_select.py - An office with a "Select Case" plaque and a row of case
folders on the desk. Unlocked folders are gold, locked ones grey. Hovering
lifts a folder and shows its one-line summary in the bottom panel.
"""

import pygame

from dsa.array import filled_array
from screens.base_screen import Screen
from support import theme
from support.button import Button

FOLDER_WIDTH = 190
FOLDER_HEIGHT = 250
FOLDER_GAP = 34
FOLDER_BOTTOM = 478          # folders stand on the desk edge
LIFT_HEIGHT = 16
GOLD_FOLDER = (196, 154, 82)
GOLD_EDGE = (140, 104, 52)
GREY_FOLDER = (122, 126, 130)
GREY_EDGE = (84, 88, 92)


class CaseSelectScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        self.back = Button("Back", (40, 646, 150, 48), "quiet")
        self.lift = filled_array(app.cases.count(), 0.0)   # how high each folder floats
        self.hovered = -1

    def folder_rect(self, position):
        """Where folder number `position` stands (before lifting)."""
        count = self.app.cases.count()
        row_width = count * FOLDER_WIDTH + (count - 1) * FOLDER_GAP
        left = (theme.WIDTH - row_width) // 2 + position * (FOLDER_WIDTH + FOLDER_GAP)
        return pygame.Rect(left, FOLDER_BOTTOM - FOLDER_HEIGHT, FOLDER_WIDTH, FOLDER_HEIGHT)

    def folder_at(self, point):
        """Which folder is at this point (a lifted folder still counts), or -1."""
        for position in range(self.app.cases.count()):
            rect = self.folder_rect(position)
            rect.top -= LIFT_HEIGHT
            rect.height += LIFT_HEIGHT
            if rect.collidepoint(point):
                return position
        return -1

    def update(self, seconds):
        self.hovered = self.folder_at(pygame.mouse.get_pos())
        for position in range(self.app.cases.count()):
            target = LIFT_HEIGHT if position == self.hovered else 0.0
            now = self.lift.get(position)
            self.lift.set(position, now + (target - now) * min(1.0, seconds * 12))

    def handle_event(self, event):
        if self.back.is_clicked(event):
            self.app.go_back()
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            position = self.folder_at(event.pos)
            if position == -1:
                return
            entry = self.app.cases.get(position)
            if entry.unlocked:
                self.app.open_briefing(entry)
            else:
                self.app.notify("Locked: solve the case before it first.")

    def draw(self, surface):
        theme.draw_background(surface, "backgrounds/case_select.png", (44, 40, 30))
        self.draw_plaque(surface)
        for position in range(self.app.cases.count()):
            rect = self.folder_rect(position).move(0, -int(self.lift.get(position)))
            self.draw_folder(surface, rect, self.app.cases.get(position))
        self.draw_summary(surface)
        self.back.draw(surface)

    def draw_plaque(self, surface):
        plaque = pygame.Rect(0, 0, 400, 58)
        plaque.center = (theme.WIDTH // 2, 160)
        theme.draw_shadow(surface, plaque, 5, 150, 14)
        pygame.draw.rect(surface, theme.DARK_WOOD, plaque, border_radius=14)
        pygame.draw.rect(surface, theme.OLD_GOLD, plaque, width=3, border_radius=14)
        pygame.draw.rect(surface, theme.OLD_GOLD, plaque.inflate(-14, -14), width=1, border_radius=10)
        theme.draw_text(surface, "Select Case", 34, theme.OLD_GOLD,
                        (plaque.centerx, plaque.top + 7), bold=True, align="center")

    def draw_folder(self, surface, rect, entry):
        if entry.unlocked:
            body, edge = GOLD_FOLDER, GOLD_EDGE
        else:
            body, edge = GREY_FOLDER, GREY_EDGE
        theme.draw_shadow(surface, rect, 7, 150, 8)
        tab = pygame.Rect(rect.left + 14, rect.top - 20, 84, 28)
        pygame.draw.rect(surface, body, tab, border_radius=6)
        pygame.draw.rect(surface, edge, tab, width=2, border_radius=6)
        paper = pygame.Rect(rect.left + 10, rect.top - 9, rect.width - 20, 40)
        pygame.draw.rect(surface, theme.PAPER, paper)
        pygame.draw.rect(surface, body, rect, border_radius=8)
        pygame.draw.rect(surface, edge, rect, width=2, border_radius=8)
        pygame.draw.line(surface, edge, (rect.right - 24, rect.top + 2), (rect.right - 24, rect.bottom - 2), 4)
        label = pygame.Rect(rect.left + 18, rect.top + 18, rect.width - 52, 74)
        pygame.draw.rect(surface, theme.PAPER, label, border_radius=3)
        pygame.draw.rect(surface, edge, label, width=1, border_radius=3)
        theme.draw_text(surface, f"CASE No. {entry.case.number}", 12, theme.FADED_INK,
                        (label.centerx, label.top + 6), "sans", True, "center")
        title_box = pygame.Rect(label.left + 6, label.top + 24, label.width - 12, label.height - 26)
        lines = theme.wrap_text(entry.case.title, theme.font(16, "serif", True), title_box.width)
        y = title_box.top
        for line in lines:
            theme.draw_text(surface, line, 16, theme.INK, (title_box.centerx, y), bold=True,
                            align="center")
            y += 19
        photo = pygame.Rect(rect.left + 26, rect.top + 108, rect.width - 68, 88)
        if entry.unlocked:
            pygame.draw.rect(surface, theme.PAPER, photo.inflate(10, 10))
            pygame.draw.rect(surface, theme.SLATE, photo)
            pygame.draw.polygon(surface, (76, 88, 96), [photo.bottomleft, (photo.left + 40, photo.top + 40),
                                                        (photo.left + 70, photo.top + 66),
                                                        (photo.right - 30, photo.top + 26), photo.bottomright])
            pygame.draw.circle(surface, theme.OLD_GOLD, (photo.right - 22, photo.top + 20), 9)
        else:
            pygame.draw.rect(surface, GREY_EDGE, photo, border_radius=6)
            lock = pygame.Rect(0, 0, 44, 34)
            lock.center = (photo.centerx, photo.centery + 8)
            pygame.draw.circle(surface, theme.MIDNIGHT, (lock.centerx, lock.top), 15, 5)
            pygame.draw.rect(surface, theme.MIDNIGHT, lock, border_radius=5)
            theme.draw_text(surface, "LOCKED", 14, theme.CREAM, (photo.centerx, photo.bottom + 8),
                            "sans", True, "center")
        if entry.solved:
            stamp = "SOLVED"
            if entry.best_rank != "":
                stamp += "  " + entry.best_rank
            theme.draw_stamp(surface, stamp, (rect.centerx - 12, rect.bottom - 24), theme.GREEN, 20)

    def draw_summary(self, surface):
        panel = pygame.Rect(150, 560, 980, 70)
        theme.draw_panel(surface, panel, alpha=225)
        if self.hovered == -1:
            text = "Point at a case file to read its summary."
            color = theme.MUTED
        else:
            entry = self.app.cases.get(self.hovered)
            if entry.unlocked:
                text = entry.case.tagline
                if entry.best_rank != "":
                    text += f"   (best: {entry.best_points} points, rank {entry.best_rank})"
                color = theme.CREAM
            else:
                text = "Locked. Solve the case before it to open this file."
                color = theme.MUTED
        theme.draw_wrapped(surface, text, 22, color, panel.inflate(-40, -24))
