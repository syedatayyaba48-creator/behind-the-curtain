"""
list_page.py - Test Console: singly, doubly and circular linked lists.

Each kind keeps its own list, so switching tabs does not lose anything.
Adding at the front is O(1) for every kind; removing the last node is O(n)
for a singly list (it must walk to the node before the tail) but O(1) for a
doubly list (tail.prev). A circular list's tail points back to its head, so
rotating it is O(1).
"""

import pygame

from dsa.linked_lists import SinglyLinkedList, DoublyLinkedList, CircularLinkedList
from screens.console_pages.controls import (VISUAL, TOP, op_button, value_box, read_value, mode_buttons,
                                            clicked_mode, draw_modes, clicked_label, draw_all)
from visuals.structure_view import draw_linked_list

KINDS = ("singly", "doubly", "circular")
LABELS = (("Add first", "Add last", "Remove first", "Remove last", "Find",
           "Remove value", "Reverse", "Clear"),
          ("Add first", "Add last", "Remove first", "Remove last", "Find",
           "Remove value", "Backward", "Clear"),
          ("Add first", "Add last", "Remove first", "Rotate", "Find",
           "Remove value", "Rotate back", "Clear"))


class LinkedListPage:
    title = "Linked lists"
    about = ("Nodes linked by next (and prev) pointers. No shifting, but reaching "
             "the i-th node means walking there.")

    def __init__(self, console):
        self.console = console
        self.lists = (SinglyLinkedList(), DoublyLinkedList(), CircularLinkedList())
        for linked_list in self.lists:
            for value in (3, 8, 5):
                linked_list.add_last(value)
        self.modes = mode_buttons(("Singly", "Doubly", "Circular"))
        self.value = value_box("Value")
        self.kind = 0
        self.highlight = None
        self.make_buttons()

    def make_buttons(self):
        self.buttons = []
        labels = LABELS[self.kind]
        for slot in range(len(labels)):
            self.buttons.append(op_button(labels[slot], slot))

    def handle_event(self, event):
        mode = clicked_mode(self.modes, event)
        if mode != -1:
            self.kind = mode
            self.highlight = None
            self.make_buttons()
            return
        if self.value.handle_event(event):
            self.run("Add last")
        label = clicked_label(self.buttons, event)
        if label != "":
            self.run(label)

    def run(self, label):
        linked_list = self.lists[self.kind]
        value = read_value(self.value)
        if label in ("Add first", "Add last", "Find", "Remove value") and value is None:
            self.console.say("Type a value first.")
            return
        linked_list.counter.reset()
        self.highlight = None
        try:
            message = self.apply(linked_list, label, value)
        except IndexError as error:
            self.console.say("Not possible: " + str(error) + ".")
            return
        if label in ("Add first", "Add last"):
            self.value.text = ""
        self.console.say(message)
        self.console.show_cost(linked_list.counter)

    def apply(self, linked_list, label, value):
        if label == "Add first":
            linked_list.add_first(value)
            self.highlight = value
            return f"Added {value} at the head. O(1): only the head pointer changed."
        if label == "Add last":
            linked_list.add_last(value)
            self.highlight = value
            return f"Added {value} at the tail. O(1) thanks to the tail pointer."
        if label == "Remove first":
            return f"Removed {linked_list.remove_first()} from the head. O(1)."
        if label == "Remove last":
            removed = linked_list.remove_last()
            if self.kind == 0:
                return f"Removed {removed}. O(n): a singly list walks to the node before the tail."
            return f"Removed {removed}. O(1): the tail's prev pointer leads straight back."
        if label == "Find":
            index = linked_list.index_of(value)
            if index == -1:
                return f"{value} is not in the list (walked every node)."
            self.highlight = value
            return f"Found {value}, {index} hops from the head."
        if label == "Remove value":
            if linked_list.remove(value):
                return f"Removed the first node holding {value}: its neighbours now link past it."
            return f"{value} is not in the list."
        if label == "Reverse":
            linked_list.reverse()
            return "Reversed: every next pointer now points the other way."
        if label == "Backward":
            values = ""
            for item in linked_list.backward():
                values += str(item) + "  "
            return "Walking back from the tail with prev: " + values
        if label == "Rotate":
            linked_list.rotate()
            return "Rotated: the head moved one step along. O(1) in a circle."
        if label == "Rotate back":
            linked_list.rotate_back()
            return "Rotated back one step. O(n): there is no prev, so it walks round."
        linked_list.clear()
        return "Cleared: head = None."

    def update(self, seconds):
        pass

    def draw(self, surface):
        draw_modes(surface, self.modes, self.kind)
        area = pygame.Rect(VISUAL.left + 10, TOP, VISUAL.width - 20, VISUAL.bottom - TOP - 10)
        draw_linked_list(surface, self.lists[self.kind], area, KINDS[self.kind], self.highlight)
        draw_all(surface, self.buttons, (self.value,))
