"""
search_page.py - Test Console: linear search against binary search.

The numbers are sorted (binary search needs that). Type a target and race
the two searches on the same numbers: linear search looks at the boxes one
by one, binary search halves the window with every look. With 16 numbers,
binary search never needs more than 5 looks.
"""

import random

import pygame

from dsa.array import Array
from dsa.sorting import merge_sort
from screens.console_pages.controls import VISUAL, op_button, value_box, read_number, clicked_label, draw_all
from support import theme
from visuals.search_view import SearchView

COUNT = 16
SPEED = 2.5             # looks per second


class SearchPage:
    title = "Searching"
    about = ("Linear search looks at every box, O(n). Binary search halves a sorted "
             "list each look, O(log n).")

    def __init__(self, console):
        self.console = console
        self.value = value_box("Target", 3)
        labels = ("Linear search", "Binary search", "Race both", "Skip", "New numbers")
        self.buttons = []
        for slot in range(len(labels)):
            self.buttons.append(op_button(labels[slot], slot))
        self.views = []
        self.new_numbers()

    def new_numbers(self):
        """16 different numbers from 1 to 99, sorted with our merge sort."""
        self.numbers = Array()
        while self.numbers.size < COUNT:
            number = random.randint(1, 99)
            if not self.numbers.contains(number):
                self.numbers.append(number)
        merge_sort(self.numbers)
        self.views = []

    def handle_event(self, event):
        if self.value.handle_event(event):
            self.run("Race both")
        label = clicked_label(self.buttons, event)
        if label != "":
            self.run(label)

    def run(self, label):
        if label == "New numbers":
            self.new_numbers()
            self.console.say("New sorted numbers. Pick a target from them, or one that is missing.")
            return
        if label == "Skip":
            if self.running():
                for view in self.views:
                    view.finish()
                self.console.say(self.results())
            return
        target = read_number(self.value)
        if target is None:
            self.console.say("Type a whole number to look for.")
            return
        self.views = []
        if label != "Binary search":
            self.views.append(SearchView(self.numbers, target, False))
        if label != "Linear search":
            self.views.append(SearchView(self.numbers, target, True))
        self.console.say(f"Looking for {target}...")

    def update(self, seconds):
        was_running = self.running()
        for view in self.views:
            view.update(seconds, SPEED)
        if was_running and not self.running():
            self.console.say(self.results())

    def results(self):
        text = ""
        for view in self.views:
            name = "Linear"
            if view.binary:
                name = "Binary"
            text += f"{name} search: {view.looks} looks.  "
        return text

    def running(self):
        for view in self.views:
            if not view.is_done():
                return True
        return False

    def draw(self, surface):
        area = VISUAL.inflate(-24, -24)
        if len(self.views) == 0:
            theme.draw_text(surface, "The numbers (sorted):", 18, theme.OLD_GOLD, (area.left, area.top), "sans", True)
            text = ""
            for number in self.numbers:
                text += str(number) + "   "
            theme.draw_wrapped(surface, text, 22, theme.CREAM, pygame.Rect(area.left, area.top + 40, area.width, 80),
                               "mono", True)
            theme.draw_text(surface, "Type a target below and press Race both.", 17, theme.MUTED,
                            (area.left, area.top + 140), "sans")
        for number in range(len(self.views)):
            self.views[number].draw(surface, pygame.Rect(area.left, area.top + number * 190, area.width, 160))
        draw_all(surface, self.buttons, (self.value,))
