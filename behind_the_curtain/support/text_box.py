"""
text_box.py - A box the player can click and type into.

    box = TextBox((100, 100, 300, 44), "Type a name")
    if box.handle_event(event):     # True when Enter is pressed in the box
        search(box.text)
"""

import time

import pygame

from support import theme


class TextBox:
    def __init__(self, rect, hint="", max_length=40, digits_only=False):
        self.rect = pygame.Rect(rect)
        self.hint = hint                # grey text shown while the box is empty
        self.max_length = max_length
        self.digits_only = digits_only
        self.text = ""
        self.active = False             # True while the player is typing here

    def handle_event(self, event):
        """Click to start typing. Returns True when Enter is pressed."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.active = self.rect.collidepoint(event.pos)
        elif event.type == pygame.KEYDOWN and self.active:
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                return True
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.unicode != "" and event.unicode.isprintable():
                if len(self.text) < self.max_length:
                    if not self.digits_only or event.unicode.isdigit():
                        self.text += event.unicode
        return False

    def draw(self, surface):
        border = theme.OLD_GOLD if self.active else theme.MUTED
        pygame.draw.rect(surface, theme.MIDNIGHT, self.rect, border_radius=6)
        pygame.draw.rect(surface, border, self.rect, width=2, border_radius=6)
        x = self.rect.left + 12
        y = self.rect.centery - theme.font(20, "mono").get_height() // 2
        if self.text == "" and not self.active:
            theme.draw_text(surface, self.hint, 20, theme.MUTED, (x, y), "mono")
            return
        shown = theme.draw_text(surface, self.text, 20, theme.OLD_GOLD, (x, y), "mono")
        if self.active and int(time.time() * 2) % 2 == 0:      # blinking cursor
            pygame.draw.line(surface, theme.OLD_GOLD, (shown.right + 2, y + 2),
                             (shown.right + 2, y + shown.height - 2), 2)
