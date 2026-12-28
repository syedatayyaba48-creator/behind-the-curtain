"""
search_view.py - Watch linear search or binary search look for a value.

The search runs at once and records what it did in a Queue ("range" for
binary search's low..high window, "check" for each look, "found" at the
end). SearchView replays those records one at a time:

    gold border   the box being checked right now
    grey          boxes binary search has ruled out (outside low..high)
    green         the box where the value was found

Linear search looks at every box in turn. Binary search needs the values
sorted, then halves the window with each look.
"""

import pygame

from dsa.searching import linear_search, binary_search
from dsa.stack_queue import Queue
from support import theme

FOUND = (40, 96, 52)


class SearchView:
    def __init__(self, values, target, binary):
        self.values = values                # an Array, sorted for binary search
        self.target = target
        self.binary = binary
        self.moves = Queue()
        if binary:
            self.result = binary_search(values, target, events=self.moves)
        else:
            self.result = linear_search(values, target, events=self.moves)
        self.low = 0
        self.high = values.size - 1
        self.checking = -1
        self.found = -1
        self.looks = 0
        self.timer = 0.0

    def is_done(self):
        return self.moves.is_empty()

    def step(self):
        move = self.moves.dequeue()
        if move.kind == "range":
            self.low = move.first
            self.high = move.second
        elif move.kind == "check":
            self.checking = move.first
            self.looks += 1
        elif move.kind == "found":
            self.found = move.first

    def update(self, seconds, steps_per_second):
        self.timer += seconds
        while self.timer >= 1 / steps_per_second and not self.is_done():
            self.timer -= 1 / steps_per_second
            self.step()

    def finish(self):
        while not self.is_done():
            self.step()

    def draw(self, surface, area):
        name = "Binary search" if self.binary else "Linear search"
        theme.draw_text(surface, f"{name} for {self.target}", 18, theme.OLD_GOLD,
                        (area.left + 6, area.top + 2), "sans", True)
        status = f"looks: {self.looks}"
        if self.is_done():
            if self.result == -1:
                status += "   not found"
            else:
                status += f"   found at index {self.result}"
        theme.draw_text(surface, status, 16, theme.CREAM, (area.right - 6, area.top + 4), "sans", True, "right")
        count = self.values.size
        width = min(56, (area.width - 12) // max(1, count))
        for index in range(count):
            box = pygame.Rect(area.left + 6 + index * width, area.top + 44, width - 4, 44)
            ruled_out = self.binary and (index < self.low or index > self.high) and self.checking != -1
            fill = theme.SLATE
            if ruled_out:
                fill = theme.MIDNIGHT
            if index == self.found:
                fill = FOUND
            pygame.draw.rect(surface, fill, box, border_radius=4)
            border = theme.MUTED if ruled_out else theme.CREAM
            line = 1
            if index == self.checking and self.found == -1:
                border = theme.OLD_GOLD
                line = 4
            pygame.draw.rect(surface, border, box, width=line, border_radius=4)
            color = theme.MUTED if ruled_out else theme.CREAM
            image = theme.font(15, "sans", True).render(str(self.values.get(index)), True, color)
            surface.blit(image, image.get_rect(center=box.center))
            theme.draw_text(surface, str(index), 11, theme.MUTED, (box.centerx, box.bottom + 2), "sans", align="center")
        if self.binary and self.checking != -1 and self.found == -1:
            self.draw_pointer(surface, area, self.low, "low", width)
            self.draw_pointer(surface, area, self.high, "high", width)

    def draw_pointer(self, surface, area, index, name, width):
        if index < 0 or index >= self.values.size:
            return
        x = area.left + 6 + index * width + (width - 4) // 2
        theme.draw_text(surface, "^ " + name, 13, theme.OLD_GOLD, (x, area.top + 104), "sans", True, "center")
