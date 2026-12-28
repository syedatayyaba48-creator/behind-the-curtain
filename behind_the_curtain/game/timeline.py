"""
timeline.py - The Timeline Wall.

The wall holds the case's events (statements and facts), jumbled. The player
sorts them by time with any of our six sorting algorithms, then picks two
events that cannot both be true: a CONTRADICTION. Some contradictions prove
a clue.

TimelineEvent   one card on the wall
Contradiction   two event IDs that clash, the clue they prove and a note
TimelineWall    the wall during one play-through:
                  cards     Array of events in their CURRENT order
                  on_wall   HashTable, event ID -> True
                  exposed   HashTable of contradictions already found
New events appear at the END of the wall when a clue unlocks them, so the
wall needs sorting again (insertion sort is very quick on nearly sorted data).
"""

from dsa.array import Array
from dsa.hash_table import HashTable
from dsa.sorting import run_sort, is_sorted


class TimelineEvent:
    def __init__(self, event_id, time_text, text):
        self.event_id = event_id
        self.time_text = time_text          # "21:45"
        self.minutes = minutes_from(time_text)
        self.text = text
        self.source = ""                    # who or what says so
        self.unlocked_by = None             # evidence ID that puts it on the wall

    def __str__(self):
        return self.time_text + " " + self.text


def minutes_from(time_text):
    """'21:45' -> 1305 (minutes since midnight). Raises ValueError if badly written."""
    hours, minutes = time_text.split(":")
    hours = int(hours)
    minutes = int(minutes)
    if hours < 0 or hours > 23 or minutes < 0 or minutes > 59:
        raise ValueError("no such time: " + time_text)
    return hours * 60 + minutes


def event_minutes(event):
    """Key function: sort events by their time."""
    return event.minutes


class Contradiction:
    def __init__(self, first_id, second_id):
        self.first_id = first_id
        self.second_id = second_id
        self.reveals = None                 # evidence ID, or None
        self.note = ""

    def matches(self, one, other):
        """True if these two event IDs are this pair (in either order)."""
        return ((one == self.first_id and other == self.second_id)
                or (one == self.second_id and other == self.first_id))

    def key(self):
        return self.first_id + "+" + self.second_id


class TimelineWall:
    def __init__(self, case):
        self.case = case
        self.cards = Array()
        self.on_wall = HashTable()
        self.exposed = HashTable()
        self.last_algorithm = ""
        self.last_counter = None            # the StepCounter of the last sort

    def add_new_events(self, inventory):
        """Pin up every event that is now unlocked. Returns how many were added."""
        added = 0
        for event in self.case.timeline:
            if self.on_wall.contains(event.event_id):
                continue
            if event.unlocked_by is None or inventory.has(event.unlocked_by):
                self.cards.append(event)
                self.on_wall.put(event.event_id, True)
                added += 1
        return added

    def is_sorted(self):
        return is_sorted(self.cards, event_minutes)

    def sort(self, algorithm, moves=None):
        """Sort the wall by time with one of the six algorithms. `moves` (a
        Queue) records every compare, swap and write for the animation."""
        self.last_algorithm = algorithm
        self.last_counter = run_sort(algorithm, self.cards, event_minutes, moves)
        return self.last_counter

    def find_contradiction(self, one, other):
        """The Contradiction for these two event IDs, or None."""
        for contradiction in self.case.contradictions:
            if contradiction.matches(one, other):
                return contradiction
        return None

    def count_exposed(self):
        return self.exposed.size
