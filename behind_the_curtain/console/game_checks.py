"""
game_checks.py - Self-checks for the game logic in game/ (Phase 3).
The Phase 5 tools have their own file: tool_checks.py.
They run as part of:  python text_console.py check
"""

import json
import os
import tempfile

from dsa.counter import StepCounter
from game.accusation import Accusation, MOTIVE, MEANS, OPPORTUNITY
from game.case_loader import load_case, build_case, findable_evidence, CaseFileError
from game.case_manager import CaseManager
from game.investigation import Investigation, subject_key
from dsa.sorting import is_sorted

PROJECT_FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIRST_CASE = os.path.join(PROJECT_FOLDER, "cases", "case_01_nightingale.json")


def tiny_case(case_id="tiny", number=1):
    """A very small but complete case, as json.load would give it back."""
    return {
        "id": case_id, "number": number, "title": "Tiny case " + str(number),
        "tagline": "A test case.", "objective": "Find the thief.",
        "briefing": ["A pie was stolen."],
        "suspects": [
            {"id": "A", "name": "Ann", "role": "Cook", "statement": "s",
             "why_suspected": "w", "cleared_reason": "Ann was asleep."},
            {"id": "B", "name": "Ben", "role": "Guard", "statement": "s",
             "why_suspected": "w", "cleared_reason": "Ben was away."},
            {"id": "C", "name": "Cal", "role": "Baker", "statement": "s",
             "why_suspected": "w"},
        ],
        "evidence": [
            {"id": "E1", "name": "Crumbs", "kind": "Object", "description": "d", "start": True},
            {"id": "E2", "name": "Receipt", "kind": "Document", "description": "d"},
            {"id": "E3", "name": "Photo", "kind": "Photo", "description": "d", "photo": "p.png"},
        ],
        "records": [
            {"number": 2, "subject": "Cal", "kind": "Bank", "text": "t", "reveals": "E2"},
            {"number": 1, "subject": "Ann", "kind": "File", "text": "t"},
        ],
        "leads": [
            {"id": "L1", "title": "Check the yard", "text": "t", "reveals": ["E3"],
             "unlocked_by": "E2"},
        ],
        "solution": {"culprit": "C", "motive": ["E2"], "means": ["E1"],
                     "opportunity": ["E3"], "summary": "Cal did it.", "steps": ["Step."]},
    }


def error_from(raw):
    """The CaseFileError message for broken data, or "" if it loaded fine."""
    try:
        build_case(raw, "test.json")
    except CaseFileError as error:
        return str(error)
    return ""


def run_checks(report):
    check_loader(report)
    check_case_errors(report)
    check_manager(report)
    check_investigation(report)
    check_accusations(report)
    check_full_solve(report)


# ======================================================================

def check_loader(report):
    report.section("Game: loading case 1")
    case = load_case(FIRST_CASE)
    report.check("case 1 loads with 5 suspects, 15 clues, 15 records, 7 leads",
                 case.suspects.count() == 5 and case.evidence.count() == 15
                 and case.records.count() == 15 and case.leads.size == 7)
    report.check("tries = suspects - 2 = 3", case.tries_allowed() == 3)
    report.check("suspects are found by ID through the hash table",
                 case.suspects.get("S2").name == "Victor Hale" and case.suspects.get("S9") is None)
    report.check("records are sorted by subject for binary search",
                 is_sorted(case.records.by_subject, subject_key))
    report.check("record numbers in filing order make a plain BST 15 tall; the AVL is 4",
                 case.records.plain_index.height() == 15
                 and case.records.balanced_index.height() == 4)
    found = findable_evidence(case)
    report.check("the motive, means and opportunity clues can all be found",
                 found.contains("E5") and found.contains("E6") and found.contains("E9"))


