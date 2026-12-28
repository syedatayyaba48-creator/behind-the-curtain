"""
stack_page.py - Test Console: stack, queue, circular queue and deque.

    Stack           last in, first out (push and pop at the top)
    Queue           first in, first out (enqueue at the rear, dequeue at the front)
    Circular queue  a queue in a fixed block of slots: FRONT and REAR go
                    round with % (modulo), so nothing ever shifts
    Deque           add or remove at either end

Every operation here is O(1).
"""

import pygame

from dsa.stack_queue import Stack, Queue, CircularQueue, Deque
from screens.console_pages.controls import (VISUAL, TOP, op_button, value_box, read_value, mode_buttons,
                                            clicked_mode, draw_modes, clicked_label, draw_all)
from visuals.structure_view import draw_stack, draw_row, draw_circular_queue

CIRCLE_SLOTS = 6
LABELS = (("Push", "Pop", "Peek", "Clear"),
          ("Enqueue", "Dequeue", "Peek", "Clear"),
          ("Enqueue", "Dequeue", "Peek", "Clear"),
          ("Add front", "Add back", "Remove front", "Remove back", "Peek front", "Peek back", "Clear"))
NEEDS_VALUE = ("Push", "Enqueue", "Add front", "Add back")


class StackQueuePage:
    title = "Stack & queues"
    about = ("Stack: last in, first out. Queue: first in, first out. "
             "Every operation is O(1).")

    def __init__(self, console):
        self.console = console
        self.stack = Stack()
        self.queue = Queue()
        self.circle = CircularQueue(CIRCLE_SLOTS)
        self.deque = Deque()
        for value in (4, 9, 2):
            self.stack.push(value)
            self.queue.enqueue(value)
            self.circle.enqueue(value)
            self.deque.add_back(value)
        self.modes = mode_buttons(("Stack", "Queue", "Circular queue", "Deque"))
        self.value = value_box("Value")
        self.kind = 0
        self.make_buttons()

    def make_buttons(self):
        self.buttons = []
        labels = LABELS[self.kind]
        for slot in range(len(labels)):
            self.buttons.append(op_button(labels[slot], slot))

    def current(self):
        return (self.stack, self.queue, self.circle, self.deque)[self.kind]

    def handle_event(self, event):
        mode = clicked_mode(self.modes, event)
        if mode != -1:
            self.kind = mode
            self.make_buttons()
            return
        if self.value.handle_event(event):
            self.run(LABELS[self.kind][0])          # Enter: push / enqueue / add front
        label = clicked_label(self.buttons, event)
        if label != "":
            self.run(label)

    def run(self, label):
        value = read_value(self.value)
        if label in NEEDS_VALUE and value is None:
            self.console.say("Type a value first.")
            return
        structure = self.current()
        structure.counter.reset()
        try:
            message = self.apply(structure, label, value)
        except IndexError as error:
            self.console.say("Not possible: " + str(error) + ".")
            return
        if label in NEEDS_VALUE:
            self.value.text = ""
        self.console.say(message)
        self.console.show_cost(structure.counter)

    def apply(self, structure, label, value):
        if label == "Push":
            structure.push(value)
            return f"Pushed {value} on top."
        if label == "Pop":
            return f"Popped {structure.pop()} from the top: the last one in is the first out."
        if label == "Enqueue":
            structure.enqueue(value)
            return f"{value} joined at the rear."
        if label == "Dequeue":
            return f"{structure.dequeue()} left from the front: the first one in is the first out."
        if label == "Peek":
            return f"Next out: {structure.peek()} (peeking removes nothing)."
        if label == "Add front":
            structure.add_front(value)
            return f"Added {value} at the front."
        if label == "Add back":
            structure.add_back(value)
            return f"Added {value} at the back."
        if label == "Remove front":
            return f"Removed {structure.remove_front()} from the front."
        if label == "Remove back":
            return f"Removed {structure.remove_back()} from the back."
        if label == "Peek front":
            return f"Front: {structure.peek_front()}"
        if label == "Peek back":
            return f"Back: {structure.peek_back()}"
        structure.clear()
        return "Cleared."

    def update(self, seconds):
        pass

    def draw(self, surface):
        draw_modes(surface, self.modes, self.kind)
        area = pygame.Rect(VISUAL.left + 10, TOP, VISUAL.width - 20, VISUAL.bottom - TOP - 10)
        if self.kind == 0:
            draw_stack(surface, self.stack, area)
        elif self.kind == 1:
            draw_row(surface, values_of(self.queue), area, "FRONT", "REAR")
        elif self.kind == 2:
            draw_circular_queue(surface, self.circle, area)
        else:
            draw_row(surface, values_of(self.deque), area, "FRONT", "BACK")
        draw_all(surface, self.buttons, (self.value,))


def values_of(structure):
    """The items of a queue or deque, front first, as a plain list for drawing."""
    values = []
    for value in structure:
        values.append(value)
    return values
