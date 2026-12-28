"""
case_checks.py - Self-checks for Phase 6: every case file, hints, scoring
and saving. They run as part of:  python text_console.py check

The strongest check here plays every case the lazy way: it asks for a hint,
does exactly what the hint says, and repeats. If a case cannot be solved
like that, the hints (or the case file) have a mistake.
"""

import os
import tempfile

from game.case_loader import build_case, findable_evidence
from game.case_manager import CaseManager
from game.hints import next_hint
from game.investigation import Investigation
from game.save import save_game, load_game, rebuild_investigation, replay, SaveError
from game.scoring import score_investigation, rank_for
from game.investigation import JournalEntry
from console.game_checks import tiny_case, error_from, accuse

CASES_FOLDER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cases")


def run_checks(report):
    check_case_files(report)
    check_hint_bot(report)
    check_other_routes(report)
    check_midnight(report)
    check_hints(report)
    check_scoring(report)
    check_saving(report)


# ----- a player who only follows hints -----

def do_hint(play, hint):
    """Do exactly what a hint says, like a player would."""
    case = play.case
    if hint.action == "search":
        play.search_records(hint.first, True)
    elif hint.action == "follow":
        for attempt in range(10):
            if play.leads.status.get(hint.first) == "done":
                break
            desk = play.leads.desk
            if play.leads.status.get(hint.first) == "on desk" and desk.peek().lead_id != hint.first:
                play.postpone_lead()                # bring it to the front
            else:
                play.follow_next_lead()
    elif hint.action == "ask":
        talk = play.talk_to(hint.first)
        play.start_over(talk)
        for side in hint.second:
            play.ask_question(talk, side)
    elif hint.action == "expose":
        if not play.timeline.is_sorted():
            play.sort_timeline("insertion")
        play.expose_contradiction(hint.first, hint.second)
    elif hint.action == "route":
        board = case.people
        if hint.first == "map":
            board = case.museum
        play.trace_route(board, hint.second, hint.third)
    elif hint.action == "accuse":
        accuse(play, hint.first, hint.second, hint.third, hint.fourth)


def solve_with_hints(case, most=40):
    """Follow hints until the case is over. Returns the Investigation."""
    play = Investigation(case)
    for turn in range(most):
        if play.is_over():
            break
        do_hint(play, next_hint(play))
    return play


# ======================================================================

def check_case_files(report):
    report.section("Cases: every case file")
    cases = CaseManager(CASES_FOLDER)
    report.check("the three case files load without errors", cases.count() >= 3 and cases.errors.size == 0)
    report.check("they are in order: 1 Nightingale, 2 Encore, 3 Emerald",
                 cases.get(0).case.case_id == "nightingale" and cases.get(1).case.case_id == "encore"
                 and cases.get(2).case.case_id == "emerald")
    every_clue = True
    for position in range(cases.count()):
        case = cases.get(position).case
        if findable_evidence(case).size != case.evidence.count():
            every_clue = False
    report.check("every clue of every case can be found", every_clue)
    case = cases.get(2).case
    report.check("case 3 has six suspects, so four tries", case.suspects.count() == 6 and case.tries_allowed() == 4)


def check_hint_bot(report):
    report.section("Cases: following only the hints solves every case")
    cases = CaseManager(CASES_FOLDER)
    for position in range(cases.count()):
        case = cases.get(position).case
        play = solve_with_hints(case)
        report.check(f"case {case.number}, {case.title}: solved with hints alone",
                     play.rules.solved and play.tries_left() == case.tries_allowed())


