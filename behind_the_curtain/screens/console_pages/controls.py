"""
controls.py - The layout every Test Console page shares, and small helpers
for its boxes and buttons.

    VISUAL     where a page draws its structure
    MESSAGE    one line: what the last operation did
    CONTROLS   text boxes on the left, operation buttons on the right
"""

import pygame

from support.button import Button
from support.text_box import TextBox

VISUAL = pygame.Rect(260, 92, 996, 436)
MESSAGE = pygame.Rect(260, 536, 996, 34)
CONTROLS = pygame.Rect(260, 578, 996, 126)
TOP = VISUAL.top + 56          # where a page with mode tabs starts drawing


def op_button(label, slot, style="normal"):
    """Operation buttons sit in two rows of five: slots 0-4 and 5-9."""
    x = 500 + (slot % 5) * 150
    y = 590 + (slot // 5) * 52
    return Button(label, (x, y, 142, 44), style, 17)


def value_box(hint="Value", max_length=6):
    return TextBox((276, 590, 208, 44), hint, max_length)


def second_box(hint="Index", digits_only=True, max_length=4):
    return TextBox((276, 642, 208, 44), hint, max_length, digits_only)


def read_value(box):
    """The text in a box: a whole number if it is one, otherwise the text.
    None if the box is empty."""
    text = box.text.strip()
    if text == "":
        return None
    if is_whole_number(text):
        return int(text)
    return text


def read_number(box):
    """A whole number from a box, or None if it is empty or not a number."""
    value = read_value(box)
    if isinstance(value, int):
        return value
    return None


def is_whole_number(text):
    if text.startswith("-"):
        text = text[1:]
    return text.isdigit()


def mode_buttons(labels):
    """Small tabs along the top of the visual area, for pages with modes."""
    buttons = []
    for number in range(len(labels)):
        buttons.append(Button(labels[number], (VISUAL.left + 16 + number * 166, VISUAL.top + 12, 156, 34),
                              "quiet", 17))
    return buttons


def clicked_mode(buttons, event):
    """The number of the tab that was clicked, or -1."""
    for number in range(len(buttons)):
        if buttons[number].is_clicked(event):
            return number
    return -1


def draw_modes(surface, buttons, chosen):
    for number in range(len(buttons)):
        if number == chosen:
            buttons[number].style = "normal"
        else:
            buttons[number].style = "quiet"
        buttons[number].draw(surface)


def clicked_label(buttons, event):
    """The label of the button that was clicked, or ""."""
    for button in buttons:
        if button.is_clicked(event):
            return button.label
    return ""


def draw_all(surface, buttons, boxes):
    for button in buttons:
        button.draw(surface)
    for box in boxes:
        box.draw(surface)
