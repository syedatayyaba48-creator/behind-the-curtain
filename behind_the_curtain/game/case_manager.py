"""
case_manager.py - Finds every case file, keeps the cases in order and tracks
which ones are unlocked and solved.

To add a case, drop a new .json file into cases/. No code changes needed:
the cases are sorted by their "number" field (with our merge sort).

  entries  Array of CaseEntry, sorted by case number (the case select row)
  by_id    HashTable, case ID -> CaseEntry
  errors   Array of messages about case files that could not be loaded;
           a broken file is skipped so the rest of the game still runs

Progress (unlocked, solved, best score) is saved between runs by save.py.
"""

import os

from dsa.array import Array
from dsa.hash_table import HashTable
from dsa.sorting import merge_sort
from game.case_loader import load_case, CaseFileError


class CaseEntry:
    """One case on the case select screen, plus the player's progress on it."""

    def __init__(self, case):
        self.case = case
        self.unlocked = False
        self.solved = False
        self.best_points = -1       # -1 until the case is solved
        self.best_rank = ""


def entry_number(entry):
    """Key function: order cases by their number."""
    return entry.case.number


class CaseManager:
    def __init__(self, folder):
        self.folder = folder
        self.entries = Array()
        self.by_id = HashTable()
        self.errors = Array()
        self.load_all()

    def load_all(self):
        """Load every .json file in the folder once, then sort by case number."""
        try:
            file_names = os.listdir(self.folder)
        except OSError:
            self.errors.append("Cannot find the cases folder: " + self.folder)
            return
        for file_name in file_names:
            if not file_name.endswith(".json"):
                continue
            try:
                case = load_case(os.path.join(self.folder, file_name))
            except CaseFileError as error:
                self.errors.append(str(error))
                continue
            if self.by_id.contains(case.case_id):
                self.errors.append(f"{file_name}: another case already uses the ID {case.case_id}")
                continue
            entry = CaseEntry(case)
            self.entries.append(entry)
            self.by_id.put(case.case_id, entry)
        merge_sort(self.entries, key=entry_number)
        if self.entries.size > 0:
            self.entries.get(0).unlocked = True     # the first case is always open

    def count(self):
        return self.entries.size

    def get(self, position):
        """The CaseEntry at a position in the sorted list."""
        return self.entries.get(position)

    def find(self, case_id):
        """The CaseEntry for a case ID, or None."""
        return self.by_id.get(case_id)

    def mark_solved(self, case_id):
        """Record a solved case and unlock the next one. Returns the entry
        that was just unlocked, or None if there was nothing new to unlock."""
        entry = self.find(case_id)
        if entry is None:
            return None
        entry.solved = True
        for position in range(self.entries.size - 1):
            if self.entries.get(position) is entry:
                following = self.entries.get(position + 1)
                if not following.unlocked:
                    following.unlocked = True
                    return following
        return None

    def record_score(self, case_id, score):
        """Keep a score if it beats the best one so far. Returns True if it
        is a new best."""
        entry = self.find(case_id)
        if entry is None or score.points <= entry.best_points:
            return False
        entry.best_points = score.points
        entry.best_rank = score.rank
        return True

    def unlock_after_solved(self):
        """Make sure the case after every solved case is open (used after
        loading a save, in case new case files were added since)."""
        for position in range(self.entries.size - 1):
            if self.entries.get(position).solved:
                self.entries.get(position + 1).unlocked = True
