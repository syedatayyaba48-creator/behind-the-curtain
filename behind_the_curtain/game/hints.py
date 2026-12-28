"""
hints.py - When you are stuck, ask for a hint (each one costs points).

How a hint is chosen:
  1. Take the first slot of the accusation (motive, means, opportunity)
     that none of your clues can fill yet.
  2. For each clue that slot accepts, work out where it can be found: a
     record, a lead, a witness's answer, a timeline contradiction or a key
     connection on the evidence board.
  3. If that place is still locked behind another clue (a lead unlocked by
     a clue you do not have, a timeline event that appears later), follow
     the chain backwards with RECURSION until we reach something you can do
     right now. The shortest chain wins.
  4. When every slot can be filled, the hint is about the accusation itself.

Every hint has two levels: `short` names the tool to use, `full` says
exactly what to do. Investigation.ask_for_hint() picks the level.
"""

from dsa.array import Array
from game.accusation import slot_names

MAX_DEPTH = 12          # a chain of locked clues longer than this is not followed


class Hint:
    """A hint about one clue (or about accusing), plus the action it means,
    so the self-checks can follow hints like a player would."""

    def __init__(self, target, short, full):
        self.target = target        # the clue ID this leads to ("accuse" at the end)
        self.short = short          # level 1: which tool helps
        self.full = full            # level 2: exactly what to do
        self.depth = 0              # how many locked clues lie before the target
        self.action = ""            # "search", "follow", "ask", "expose", "route", "accuse"
        self.first = ""             # the action's details
        self.second = ""
        self.third = ""
        self.fourth = ""


def next_hint(investigation):
    """The most useful Hint right now."""
    for slot in slot_names():
        if has_clue_for(investigation, slot):
            continue
        best = None
        for evidence_id in investigation.case.solution.accepted_for(slot):
            hint = hint_for_clue(investigation, evidence_id, slot, 0)
            if hint is not None and (best is None or hint.depth < best.depth):
                best = hint
        if best is not None:
            return best
    return accuse_hint(investigation)


def has_clue_for(investigation, slot):
    """True if a clue you have fits this slot."""
    for evidence_id in investigation.case.solution.accepted_for(slot):
        if investigation.inventory.has(evidence_id):
            return True
    return False


def hint_for_clue(investigation, evidence_id, slot, depth):
    """A Hint that gets you closer to one clue, or None if nothing does.
    Recursion: when the way to the clue is locked by another clue, this
    calls itself for that other clue, one step deeper."""
    if depth > MAX_DEPTH:
        return None
    case = investigation.case
    for record in case.records.in_order:
        if record.reveals == evidence_id:
            hint = make_hint(evidence_id, slot, depth, "Search Lab",
                             f"In the Search Lab, search the records for '{record.subject}'.")
            hint.action = "search"
            hint.first = record.subject
            return hint
    for lead in case.leads:
        if lead.reveals.contains(evidence_id):
            status = investigation.leads.status.get(lead.lead_id)
            if status is None:                      # still locked behind a clue
                return hint_for_clue(investigation, lead.unlocked_by, slot, depth + 1)
            if status != "done":
                hint = make_hint(evidence_id, slot, depth, "Lead Desk",
                                 f"At the Lead Desk, follow the lead '{lead.title}'. "
                                 f"Follow or postpone the folders in front of it first.")
                hint.action = "follow"
                hint.first = lead.lead_id
                return hint
    for witness in case.witnesses:
        for line in witness.tree.preorder():
            if line.reveals == evidence_id:
                return question_hint(witness, line, evidence_id, slot, depth)
    for contradiction in case.contradictions:
        if contradiction.reveals == evidence_id:
            hint = contradiction_hint(investigation, contradiction, evidence_id, slot, depth)
            if hint is not None:
                return hint
    for connection in case.key_connections:
        if connection.reveals == evidence_id:
            board = "people board"
            if connection.board_kind == "map":
                board = "museum map"
            hint = make_hint(evidence_id, slot, depth, "Evidence Board",
                             f"On the Evidence Board ({board}), find a route from "
                             f"{connection.first} to {connection.second}.")
            hint.action = "route"
            hint.first = connection.board_kind
            hint.second = connection.first
            hint.third = connection.second
            return hint
    return None


def make_hint(evidence_id, slot, depth, tool, full):
    short = f"For the {slot}, try the {tool}."
    if depth > 0:
        short = f"For the {slot}, you first need another clue. Try the {tool}."
    hint = Hint(evidence_id, short, full)
    hint.depth = depth
    return hint


def question_hint(witness, line, evidence_id, slot, depth):
    """The questions to ask, in order, to reach one answer. A line's code
    is its path: "W2ab" means question A, then question B."""
    sides = line.code[len(witness.witness_id):]
    questions = ""
    node = witness.tree.root
    for side in sides:
        if side == "a":
            node = node.left
        else:
            node = node.right
        if questions != "":
            questions += ", then "
        questions += "'" + node.value.ask + "'"
    hint = make_hint(evidence_id, slot, depth, "Interrogation room",
                     f"In the Interrogation room, question {witness.name}. Ask {questions}.")
    hint.action = "ask"
    hint.first = witness.witness_id
    hint.second = sides
    return hint


def contradiction_hint(investigation, contradiction, evidence_id, slot, depth):
    case = investigation.case
    first = case.timeline_by_id.get(contradiction.first_id)
    second = case.timeline_by_id.get(contradiction.second_id)
    for event in (first, second):
        if event.unlocked_by is not None and not investigation.inventory.has(event.unlocked_by):
            return hint_for_clue(investigation, event.unlocked_by, slot, depth + 1)
    hint = make_hint(evidence_id, slot, depth, "Timeline Wall",
                     f"On the Timeline Wall, sort the cards by time, then compare "
                     f"'{first.text}' ({first.time_text}) with '{second.text}' ({second.time_text}).")
    hint.action = "expose"
    hint.first = first.event_id
    hint.second = second.event_id
    return hint


def accuse_hint(investigation):
    """Every slot can be filled: the last hint is about the accusation."""
    case = investigation.case
    culprit = case.suspects.get(case.solution.culprit)
    picked = Array()                # one clue ID per slot
    names = ""
    for slot in slot_names():
        for evidence_id in case.solution.accepted_for(slot):
            if investigation.inventory.has(evidence_id):
                picked.append(evidence_id)
                if names != "":
                    names += ", "
                names += f"{case.evidence.get(evidence_id).name} ({slot})"
                break
    hint = Hint("accuse",
                "You have a clue for the motive, the means and the opportunity. "
                "Who do all three point to? Accuse them.",
                f"The evidence points to {culprit.name}. Accuse them with {names}.")
    hint.action = "accuse"
    hint.first = culprit.suspect_id
    hint.second = picked.get(0)
    hint.third = picked.get(1)
    hint.fourth = picked.get(2)
    return hint
