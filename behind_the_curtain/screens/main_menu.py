"""
main_menu.py - The title screen: a dim detective's desk, lamp and evidence
board (assets/backgrounds/main_menu.png), with the menu on the left.

The panel holds five buttons, 54 pixels tall and 64 apart, with the small
Sound button under them.
"""

import pygame

from screens.base_screen import Screen
from support import audio, theme
from support.button import Button


class MainMenuScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        left = 86
        self.start = Button("Start", (left, 292, 300, 54))
        self.resume = Button("Continue", (left, 356, 300, 54))
        self.how_to_play = Button("How to Play", (left, 420, 300, 54))
        self.console = Button("DSA Test Console", (left, 484, 300, 54))
        self.leave = Button("Quit", (left, 548, 300, 54), "quiet")
        self.sound = Button("", (left + 70, 614, 160, 30), "quiet", 16)

    def on_enter(self):
        self.resume.enabled = self.app.has_open_case()
        if self.resume.enabled:
            self.resume.note = self.app.investigation.case.title
        else:
            self.resume.note = "no case open"

    def handle_event(self, event):
        if self.start.is_clicked(event):
            self.app.open_case_select()
        elif self.resume.is_clicked(event):
            self.app.continue_investigation()
        elif self.how_to_play.is_clicked(event):
            self.app.open_how_to_play()
        elif self.console.is_clicked(event):
            self.app.open_test_console()
        elif self.leave.is_clicked(event):
            self.app.quit()
        elif self.sound.is_clicked(event):
            self.app.toggle_sound()

    def draw(self, surface):
        theme.draw_background(surface, "backgrounds/main_menu.png")
        panel = pygame.Rect(56, 48, 360, 612)
        theme.draw_panel(surface, panel, alpha=175)
        middle = panel.centerx
        theme.draw_text(surface, "BEHIND THE", 30, theme.CREAM, (middle, 80), bold=True,
                        align="center")
        theme.draw_text(surface, "CURTAIN", 56, theme.OLD_GOLD, (middle, 114), bold=True,
                        align="center")
        pygame.draw.line(surface, theme.OLD_GOLD, (middle - 120, 190), (middle + 120, 190), 2)
        theme.draw_text(surface, "C A S E   F I L E S", 20, theme.CREAM, (middle, 204), "sans",
                        align="center")
        theme.draw_text(surface, "a detective game built on data structures", 15, theme.MUTED,
                        (middle, 244), "sans", align="center")
        for button in (self.start, self.resume, self.how_to_play, self.console, self.leave):
            button.draw(surface)
        self.sound.label = "Sound: on" if audio.is_enabled() else "Sound: off"
        self.sound.draw(surface)
