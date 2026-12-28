"""
button.py - The one reusable Button class.

Use it like this in a screen:
    self.start = Button("Start", (80, 300, 280, 54))
    ...
    def handle_event(self, event):
        if self.start.is_clicked(event):
            ...do something...
    def draw(self, surface):
        self.start.draw(surface)
"""

import pygame

from support import audio

from support import theme


class Button:
    def __init__(self, label, rect, style="normal", size=22):
        self.label = label
        self.rect = pygame.Rect(rect)
        self.style = style          # "normal", "danger" (blood red) or "quiet"
        self.size = size            # text size
        self.enabled = True
        self.note = ""              # small text under the label, e.g. "Phase 5"

    def is_hovered(self):
        return self.enabled and self.rect.collidepoint(pygame.mouse.get_pos())

    def is_clicked(self, event):
        """True when this event is a left click on the button (it clicks too)."""
        clicked = (self.enabled and event.type == pygame.MOUSEBUTTONDOWN
                   and event.button == 1 and self.rect.collidepoint(event.pos))
        if clicked:
            audio.play("click")
        return clicked

    def draw(self, surface):
        hovered = self.is_hovered()
        box = self.rect.copy()
        if hovered:
            box.move_ip(0, -2)              # lift a little under the mouse
        if not self.enabled:
            fill, border, text = theme.SLATE, theme.MUTED, theme.MUTED
        elif self.style == "danger":
            fill, border, text = theme.BLOOD_RED, theme.OLD_GOLD, theme.CREAM
        elif self.style == "quiet":
            fill, border, text = theme.MIDNIGHT, theme.MUTED, theme.CREAM
        else:
            fill, border, text = theme.SLATE, theme.OLD_GOLD, theme.CREAM
        if hovered:
            fill = (min(fill[0] + 25, 255), min(fill[1] + 25, 255), min(fill[2] + 25, 255))
            text = theme.OLD_GOLD if self.style != "danger" else (255, 236, 200)
        theme.draw_shadow(surface, box, 3, 110, 8)
        pygame.draw.rect(surface, fill, box, border_radius=8)
        pygame.draw.rect(surface, border, box, width=2, border_radius=8)
        label_y = box.centery - theme.font(self.size).get_height() // 2
        if self.note != "":
            label_y -= 7
        theme.draw_text(surface, self.label, self.size, text, (box.centerx, label_y),
                        align="center")
        if self.note != "":
            theme.draw_text(surface, self.note, 13, theme.MUTED, (box.centerx, label_y + self.size + 4),
                            "sans", align="center")
