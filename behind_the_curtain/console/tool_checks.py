"""
tool_checks.py - Self-checks for the Phase 5 investigation tools: the
timeline wall, interrogation, evidence board, notebook and lead desk.
They run as part of:  python text_console.py check
"""

from dsa.sorting import sort_names
from dsa.stack_queue import Queue
from game.case_loader import load_case, findable_evidence
from game.investigation import Investigation, NOTEBOOK_SIZE
from console.game_checks import FIRST_CASE, tiny_case, error_from, accuse


def run_checks(report):
    check_new_sections(report)
    check_new_mistakes(report)
    check_timeline(report)
    check_interrogation(report)
    check_board(report)
    check_notebook_and_desk(report)
    check_solve_with_tools(report)


def new_play():
    return Investigation(load_case(FIRST_CASE))


def ids_on_wall(play):
    """The event IDs on the timeline wall, in wall order, as one string."""
    text = ""
    for event in play.timeline.cards:
        text += event.event_id + " "
    return text.strip()


def ids_on_desk(play):
    """The lead IDs on the desk from FRONT to REAR, as one string."""
    text = ""
    for lead in play.leads.desk:
        text += lead.lead_id + " "
    return text.strip()


# ======================================================================

def check_new_sections(report):
    report.section("Tools: case 1's timeline, witnesses and board")
    case = load_case(FIRST_CASE)
    report.check("13 timeline events and 2 contradictions are loaded",
                 case.timeline.size == 13 and case.contradictions.size == 2)
    sizes_ok = True
    for witness in case.witnesses:
        if witness.tree.size() != 7 or witness.tree.height() != 3:
            sizes_ok = False
    report.check("3 witnesses, each a full dialogue tree of 7 answers, 3 levels deep",
                 case.witnesses.size == 3 and sizes_ok)
    root = case.witness_by_id.get("W1").tree.root
    report.check("dialogue codes follow the path: W1 -> W1a (question A) -> W1ba",
                 root.value.code == "W1" and root.left.value.code == "W1a"
                 and root.right.left.value.code == "W1ba")
    report.check("the people board has 11 people and 13 links",
                 case.people.spots.size == 11 and case.people.links.size == 13)
    report.check("the museum map has 10 rooms and 10 corridors timed in minutes",
                 case.museum.spots.size == 10 and case.museum.links.size == 10
                 and case.museum.links.get(0).label == "2 min")
    report.check("3 key connections are loaded", case.key_connections.size == 3)
    report.check("all 15 clues can be found, the 4 new ones included",
                 findable_evidence(case).size == 15)


def check_new_mistakes(report):
    report.section("Tools: mistakes in the new case sections are explained")
    raw = tiny_case()
    raw["timeline"] = [{"id": "T1", "time": "9pm", "text": "x"}]
    report.check("a badly written time is caught", "must look like 21:45" in error_from(raw))

    raw = tiny_case()
    raw["timeline"] = [{"id": "T1", "time": "21:00", "text": "x"},
                       {"id": "T1", "time": "21:05", "text": "y"}]
    report.check("two events with one ID are caught", "share the ID T1" in error_from(raw))

    raw = tiny_case()
    raw["timeline"] = [{"id": "T1", "time": "21:00", "text": "x"}]
    raw["contradictions"] = [{"events": ["T1", "T9"]}]
    report.check("a contradiction naming a missing event is caught",
                 "no timeline event T9" in error_from(raw))

    raw = tiny_case()
    raw["witnesses"] = [{"id": "W1", "name": "Wes", "dialogue": {
        "line": "Hello.", "a": {"ask": "Why?", "line": "Because.", "reveals": "E99"}}}]
    report.check("a witness answer that proves a missing clue is caught", "E99" in error_from(raw))

    raw = tiny_case()
    raw["witnesses"] = [{"id": "W1", "name": "Wes", "dialogue": {
        "line": "Hello.", "a": {"line": "No question leads here."}}}]
    report.check("an answer with no question ('ask') is caught", "missing 'ask'" in error_from(raw))

    raw = tiny_case()
    raw["rooms"] = [{"name": "Hall", "x": 100, "y": 100}]
    raw["corridors"] = [{"from": "Hall", "to": "Attic", "minutes": 2}]
    report.check("a corridor to a room that does not exist is caught",
                 "no 'Attic'" in error_from(raw))

    raw = tiny_case()
    raw["rooms"] = [{"name": "Hall", "x": 100, "y": 100}]
    raw["key_connections"] = [{"board": "garden", "from": "Hall", "to": "Hall"}]
    report.check("a key connection on an unknown board is caught", "'board' must be" in error_from(raw))

    # the receipt (E2) is the motive. Take it out of the records...
    raw = tiny_case()
    del raw["records"][0]["reveals"]
    raw["witnesses"] = [{"id": "W1", "name": "Wes", "dialogue": {
        "line": "Hello.", "a": {"ask": "Seen a receipt?", "line": "Cal had one.", "reveals": "E2"}}}]
    report.check("a clue proved only by a witness still counts as findable", error_from(raw) == "")

    raw = tiny_case()
    del raw["records"][0]["reveals"]
    raw["timeline"] = [{"id": "T1", "time": "21:00", "text": "x"},
                       {"id": "T2", "time": "21:05", "text": "y", "unlocked_by": "E2"}]
    raw["contradictions"] = [{"events": ["T1", "T2"], "reveals": "E2"}]
    report.check("a contradiction that needs its own clue to appear is unsolvable",
                 "cannot be solved" in error_from(raw))
    raw["timeline"][1]["unlocked_by"] = "E1"
    report.check("...but works once its events can be seen", error_from(raw) == "")


