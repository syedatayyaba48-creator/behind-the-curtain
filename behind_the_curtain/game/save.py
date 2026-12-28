"""
save.py - Saving and loading the game (save.json, next to main.py).

What is saved:
  sound      on or off
  cases      for each case: unlocked, solved, best points and rank
  open case  the case being played, as its JOURNAL: the list of things the
             player did. Loading starts a fresh investigation and does them
             again, in order, taking them from a Queue. The game always
             reacts the same way to the same actions, so this rebuilds every
             clue, lead, note and conversation exactly as they were.

Delete save.json to start over from scratch. If the file is damaged, the
game says so and starts fresh.
"""

import json
import os

from dsa.stack_queue import Queue
from game.accusation import Accusation, MOTIVE, MEANS, OPPORTUNITY
from game.investigation import Investigation, JournalEntry

SAVE_VERSION = 1


class SaveError(Exception):
    """The save file could not be read, or its actions could not be replayed."""


class SavedGame:
    """What load_game read, apart from the case progress it applied."""

    def __init__(self):
        self.sound_on = True
        self.open_case_id = ""          # "" when no case was in progress
        self.journal = Queue()          # JournalEntries, oldest first


# ----- writing -----

def save_game(path, cases, investigation, sound_on):
    """Write the whole save file. `investigation` is the case in progress,
    or None. A finished case is not saved as open."""
    data = {"version": SAVE_VERSION, "sound": sound_on, "cases": [], "open_case": None}
    for entry in cases.entries:
        data["cases"].append({"id": entry.case.case_id, "unlocked": entry.unlocked,
                              "solved": entry.solved, "best_points": entry.best_points,
                              "best_rank": entry.best_rank})
    if investigation is not None and not investigation.is_over():
        moves = []
        for move in investigation.journal:
            moves.append([move.kind, move.first, move.second, move.third, move.fourth])
        data["open_case"] = {"id": investigation.case.case_id, "journal": moves}
    temporary = path + ".tmp"
    with open(temporary, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=1)
    os.replace(temporary, path)     # swap the new file in, in one step


# ----- reading -----

def load_game(path, cases):
    """Read the save file and apply the case progress to `cases` (a
    CaseManager). Returns a SavedGame, or None if there is no save yet."""
    if not os.path.exists(path):
        return None
    try:
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
        saved = SavedGame()
        saved.sound_on = bool(data.get("sound", True))
        for item in data.get("cases", []):
            entry = cases.find(item["id"])
            if entry is None:
                continue                # that case file is gone
            entry.unlocked = entry.unlocked or bool(item["unlocked"])
            entry.solved = bool(item["solved"])
            entry.best_points = int(item["best_points"])
            entry.best_rank = str(item["best_rank"])
        open_case = data.get("open_case")
        if open_case is not None:
            saved.open_case_id = str(open_case["id"])
            for move in open_case["journal"]:
                saved.journal.enqueue(JournalEntry(str(move[0]), str(move[1]), str(move[2]),
                                                   str(move[3]), str(move[4])))
    except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
        raise SaveError(f"the save file is damaged ({error})")
    cases.unlock_after_solved()
    return saved


def rebuild_investigation(case, journal):
    """Start the case afresh, then replay every saved action in order."""
    investigation = Investigation(case)
    while not journal.is_empty():
        replay(investigation, journal.dequeue())
    return investigation


def replay(investigation, move):
    """Do one saved action again, through the same method the screen used."""
    kind = move.kind
    if kind == "search":
        investigation.search_records(move.first, move.second == "binary")
    elif kind == "lookup":
        investigation.look_up_record(int(move.first), move.second == "avl")
    elif kind == "follow":
        investigation.follow_next_lead()
    elif kind == "postpone":
        investigation.postpone_lead()
    elif kind == "fill":
        investigation.fill_lead_desk()
    elif kind == "note":
        investigation.write_note(move.first, move.second == "top")
    elif kind == "tear":
        investigation.tear_out(move.first == "top")
    elif kind == "untear":
        investigation.undo_tear()
    elif kind == "sort":
        investigation.sort_timeline(move.first)
    elif kind == "expose":
        investigation.expose_contradiction(move.first, move.second)
    elif kind in ("talk", "ask", "back", "restart"):
        replay_question(investigation, move)
    elif kind == "route":
        replay_route(investigation, move)
    elif kind == "accuse":
        investigation.accuse(saved_accusation(move))
    elif kind == "hint":
        investigation.ask_for_hint()
    else:
        raise SaveError("unknown saved action: " + kind)


def replay_question(investigation, move):
    if investigation.case.witness_by_id.get(move.first) is None:
        raise SaveError("the save mentions a witness this case does not have: " + move.first)
    conversation = investigation.talk_to(move.first)
    if move.kind == "ask":
        investigation.ask_question(conversation, move.second)
    elif move.kind == "back":
        investigation.back_a_question(conversation)
    elif move.kind == "restart":
        investigation.start_over(conversation)


def replay_route(investigation, move):
    board = investigation.case.people
    if move.first == "map":
        board = investigation.case.museum
    if board is None or not board.has(move.second) or not board.has(move.third):
        raise SaveError("the save mentions a route this case does not have")
    investigation.trace_route(board, move.second, move.third)


def saved_accusation(move):
    accusation = Accusation()
    if move.first != "":
        accusation.choose_suspect(move.first)
    if move.second != "":
        accusation.attach(MOTIVE, move.second)
    if move.third != "":
        accusation.attach(MEANS, move.third)
    if move.fourth != "":
        accusation.attach(OPPORTUNITY, move.fourth)
    return accusation