def check_case_errors(report):
    report.section("Game: case file mistakes are explained")
    report.check("the tiny test case loads", error_from(tiny_case()) == "")

    raw = tiny_case()
    del raw["title"]
    report.check("a missing field is named", "missing 'title'" in error_from(raw))

    raw = tiny_case()
    raw["leads"][0]["reveals"] = ["E99"]
    report.check("a clue that does not exist is named", "E99" in error_from(raw))

    raw = tiny_case()
    raw["suspects"][1]["id"] = "A"
    report.check("two suspects with one ID are caught", "share the ID A" in error_from(raw))

    raw = tiny_case()
    del raw["suspects"][0]["cleared_reason"]
    report.check("an innocent suspect needs a cleared_reason",
                 "cleared_reason" in error_from(raw))

    raw = tiny_case()
    raw["leads"][0]["unlocked_by"] = "E3"       # the photo now unlocks its own lead
    report.check("a case that can never be solved is caught",
                 "cannot be solved" in error_from(raw))

    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "broken.json")
        with open(path, "w", encoding="utf-8") as file:
            file.write('{"id": "oops", ')
        try:
            load_case(path)
            message = ""
        except CaseFileError as error:
            message = str(error)
    report.check("a file that is not valid JSON is reported", "not valid JSON" in message)


def check_manager(report):
    report.section("Game: case manager")
    with tempfile.TemporaryDirectory() as folder:
        # file names in the "wrong" order: the manager sorts by case number
        for file_name, case_id, number in (("a_second.json", "second", 2),
                                           ("b_first.json", "first", 1)):
            with open(os.path.join(folder, file_name), "w", encoding="utf-8") as file:
                json.dump(tiny_case(case_id, number), file)
        with open(os.path.join(folder, "c_broken.json"), "w", encoding="utf-8") as file:
            file.write("not json at all")
        manager = CaseManager(folder)
        report.check("cases are sorted by number, not file name",
                     manager.count() == 2 and manager.get(0).case.case_id == "first")
        report.check("a broken file is reported but does not stop the others",
                     manager.errors.size == 1)
        report.check("only the first case starts unlocked",
                     manager.get(0).unlocked and not manager.get(1).unlocked)
        unlocked = manager.mark_solved("first")
        report.check("solving case 1 unlocks case 2",
                     unlocked is manager.get(1) and manager.get(1).unlocked
                     and manager.get(0).solved)
        report.check("solving the last case unlocks nothing", manager.mark_solved("second") is None)


def check_investigation(report):
    report.section("Game: investigation")
    play = Investigation(load_case(FIRST_CASE))
    report.check("play starts with the 2 crime-scene clues",
                 play.inventory.count() == 2 and play.inventory.has("E1")
                 and play.inventory.has("E2"))
    report.check("the desk holds 3 leads, most urgent first",
                 len(play.leads.desk) == 3 and play.leads.desk.peek().lead_id == "L2")

    linear = StepCounter()
    binary = StepCounter()
    by_linear = play.case.records.search_by_name("clara voss", False, linear)
    by_binary = play.search_records("Clara Voss", True, binary)
    report.check("linear and binary search find the same 2 records about Clara",
                 by_linear.size == 2 and by_binary.size == 2)
    report.check("binary search needs fewer comparisons than linear (15)",
                 linear.comparisons == 15 and binary.comparisons < linear.comparisons)

    play.search_records("Haldane & Rook", True)
    report.check("finding a record that proves a clue adds it to the inventory",
                 play.inventory.has("E5") and play.just_found.size == 1)
    record = play.look_up_record(1010)
    report.check("looking up record 1010 by number finds the alarm log",
                 record is not None and record.kind == "Alarm log" and play.inventory.has("E6"))

    lead = play.follow_next_lead()
    report.check("following the front lead finds its clue",
                 lead.lead_id == "L2" and play.inventory.has("E4"))
    report.check("that clue unlocks a new lead (L6)",
                 play.leads.status.get("L6") is not None)
    play.search_records("Iris Kane", True)
    report.check("the taxi booking unlocks 'Ask Iris for her photos'",
                 play.leads.status.get("L5") is not None)

    report.check("every find writes a note, newest first",
                 play.notebook.peek_front() == "Found: Taxi booking")
    report.check("the trail keeps every action in order",
                 play.trail.get(0) == "Found Empty display case (at the crime scene)")
    for n in range(40):
        play.add_note("note " + str(n))
    report.check("the notebook keeps at most 30 notes (oldest dropped)",
                 len(play.notebook) == 30 and play.notebook.peek_front() == "note 39")