def check_timeline(report):
    report.section("Tools: timeline wall")
    play = new_play()
    report.check("the wall starts with the 6 open events, jumbled",
                 play.timeline.cards.size == 6 and not play.timeline.is_sorted())
    message = play.expose_contradiction("T7", "T11")
    report.check("exposing before sorting is refused",
                 message.startswith("Sort") and not play.inventory.has("E12"))

    all_ok = True
    for name in sort_names():
        play = new_play()
        start = play.timeline.cards.copy()
        moves = Queue()
        play.sort_timeline(name, moves)
        replay_ok = replay(start, moves) == ids_on_wall(play)
        if not play.timeline.is_sorted() or not replay_ok:
            all_ok = False
    report.check("each of the six sorts puts the wall in time order, and replaying its "
                 "recorded moves gives the same order (the animation)", all_ok)

    play = new_play()
    play.sort_timeline("merge")
    counter = play.sort_timeline("insertion")
    report.check("insertion sort on a sorted wall: 5 comparisons, 0 swaps (best case)",
                 counter.comparisons == 5 and counter.swaps == 0)
    report.check("two events that agree are not a contradiction",
                 "No contradiction" in play.expose_contradiction("T2", "T3"))
    play.expose_contradiction("T11", "T7")
    report.check("the speech times clash, either way round, and prove the steward's account",
                 play.inventory.has("E12") and play.timeline.count_exposed() == 1)
    report.check("the same contradiction cannot be exposed twice",
                 "already" in play.expose_contradiction("T7", "T11"))
    play.discover("E6", "test")
    report.check("a new clue pins its event at the end, so the wall needs sorting again",
                 play.timeline.cards.size == 7 and play.timeline.cards.get(6).event_id == "T8"
                 and not play.timeline.is_sorted())


def replay(start, moves):
    """Apply the recorded sorting moves to a copy, like the screen's animation."""
    cards = start.copy()
    while not moves.is_empty():
        move = moves.dequeue()
        if move.kind == "swap":
            cards.swap(move.first, move.second)
        elif move.kind == "write":
            cards.set(move.first, move.value)
    text = ""
    for event in cards:
        text += event.event_id + " "
    return text.strip()


def check_interrogation(report):
    report.section("Tools: interrogation (binary tree + stack)")
    play = new_play()
    talk = play.talk_to("W2")
    report.check("a conversation is kept, so you carry on where you stopped",
                 play.talk_to("W2") is talk and talk.heard_count() == 1)
    line = play.ask_question(talk, "a")
    report.check("question A moves to the left child and proves the clock clue",
                 line.code == "W2a" and play.inventory.has("E15"))
    talk.go_back()
    report.check("going back pops the stack", talk.current.value.code == "W2")
    report.check("going back at the start is refused", talk.go_back() is False)
    play.ask_question(talk, "a")
    report.check("hearing an answer again proves nothing new", play.just_found.size == 0)
    play.ask_question(talk, "a")
    path = talk.path()
    report.check("a leaf ends that line of questioning, and the path is W2 > W2a > W2aa",
                 talk.is_finished() and talk.question("a") == ""
                 and path.size == 3 and path.get(2).code == "W2aa")
    talk.restart()
    report.check("starting over goes back to the root and empties the stack",
                 talk.current.value.code == "W2" and talk.earlier.is_empty() and talk.heard_count() == 3)