def check_other_routes(report):
    report.section("Cases: the routes the hints do not take")
    cases = CaseManager(CASES_FOLDER)
    encore = cases.find("encore").case
    play = Investigation(encore)
    play.trace_route(encore.people, "Felix Arden", "Dock Street Pawnbrokers")
    report.check("case 2: the people board links Felix to the pawnbroker (E13) and a new lead",
                 play.inventory.has("E13") and play.leads.status.get("L7") is not None)
    play.search_records("Dock Street Pawnbrokers", True)
    play.ask_question(play.talk_to("W2"), "a")
    play.ask_question(play.talk_to("W1"), "a")
    route = play.trace_route(encore.museum, "Prompt Desk", "Dressing Room 1")
    report.check("case 2: Dijkstra finds the trap-room shortcut, 2 minutes (E14)",
                 route.distance == 2 and play.inventory.has("E14"))
    verdict = accuse(play, "S2", "E5", "E7", "E9")
    report.check("case 2: ledger + dresser + Pip's account convict Felix", verdict.outcome == "solved")

    play = Investigation(encore)
    play.search_records("Prompt Desk", True)
    play.sort_timeline("heap")
    play.expose_contradiction("T5", "T6")
    report.check("case 2: the cue log clashes with Felix's statement and proves Pip's account",
                 play.inventory.has("E9"))

    emerald = cases.find("emerald").case
    play = Investigation(emerald)
    play.ask_question(play.talk_to("W3"), "a")      # the band leader: the set list
    play.sort_timeline("merge")
    play.expose_contradiction("T6", "T12")
    report.check("case 3: the waltz began at 00:10, so Ingrid's alibi breaks (E9)", play.inventory.has("E9"))
    play.sort_timeline("insertion")                 # the confession pinned new events at the end
    play.expose_contradiction("T5", "T6")
    report.check("case 3: the fox mask cannot be on two faces (a note, no clue)",
                 play.timeline.count_exposed() == 2)
    play.trace_route(emerald.people, "Ingrid Holm", "Ritter Locksmiths")
    play.follow_next_lead()                         # L1, then L2: the cabinet loan log
    play.follow_next_lead()
    play.search_records("Holm Jewellers", True)
    verdict = accuse(play, "S4", "E5", "E7", "E9")
    report.check("case 3: notes + cabinet loan + nephew's confession convict Ingrid",
                 verdict.outcome == "solved" and play.inventory.has("E13"))
    play = Investigation(emerald)
    verdict = accuse(play, "S6", "E1", "E2", "E1")
    report.check("case 3: a wrong accusation clears Beatrix and costs one of four tries",
                 verdict.outcome == "cleared" and play.tries_left() == 3)


def check_midnight(report):
    report.section("Cases: a timeline that runs past midnight")
    cases = CaseManager(CASES_FOLDER)
    play = Investigation(cases.find("emerald").case)
    play.search_records("Cloakroom", True)
    play.sort_timeline("quick")
    cards = play.timeline.cards
    report.check("with day_starts_at 12:00, 00:02 and 00:05 sort after 23:58",
                 cards.get(cards.size - 1).time_text == "00:05" and cards.get(0).time_text == "21:00")
    raw = tiny_case()
    raw["day_starts_at"] = "noon"
    report.check("a badly written day_starts_at is caught", "day_starts_at" in error_from(raw))
    raw = tiny_case()
    raw["timeline"] = [{"id": "T1", "time": "25:99", "text": "x"}]
    report.check("a time that cannot exist (25:99) is caught", "must look like 21:45" in error_from(raw))


def check_hints(report):
    report.section("Hints")
    raw = tiny_case()
    raw["solution"]["motive"] = ["E1"]              # motive and means are already found...
    play = Investigation(build_case(raw, "test.json"))
    hint = next_hint(play)                          # ...the photo (E3) needs lead L1, locked by E2
    report.check("a locked clue is followed back (recursion) to the record that unlocks it",
                 hint.depth == 1 and hint.action == "search" and hint.first == "Cal"
                 and "first need another clue" in hint.short)
    first = play.ask_for_hint()
    second = play.ask_for_hint()
    report.check("the first hint names the tool, asking again says exactly what to do",
                 "Search Lab" in first and "search the records for 'Cal'" in second)
    report.check("hints are counted and written in the notebook",
                 play.hints_used == 2 and play.notebook.peek_front() == "Hint: " + second)
    play.search_records("Cal", True)
    play.follow_next_lead()
    hint = next_hint(play)
    report.check("with a clue for every slot, the last hint names the thief and the clues",
                 hint.action == "accuse" and hint.first == "C" and "Cal" in hint.full)


