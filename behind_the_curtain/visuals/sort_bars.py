"""
sort_bars.py - Watch a sorting algorithm work on a row of bars.

The real sort runs at once on a copy of the values and records every move
(compare, swap, write) in a Queue. SortBars then replays those moves one at
a time on the bars you see, so the picture is exactly what the algorithm
did, step by step:

    gold   the two bars being compared
    red    bars being swapped or written
    green  everything, once the sort is finished

Several SortBars side by side make a race: each replays its own moves at the
same speed, so the algorithm with fewer moves finishes first.
"""

import pygame

from dsa.counter import StepCounter
from dsa.sorting import run_sort
from dsa.stack_queue import Queue
from support import theme

COMPARE = (246, 242, 230)       # near white, so it stands out from the gold bars
CHANGE = (196, 64, 60)
DONE = (96, 160, 96)


class SortBars:
    def __init__(self, values, algorithm):
        self.algorithm = algorithm
        self.shown = values.copy()          # what the bars show right now
        self.biggest = 1
        for value in values:
            self.biggest = max(self.biggest, value)
        finished = values.copy()
        self.moves = Queue()
        self.total = run_sort(algorithm, finished, events=self.moves)   # the real cost
        self.live = StepCounter()           # the moves replayed so far
        self.first = -1                     # bars lit up by the last move
        self.second = -1
        self.kind = ""
        self.timer = 0.0

    def is_done(self):
        return self.moves.is_empty()

    def step(self):
        """Replay one recorded move."""
        move = self.moves.dequeue()
        self.first = move.first
        self.second = move.second
        self.kind = move.kind
        if move.kind == "compare":
            self.live.comparisons += 1
        elif move.kind == "swap":
            self.shown.swap(move.first, move.second)
            self.live.swaps += 1
        elif move.kind == "write":
            self.shown.set(move.first, move.value)
            self.live.steps += 1

    def update(self, seconds, moves_per_second):
        self.timer += seconds
        while self.timer >= 1 / moves_per_second and not self.is_done():
            self.timer -= 1 / moves_per_second
            self.step()

    def finish(self):
        while not self.is_done():
            self.step()

    def moves_made(self):
        return self.live.comparisons + self.live.swaps + self.live.steps

    def draw(self, surface, area, title_size=18):
        theme.draw_text(surface, self.algorithm.capitalize() + " sort", title_size, theme.OLD_GOLD,
                        (area.left + 6, area.top + 2), "sans", True)
        counts = f"compares {self.live.comparisons}  swaps {self.live.swaps}  writes {self.live.steps}"
        top = area.top + 28
        if area.width < 500:                    # a small race cell: counts on their own line
            theme.draw_text(surface, counts, 13, theme.CREAM, (area.left + 6, area.top + 24), "mono")
            top = area.top + 44
        else:
            theme.draw_text(surface, counts, 13, theme.CREAM, (area.right - 6, area.top + 5), "mono", align="right")
        bars = pygame.Rect(area.left + 4, top, area.width - 8, area.bottom - top - 4)
        count = self.shown.size
        width = bars.width / max(1, count)
        for index in range(count):
            value = self.shown.get(index)
            height = max(3, int(value / self.biggest * (bars.height - 4)))
            bar = pygame.Rect(int(bars.left + index * width) + 1, bars.bottom - height,
                              max(1, int(width) - 2), height)
            pygame.draw.rect(surface, self.bar_color(index), bar)

    def bar_color(self, index):
        if self.is_done():
            return DONE
        if index == self.first or index == self.second:
            if self.kind == "compare":
                return COMPARE
            return CHANGE
        return theme.OLD_GOLD