def ready_play():
    """An investigation of case 1 with every clue already found."""
    play = Investigation(load_case(FIRST_CASE))
    for evidence in play.case.evidence:
        play.discover(evidence.evidence_id, "test")
    return play


def accuse(play, suspect_id, motive, means, opportunity):
    accusation = Accusation()
    accusation.choose_suspect(suspect_id)
    accusation.attach(MOTIVE, motive)
    accusation.attach(MEANS, means)
    accusation.attach(OPPORTUNITY, opportunity)
    return play.accuse(accusation)


def check_accusations(report):
    report.section("Game: accusation rules")
    play = ready_play()
    verdict = play.accuse(Accusation())
    report.check("an empty accusation is thrown out and costs nothing",
                 verdict.outcome == "rejected" and play.tries_left() == 3)

    half = Accusation()
    half.choose_suspect("S1")
    half.attach(MOTIVE, "E5")
    verdict = play.accuse(half)
    report.check("a missing slot is thrown out and costs nothing",
                 verdict.outcome == "rejected" and "means" in verdict.lines.get(0)
                 and play.tries_left() == 3)

    fresh = Investigation(play.case)
    verdict = accuse(fresh, "S1", "E5", "E6", "E9")
    report.check("evidence you have not found yet is refused",
                 verdict.outcome == "rejected" and fresh.tries_left() == 3)

    verdict = accuse(play, "S2", "E3", "E4", "E10")
    report.check("accusing an innocent suspect clears them and costs a try",
                 verdict.outcome == "cleared" and play.is_cleared("S2")
                 and play.tries_left() == 2)
    verdict = accuse(play, "S2", "E3", "E4", "E10")
    report.check("a cleared suspect cannot be accused again (free)",
                 verdict.outcome == "rejected" and play.tries_left() == 2)

    verdict = accuse(play, "S1", "E3", "E6", "E9")
    report.check("the right suspect with the wrong motive still costs a try",
                 verdict.outcome == "not proven" and play.tries_left() == 1
                 and not play.is_cleared("S1"))
    report.check("the feedback says which part did not hold up",
                 verdict.lines.get(0) == "Motive: does NOT hold up."
                 and verdict.lines.get(1) == "Means: holds up.")

    draft = Accusation()
    draft.choose_suspect("S4")
    draft.attach(MOTIVE, "E7")
    draft.undo()
    report.check("undo steps back one change (a Stack of earlier versions)",
                 draft.suspect_id == "S4" and draft.motive is None)

    verdict = accuse(play, "S4", "E7", "E11", "E8")
    report.check("using the last try on a wrong guess fails the case",
                 verdict.case_failed and play.rules.failed and play.is_over())
    report.check("the history Stack has the latest accusation on top",
                 play.rules.history.peek() is verdict and len(play.rules.history) == 3)
    verdict = accuse(play, "S1", "E5", "E6", "E9")
    report.check("no accusations count after the case is closed",
                 verdict.outcome == "rejected")

    winner = ready_play()
    verdict = accuse(winner, "S1", "E5", "E4", "E9")
    report.check("right suspect + motive + means + opportunity solves the case",
                 verdict.outcome == "solved" and winner.rules.solved
                 and winner.tries_left() == 3)


def check_full_solve(report):
    report.section("Game: a full play-through")
    play = Investigation(load_case(FIRST_CASE))
    play.search_records("Haldane & Rook", True)          # motive
    play.search_records("Security Panel", False)         # means
    play.search_records("Iris Kane", True)               # unlocks the photo lead
    while play.follow_next_lead() is not None:           # work the whole desk
        pass
    verdict = accuse(play, "S1", "E5", "E6", "E9")
    report.check("case 1 can be solved with the records computer and the lead desk",
                 verdict.outcome == "solved")
    report.check("the solution can be replayed step by step",
                 play.case.solution.steps.size == 7)