def check_board(report):
    report.section("Tools: evidence board (graphs)")
    play = new_play()
    case = play.case
    route = play.trace_route(case.people, "Clara Voss", "Haldane & Rook")
    report.check("BFS finds Clara -> Rose Voss -> Haldane & Rook (2 links) and proves E13",
                 route.distance == 2 and route.path.get(1) == "Rose Voss" and play.inventory.has("E13"))
    route = play.trace_route(case.museum, "Dining Room", "East Gallery")
    report.check("Dijkstra: dining room to East Gallery is 2 minutes through the study (E14)",
                 route.distance == 2 and route.path.get(1) == "Study" and play.inventory.has("E14"))
    notes_before = len(play.notebook)
    route = play.trace_route(case.museum, "Wine Cellar", "East Gallery")
    report.check("the wine cellar is 4 minutes away: a note, but no clue",
                 route.distance == 4 and len(play.notebook) == notes_before + 1
                 and play.just_found.size == 0)
    play.trace_route(case.people, "Haldane & Rook", "Clara Voss")
    report.check("a key connection counts once, whichever way you trace it",
                 play.just_found.size == 0 and play.connections_found.size == 3)
    order = case.people.graph.bfs("Clara Voss")
    report.check("BFS from Clara visits all 11 people, Clara first",
                 order.size == 11 and order.get(0) == "Clara Voss")
    report.check("DFS from the foyer reaches all 10 rooms", case.museum.graph.dfs("Foyer").size == 10)


def check_notebook_and_desk(report):
    report.section("Tools: notebook (deque + undo stack) and lead desk")
    play = new_play()
    play.notebook.clear()
    play.add_note("old")
    play.add_note("middle")
    play.add_note("new")
    play.tear_out(True)
    play.tear_out(False)
    report.check("tearing out the top and bottom notes leaves the middle one",
                 len(play.notebook) == 1 and play.notebook.peek_front() == "middle")
    play.undo_tear()
    report.check("putting back undoes the latest tear-out first (stack)",
                 play.notebook.peek_back() == "old" and play.notebook.peek_front() == "middle")
    play.undo_tear()
    report.check("...then the one before it", play.notebook.peek_front() == "new")
    report.check("with nothing torn out, there is nothing to put back", play.undo_tear() is False)
    for number in range(NOTEBOOK_SIZE):
        play.add_note("note " + str(number))
    report.check("a full notebook refuses notes at the bottom",
                 play.add_note_at_back("late") is False and len(play.notebook) == NOTEBOOK_SIZE)

    before = ids_on_desk(play)
    play.postpone_lead()
    report.check("postponing moves the front folder to the rear: L2 L1 L4 -> L1 L4 L2",
                 before == "L2 L1 L4" and ids_on_desk(play) == "L1 L4 L2"
                 and play.leads.desk.front == 1 and play.leads.desk.rear_index() == 0)
    while play.follow_next_lead() is not None:
        pass
    report.check("postponing an empty desk does nothing", play.postpone_lead() is None)


def check_solve_with_tools(report):
    report.section("Tools: solving case 1 with the new tools")
    play = new_play()
    play.search_records("Haldane & Rook", True)          # motive: the broker's letter (E5)
    play.follow_next_lead()                              # means: the key cabinet log (E4)
    play.sort_timeline("quick")
    play.expose_contradiction("T7", "T11")               # opportunity: the steward (E12)
    verdict = accuse(play, "S1", "E5", "E4", "E12")
    report.check("records + lead desk + timeline wall solve the case", verdict.outcome == "solved")
    play = new_play()
    talk = play.talk_to("W1")
    play.ask_question(talk, "a")                          # the steward again, by questioning
    report.check("the steward's account can also come from questioning her",
                 play.inventory.has("E12"))
