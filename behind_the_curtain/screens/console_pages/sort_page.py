"""
sort_page.py - Test Console: the six sorting algorithms.

Pick the starting data (random, nearly sorted or reversed), then watch one
algorithm, or race all six on the same numbers. Every move each algorithm
makes is replayed at the same speed, so the one with the fewest moves wins.
Try insertion sort on nearly sorted data, then on reversed data.
"""

import random

import pygame

from dsa.array import Array
from dsa.sorting import sort_names, merge_sort
from screens.console_pages.controls import (VISUAL, TOP, op_button, mode_buttons, clicked_mode, draw_modes,
                                            clicked_label, draw_all)
from support import theme
from visuals.sort_bars import SortBars

COUNT = 24
SLOW = 12               # moves per second
FAST = 90


def moves_of(bars):
    """Key function: how many moves an algorithm needed in total."""
    return bars.total.comparisons + bars.total.swaps + bars.total.steps


class SortPage:
    title = "Sorting"
    about = ("Six ways to sort the same numbers. Watch the comparisons, swaps and "
             "writes each one needs.")

    def __init__(self, console):
        self.console = console
        self.modes = mode_buttons(("Random", "Nearly sorted", "Reversed"))
        self.buttons = []
        names = sort_names()
        for slot in range(names.size):
            self.buttons.append(op_button(names.get(slot).capitalize(), slot))
        self.buttons.append(op_button("Race all six", 6))
        self.buttons.append(op_button("Speed: slow", 7, "quiet"))
        self.buttons.append(op_button("Skip", 8, "quiet"))
        self.shape = 0
        self.speed = SLOW
        self.views = []
        self.make_data()

    def make_data(self):
        self.data = Array()
        for count in range(COUNT):
            self.data.append(random.randint(5, 100))
        if self.shape > 0:
            merge_sort(self.data)
        if self.shape == 1:                     # nearly sorted: a few swaps
            for count in range(3):
                self.data.swap(random.randint(0, COUNT - 1), random.randint(0, COUNT - 1))
        if self.shape == 2:                     # reversed
            for i in range(COUNT // 2):
                self.data.swap(i, COUNT - 1 - i)
        self.views = []

    def handle_event(self, event):
        mode = clicked_mode(self.modes, event)
        if mode != -1:
            self.shape = mode
            self.make_data()
            self.console.say("New data. Pick an algorithm, or race all six.")
            return
        label = clicked_label(self.buttons, event)
        if label == "":
            return
        if label.startswith("Speed"):
            if self.speed == SLOW:
                self.speed = FAST
                self.buttons[7].label = "Speed: fast"
            else:
                self.speed = SLOW
                self.buttons[7].label = "Speed: slow"
        elif label == "Skip":
            if self.running():
                for view in self.views:
                    view.finish()
                self.console.say(self.results())
        elif label == "Race all six":
            self.views = []
            for name in sort_names():
                self.views.append(SortBars(self.data, name))
            self.console.say("Racing all six on the same numbers...")
        else:
            self.views = [SortBars(self.data, label.lower())]
            self.console.say(f"Watching {label.lower()} sort...")

    def update(self, seconds):
        was_running = self.running()
        for view in self.views:
            view.update(seconds, self.speed)
        if was_running and not self.running():
            self.console.say(self.results())

    def running(self):
        for view in self.views:
            if not view.is_done():
                return True
        return False

    def results(self):
        """Who needed the fewest moves (sorted with our own merge sort)."""
        ranking = Array()
        for view in self.views:
            ranking.append(view)
        merge_sort(ranking, key=moves_of)
        text = ""
        for place in range(ranking.size):
            view = ranking.get(place)
            text += f"{place + 1}. {view.algorithm} {moves_of(view)}   "
        return "Moves needed: " + text

    def draw(self, surface):
        draw_modes(surface, self.modes, self.shape)
        area = pygame.Rect(VISUAL.left + 12, TOP, VISUAL.width - 24, VISUAL.bottom - TOP - 12)
        if len(self.views) == 0:
            draw_preview(surface, self.data, area)
        elif len(self.views) == 1:
            self.views[0].draw(surface, area, 20)
        else:
            width = area.width // 3
            height = area.height // 2
            for number in range(len(self.views)):
                cell = pygame.Rect(area.left + (number % 3) * width, area.top + (number // 3) * height,
                                   width - 10, height - 10)
                pygame.draw.rect(surface, theme.MIDNIGHT, cell, border_radius=6)
                self.views[number].draw(surface, cell.inflate(-8, -6), 16)
        draw_all(surface, self.buttons, ())


def draw_preview(surface, data, area):
    """The starting numbers as plain bars, before any sort runs."""
    biggest = 1
    for value in data:
        biggest = max(biggest, value)
    theme.draw_text(surface, "Starting numbers. Pick an algorithm below.", 17, theme.CREAM,
                    (area.left, area.top), "sans", True)
    bars = pygame.Rect(area.left, area.top + 30, area.width, area.height - 34)
    width = bars.width / data.size
    for index in range(data.size):
        height = max(3, int(data.get(index) / biggest * (bars.height - 4)))
        pygame.draw.rect(surface, theme.MUTED, (int(bars.left + index * width) + 1, bars.bottom - height,
                                                max(1, int(width) - 2), height))
