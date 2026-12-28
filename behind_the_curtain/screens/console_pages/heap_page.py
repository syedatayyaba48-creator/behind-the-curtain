"""
heap_page.py - Test Console: min-heap and max-heap.

A heap is a tree kept in an Array: the children of slot i are slots 2i+1
and 2i+2. Every parent beats its children (smaller in a min-heap, bigger in
a max-heap), so the best item is always in slot 0. Push adds at the end and
sifts up; pop takes slot 0, moves the last item there and sifts down. Both
are O(log n).
"""

import random

import pygame

from dsa.heap import Heap
from screens.console_pages.controls import (VISUAL, TOP, op_button, value_box, read_number, mode_buttons,
                                            clicked_mode, draw_modes, clicked_label, draw_all)
from visuals.structure_view import draw_heap


class HeapPage:
    title = "Heap"
    about = ("A tree stored in an Array. The smallest (or biggest) item is always on "
             "top, and push and pop are O(log n).")

    def __init__(self, console):
        self.console = console
        self.heaps = (Heap(), Heap(max_heap=True))
        for heap in self.heaps:
            for value in (40, 15, 62, 8, 23):
                heap.push(value)
        self.modes = mode_buttons(("Min-heap", "Max-heap"))
        self.value = value_box("Number", 3)
        labels = ("Push", "Pop", "Peek", "Push 5 random", "Clear")
        self.buttons = []
        for slot in range(len(labels)):
            self.buttons.append(op_button(labels[slot], slot))
        self.kind = 0

    def handle_event(self, event):
        mode = clicked_mode(self.modes, event)
        if mode != -1:
            self.kind = mode
            return
        if self.value.handle_event(event):
            self.run("Push")
        label = clicked_label(self.buttons, event)
        if label != "":
            self.run(label)

    def run(self, label):
        heap = self.heaps[self.kind]
        heap.counter.reset()
        top = "smallest"
        if heap.max_heap:
            top = "biggest"
        try:
            if label == "Push":
                number = read_number(self.value)
                if number is None:
                    self.console.say("Type a whole number first.")
                    return
                heap.push(number)
                self.value.text = ""
                message = f"Pushed {number}: added at the end, then sifted up past any weaker parents."
            elif label == "Pop":
                message = f"Popped {heap.pop()}, the {top}. The last item moved to the top and sifted down."
            elif label == "Peek":
                message = f"The {top} is {heap.peek()}, always in slot 0."
            elif label == "Push 5 random":
                for count in range(5):
                    heap.push(random.randint(1, 99))
                message = "Pushed five random numbers."
            else:
                heap.clear()
                message = "Cleared."
        except IndexError as error:
            self.console.say("Not possible: " + str(error) + ".")
            return
        self.console.say(message)
        self.console.show_cost(heap.counter)

    def update(self, seconds):
        pass

    def draw(self, surface):
        draw_modes(surface, self.modes, self.kind)
        area = pygame.Rect(VISUAL.left + 10, TOP, VISUAL.width - 20, VISUAL.bottom - TOP - 10)
        draw_heap(surface, self.heaps[self.kind].items, area)
        draw_all(surface, self.buttons, (self.value,))
