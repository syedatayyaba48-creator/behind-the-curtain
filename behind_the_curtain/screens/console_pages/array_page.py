"""
array_page.py - Test Console: our Array class.

Append, insert, remove, set and find, and watch the fixed block grow (it
doubles and copies every item) when it is full. Every operation shows its
cost: writes and shifts are steps, looks are comparisons.
"""

from dsa.array import Array
from screens.console_pages.controls import (VISUAL, op_button, value_box, second_box, read_value,
                                            read_number, clicked_label, draw_all)
from visuals.structure_view import draw_array


class ArrayPage:
    title = "Array"
    about = ("A fixed block of slots. When it is full, append makes a block twice as "
             "big and copies every item across.")

    def __init__(self, console):
        self.console = console
        self.array = Array(4)
        for value in (12, 7, 30):
            self.array.append(value)
        self.value = value_box("Value")
        self.index = second_box("Index")
        labels = ("Append", "Insert at", "Remove at", "Set at", "Find", "Clear")
        self.buttons = []
        for slot in range(len(labels)):
            self.buttons.append(op_button(labels[slot], slot))
        self.highlight = -1

    def handle_event(self, event):
        if self.value.handle_event(event):          # Enter in the value box appends
            self.run("Append")
        self.index.handle_event(event)
        label = clicked_label(self.buttons, event)
        if label != "":
            self.run(label)

    def run(self, label):
        array = self.array
        value = read_value(self.value)
        index = read_number(self.index)
        if label in ("Append", "Insert at", "Set at", "Find") and value is None:
            self.console.say("Type a value first.")
            return
        if label in ("Insert at", "Remove at", "Set at") and index is None:
            self.console.say("Type an index first.")
            return
        array.counter.reset()
        capacity = array.capacity
        try:
            if label == "Append":
                array.append(value)
                self.highlight = array.size - 1
                message = f"Appended {value} at index {self.highlight}."
            elif label == "Insert at":
                array.insert(index, value)
                self.highlight = index
                message = f"Inserted {value} at index {index}: the items after it shifted right."
            elif label == "Remove at":
                removed = array.remove_at(index)
                self.highlight = -1
                message = f"Removed {removed} from index {index}: the items after it shifted left."
            elif label == "Set at":
                array.set(index, value)
                self.highlight = index
                message = f"Index {index} now holds {value}. Nothing else moved."
            elif label == "Find":
                self.highlight = array.index_of(value)
                if self.highlight == -1:
                    message = f"{value} is not in the array (looked at every item)."
                else:
                    message = f"Found {value} at index {self.highlight}."
            else:
                array.clear()
                self.highlight = -1
                message = "Cleared: size is 0 again, the block keeps its slots."
        except IndexError as error:
            self.console.say("Not possible: " + str(error) + ".")
            return
        if label in ("Append", "Insert at", "Set at"):
            self.value.text = ""                    # ready for the next value
        if array.capacity > capacity:
            message += f" The block was full, so it grew from {capacity} to {array.capacity} slots."
        self.console.say(message)
        self.console.show_cost(array.counter)

    def update(self, seconds):
        pass

    def draw(self, surface):
        draw_array(surface, self.array, VISUAL.inflate(-20, -20), self.highlight)
        draw_all(surface, self.buttons, (self.value, self.index))
