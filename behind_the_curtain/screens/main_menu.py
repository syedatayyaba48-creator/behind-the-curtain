"""
main_menu.py - The title screen: a dim detective's desk, lamp and evidence
board (assets/backgrounds/main_menu.png), with the menu on the left.
"""

import pygame

from screens.base_screen import Screen
from support import theme
from support.button import Button


class MainMenuScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        left = 86
        self.start = Button("Start", (left, 318, 300, 54))
        self.resume = Button("Continue", (left, 386, 300, 54))
        self.console = Button("DSA Test Console", (left, 454, 300, 54))
        self.leave = Button("Quit", (left, 522, 300, 54), "quiet")

    def on_enter(self):
        self.resume.enabled = self.app.has_open_case()
        self.resume.note = "" if self.resume.enabled else "no case open"

    def handle_event(self, event):
        if self.start.is_clicked(event):
            self.app.open_case_select()
        elif self.resume.is_clicked(event):
            self.app.continue_investigation()
        elif self.console.is_clicked(event):
            self.app.notify("The visual test console comes in Phase 6. "
                            "For now run:  python text_console.py")
        elif self.leave.is_clicked(event):
            self.app.quit()

    def draw(self, surface):
        theme.draw_background(surface, "backgrounds/main_menu.png")
        panel = pygame.Rect(56, 64, 360, 560)
        theme.draw_panel(surface, panel, alpha=175)
        middle = panel.centerx
        theme.draw_text(surface, "BEHIND THE", 30, theme.CREAM, (middle, 96), bold=True,
                        align="center")
        theme.draw_text(surface, "CURTAIN", 56, theme.OLD_GOLD, (middle, 130), bold=True,
                        align="center")
        pygame.draw.line(surface, theme.OLD_GOLD, (middle - 120, 206), (middle + 120, 206), 2)
        theme.draw_text(surface, "C A S E   F I L E S", 20, theme.CREAM, (middle, 220), "sans",
                        align="center")
        theme.draw_text(surface, "a detective game built on data structures", 15, theme.MUTED,
                        (middle, 260), "sans", align="center")
        for button in (self.start, self.resume, self.console, self.leave):
            button.draw(surface)
        theme.draw_text(surface, "Phase 4 build", 13, theme.MUTED, (middle, 594), "sans",
                        align="center")
