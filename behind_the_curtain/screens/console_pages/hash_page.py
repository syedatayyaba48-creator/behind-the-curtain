"""
hash_page.py - Test Console: our hash table.

Put, get and remove by key, and see which bucket each key lands in:
    bucket = hash(key) % number of buckets
Two keys in one bucket are a collision; they share a chain (a linked list).
When the table is more than 3/4 full it doubles its buckets and moves every
entry to its new bucket (rehashing), so chains stay short and lookups O(1).
"""

from dsa.hash_table import HashTable, hash_key
from screens.console_pages.controls import (VISUAL, op_button, value_box, second_box, read_value,
                                            clicked_label, draw_all)
from visuals.structure_view import draw_hash_table

SAMPLE = (("E1", "case"), ("E2", "clock"), ("E3", "offer"), ("E4", "keys"), ("E5", "broker"),
          ("E6", "alarm"), ("E7", "fuse"), ("E8", "taxi"), ("E9", "photo"))


class HashPage:
    title = "Hash table"
    about = ("Keys map to buckets with a hash function, so put and get take O(1) "
             "on average.")

    def __init__(self, console):
        self.console = console
        self.table = HashTable(8)
        self.key = value_box("Key", 8)
        self.value = second_box("Value", digits_only=False, max_length=8)
        labels = ("Put", "Get", "Remove", "Add 9 clues", "Clear")
        self.buttons = []
        for slot in range(len(labels)):
            self.buttons.append(op_button(labels[slot], slot))
        self.highlight = -1

    def handle_event(self, event):
        if self.key.handle_event(event):
            self.run("Get")
        if self.value.handle_event(event):
            self.run("Put")
        label = clicked_label(self.buttons, event)
        if label != "":
            self.run(label)

    def run(self, label):
        table = self.table
        key = read_value(self.key)
        if label in ("Put", "Get", "Remove") and key is None:
            self.console.say("Type a key first.")
            return
        table.counter.reset()
        buckets = table.capacity
        if label == "Put":
            value = read_value(self.value)
            if value is None:
                self.console.say("Type a value to store as well.")
                return
            table.put(key, value)
            self.key.text = ""
            self.value.text = ""
            message = self.where(key) + f": stored {key} -> {value}."
        elif label == "Get":
            value = table.get(key)
            if value is None:
                message = self.where(key) + f": no entry for {key}."
            else:
                message = self.where(key) + f": {key} -> {value}."
        elif label == "Remove":
            if table.remove(key):
                message = self.where(key) + f": removed {key}."
            else:
                message = f"There is no {key} to remove."
        elif label == "Add 9 clues":
            for key, value in SAMPLE:
                table.put(key, value)
            self.highlight = -1
            message = "Added nine clue IDs. Watch the table grow when it passes 3/4 full."
        else:
            self.table = HashTable(8)
            self.highlight = -1
            self.console.say("A new, empty table with 8 buckets.")
            return
        if table.capacity > buckets:
            message += f" Over 3/4 full: it grew from {buckets} to {table.capacity} buckets and rehashed."
            if label != "Add 9 clues":
                self.highlight = hash_key(key, table.capacity)
        self.console.say(message)
        self.console.show_cost(table.counter)

    def where(self, key):
        """Explain the bucket a key goes to, and remember it for the picture."""
        self.highlight = hash_key(key, self.table.capacity)
        return f"hash({key}) % {self.table.capacity} = bucket {self.highlight}"

    def update(self, seconds):
        pass

    def draw(self, surface):
        draw_hash_table(surface, self.table, VISUAL.inflate(-20, -20), self.highlight)
        draw_all(surface, self.buttons, (self.key, self.value))