def check_scoring(report):
    report.section("Scoring")
    cases = CaseManager(CASES_FOLDER)
    case = cases.find("nightingale").case
    play = Investigation(case)
    play.search_records("Haldane & Rook", True)
    play.follow_next_lead()
    play.ask_question(play.talk_to("W1"), "a")
    accuse(play, "S1", "E5", "E4", "E12")
    score = score_investigation(play)
    report.check("a clean solve within par scores 1000, rank S", score.points == 1000 and score.rank == "S")
    play = Investigation(case)
    play.ask_for_hint()
    play.ask_for_hint()
    play.search_records("Haldane & Rook", True)
    play.follow_next_lead()
    play.ask_question(play.talk_to("W1"), "a")
    accuse(play, "S2", "E5", "E4", "E12")            # wrong: Victor is cleared, one try gone
    accuse(play, "S1", "E5", "E4", "E12")
    score = score_investigation(play)
    report.check("one try used and two hints: 1000 - 150 - 100 = 750, rank A",
                 score.points == 750 and score.rank == "A" and score.lines.size == 3)
    for extra in range(30):
        play.search_records("Nobody", False)
    score = score_investigation(play)
    over = play.actions - case.par_actions
    report.check("every action over par costs 5 points",
                 over > 0 and score.points == 750 - 5 * over)
    report.check("rank edges: 900 is S, 899 is A, 550 is B, 549 is C",
                 rank_for(900) == "S" and rank_for(899) == "A" and rank_for(550) == "B" and rank_for(549) == "C")
    entry = cases.find("nightingale")
    first_best = cases.record_score("nightingale", score)
    worse = score_investigation(play)
    worse.points = 10
    report.check("the best score is kept, a worse one is not",
                 first_best and not cases.record_score("nightingale", worse)
                 and entry.best_points == score.points)


def check_saving(report):
    report.section("Saving and loading (save.json)")
    folder = tempfile.mkdtemp()
    path = os.path.join(folder, "save.json")
    cases = CaseManager(CASES_FOLDER)
    report.check("with no save file yet, loading finds nothing", load_game(path, cases) is None)
    case = cases.find("nightingale").case
    play = Investigation(case)
    play.search_records("Iris Kane", True)
    play.follow_next_lead()
    play.write_note("Check the coat", True)
    play.tear_out(False)
    play.sort_timeline("bubble")
    talk = play.talk_to("W2")
    play.ask_question(talk, "b")
    play.back_a_question(talk)
    play.trace_route(case.museum, "Dining Room", "East Gallery")
    play.postpone_lead()
    play.ask_for_hint()
    accuse(play, "S3", "E1", "E4", "E2")
    cases.mark_solved("encore")
    save_game(path, cases, play, False)
    fresh = CaseManager(CASES_FOLDER)
    saved = load_game(path, fresh)
    again = rebuild_investigation(fresh.find(saved.open_case_id).case, saved.journal)
    report.check("progress comes back: sound off, case 2 solved, case 3 unlocked",
                 saved.sound_on is False and fresh.find("encore").solved and fresh.find("emerald").unlocked)
    report.check("replaying the journal rebuilds the same investigation",
                 snapshot(again) == snapshot(play) and again.journal.size == play.journal.size)
    play.search_records("Haldane & Rook", True)
    play.ask_question(play.talk_to("W1"), "a")
    accuse(play, "S1", "E5", "E4", "E12")
    save_game(path, cases, play, True)
    report.check("a finished case is not saved as open", load_game(path, CaseManager(CASES_FOLDER)).open_case_id == "")
    with open(path, "w") as file:
        file.write("{ this is not json")
    report.check("a damaged save file gives a clear SaveError", raises_save_error(path))
    report.check("an unknown saved action gives a SaveError", unknown_action_fails(case))


def snapshot(play):
    """Everything a player can see, as one string, to compare two games."""
    text = ""
    for evidence in play.inventory:
        text += evidence.evidence_id + ","
    for note in play.notebook:
        text += note + "|"
    for event in play.timeline.cards:
        text += event.event_id + ","
    text += str(play.leads.desk) + str(play.trail.size) + str(play.tries_left()) + str(play.actions)
    text += str(play.hints_used) + str(len(play.torn_notes))
    for witness in play.case.witnesses:
        talk = play.conversations.get(witness.witness_id)
        if talk is not None:
            text += talk.current.value.code + str(talk.heard_count())
    return text


def raises_save_error(path):
    try:
        load_game(path, CaseManager(CASES_FOLDER))
    except SaveError:
        return True
    return False


def unknown_action_fails(case):
    play = Investigation(case)
    try:
        replay(play, JournalEntry("dance"))
    except SaveError:
        return True
    return False

