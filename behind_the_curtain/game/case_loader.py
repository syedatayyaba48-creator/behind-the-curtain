"""
case_loader.py - Reads one case file (JSON) and turns it into a Case built
from our own data structures.

The json module gives back Python dicts and lists. We read them ONCE, copy
everything into our own classes (Array, HashTable, trees ...) and then let
the dicts go. The rest of the game never sees them.

A mistake in a case file raises CaseFileError with a clear message, e.g.
    case_01.json, lead 5: 'unlocked_by' names E99, but there is no evidence E99
The loader also checks the case can actually be solved with the tools the
game has (see findable_evidence).
"""

import json
import os

from dsa.array import Array
from dsa.hash_table import HashTable
from dsa.trees import BinaryTree, TreeNode
from game.accusation import Solution, slot_names
from game.board import Board, Spot, Link, KeyConnection
from game.evidence import Evidence, EvidenceCatalog
from game.interrogation import DialogueLine, Witness
from game.investigation import Record, Lead, RecordsComputer
from game.suspects import Suspect, SuspectList
from game.timeline import TimelineEvent, Contradiction, minutes_from


DEFAULT_PAR = 25        # used when a case file has no "par_actions"


class CaseFileError(Exception):
    """A case file is missing something, or points at something that does not exist."""


class Case:
    """Everything about one case. Built once; a play-through never changes it."""

    def __init__(self, source):
        self.source = source            # the file name, for error messages
        self.case_id = ""
        self.number = 0                 # order in the case select screen
        self.title = ""
        self.tagline = ""               # one-line summary for the case folder
        self.location = ""
        self.date = ""
        self.briefing = Array()         # paragraphs of the story
        self.objective = ""
        self.par_actions = DEFAULT_PAR       # actions a careful detective needs (scoring)
        self.suspects = SuspectList()
        self.evidence = EvidenceCatalog()
        self.records = None             # a RecordsComputer
        self.leads = Array()
        self.leads_unlocked_by = HashTable()   # evidence ID -> Array of Leads it unlocks
        self.solution = None
        # Phase 5 tools (each section is optional in a case file)
        self.timeline = Array()                 # TimelineEvents, in the wall's starting order
        self.timeline_by_id = HashTable()
        self.contradictions = Array()
        self.witnesses = Array()
        self.witness_by_id = HashTable()
        self.people = None                      # Board: the relationship network
        self.museum = None                      # Board: the map, minutes on foot
        self.key_connections = Array()

    def tries_allowed(self):
        return self.suspects.count() - 2


# ======================================================================
#  Loading
# ======================================================================

def load_case(path):
    """Read one case file and return a Case. Raises CaseFileError."""
    name = os.path.basename(path)
    try:
        with open(path, encoding="utf-8") as file:
            raw = json.load(file)
    except OSError as error:
        raise CaseFileError(f"{name}: cannot open the file ({error})")
    except json.JSONDecodeError as error:
        raise CaseFileError(f"{name}: not valid JSON (line {error.lineno}: {error.msg})")
    return build_case(raw, name)


def build_case(raw, source):
    """Turn already-parsed JSON (dicts and lists) into a Case."""
    if not isinstance(raw, dict):
        raise CaseFileError(source + ": the file must hold one { ... } object")
    case = Case(source)
    case.case_id = need_text(raw, "id", source)
    case.number = need_number(raw, "number", source)
    case.title = need_text(raw, "title", source)
    case.tagline = need_text(raw, "tagline", source)
    case.objective = need_text(raw, "objective", source)
    case.location = optional_text(raw, "location")
    case.date = optional_text(raw, "date")
    if raw.get("par_actions") is not None:
        case.par_actions = need_number(raw, "par_actions", source)
        if case.par_actions < 1:
            raise CaseFileError(source + ": 'par_actions' must be at least 1")
    for paragraph in need_list(raw, "briefing", source):
        case.briefing.append(str(paragraph))

    position = 0
    for item in need_list(raw, "suspects", source):
        position += 1
        suspect = read_suspect(item, f"{source}, suspect {position}")
        if not case.suspects.add(suspect):
            raise CaseFileError(f"{source}: two suspects share the ID {suspect.suspect_id}")

    position = 0
    for item in need_list(raw, "evidence", source):
        position += 1
        evidence = read_evidence(item, f"{source}, evidence {position}")
        if not case.evidence.add(evidence):
            raise CaseFileError(f"{source}: two clues share the ID {evidence.evidence_id}")

    records = Array()
    numbers_used = HashTable()
    position = 0
    for item in need_list(raw, "records", source):
        position += 1
        record = read_record(item, f"{source}, record {position}")
        if numbers_used.contains(record.number):
            raise CaseFileError(f"{source}: two records share the number {record.number}")
        numbers_used.put(record.number, True)
        records.append(record)
    case.records = RecordsComputer(records)

    lead_ids = HashTable()
    position = 0
    for item in need_list(raw, "leads", source):
        position += 1
        lead = read_lead(item, f"{source}, lead {position}")
        if lead_ids.contains(lead.lead_id):
            raise CaseFileError(f"{source}: two leads share the ID {lead.lead_id}")
        lead_ids.put(lead.lead_id, True)
        case.leads.append(lead)

    case.solution = read_solution(need(raw, "solution", source), source + ", solution")
    read_phase_5_sections(raw, case, source)
    check_links(case)
    index_leads(case)
    check_solvable(case)
    return case


# ======================================================================
#  Reading each part
# ======================================================================

def read_suspect(item, where):
    suspect = Suspect(need_text(item, "id", where), need_text(item, "name", where))
    suspect.role = need_text(item, "role", where)
    suspect.statement = need_text(item, "statement", where)
    suspect.why_suspected = need_text(item, "why_suspected", where)
    suspect.age = optional_number(item, "age", where)
    suspect.photo = optional_text(item, "photo")
    suspect.profile = optional_text(item, "profile")
    suspect.background = optional_text(item, "background")
    suspect.cleared_reason = optional_text(item, "cleared_reason")
    return suspect


def read_evidence(item, where):
    evidence = Evidence(need_text(item, "id", where), need_text(item, "name", where))
    evidence.kind = need_text(item, "kind", where)
    evidence.description = need_text(item, "description", where)
    evidence.photo = optional_text(item, "photo")
    evidence.starts_found = item.get("start", False) is True
    return evidence


def read_record(item, where):
    record = Record(need_number(item, "number", where), need_text(item, "subject", where),
                    need_text(item, "kind", where), need_text(item, "text", where))
    reveals = optional_text(item, "reveals")
    if reveals != "":
        record.reveals = reveals
    return record


def read_lead(item, where):
    lead = Lead(need_text(item, "id", where), need_text(item, "title", where))
    lead.text = need_text(item, "text", where)
    lead.urgency = optional_number(item, "urgency", where)
    if lead.urgency < 0 or lead.urgency > 5:
        raise CaseFileError(where + ": 'urgency' must be from 0 to 5")
    unlocked_by = optional_text(item, "unlocked_by")
    if unlocked_by != "":
        lead.unlocked_by = unlocked_by
    for evidence_id in optional_list(item, "reveals", where):
        lead.reveals.append(str(evidence_id))
    lead.note = optional_text(item, "note")
    return lead


def read_solution(item, where):
    solution = Solution(need_text(item, "culprit", where))
    for slot in slot_names():
        accepted = solution.accepted_for(slot)
        for evidence_id in need_list(item, slot, where):
            accepted.append(str(evidence_id))
        if accepted.size == 0:
            raise CaseFileError(f"{where}: '{slot}' needs at least one evidence ID")
    solution.summary = optional_text(item, "summary")
    for step in optional_list(item, "steps", where):
        solution.steps.append(str(step))
    return solution


# ======================================================================
#  Reading the Phase 5 sections: timeline, witnesses, evidence board
# ======================================================================

def read_phase_5_sections(raw, case, source):
    day_start = 0               # stories past midnight: earlier times count as the next day
    if raw.get("day_starts_at") is not None:
        try:
            day_start = minutes_from(need_text(raw, "day_starts_at", source))
        except ValueError:
            raise CaseFileError(source + ": 'day_starts_at' must look like 18:00")
    position = 0
    for item in optional_list(raw, "timeline", source):
        position += 1
        event = read_event(item, f"{source}, timeline event {position}")
        if event.minutes < day_start:
            event.minutes += 24 * 60    # e.g. 00:10 comes after 23:58
        if case.timeline_by_id.contains(event.event_id):
            raise CaseFileError(f"{source}: two timeline events share the ID {event.event_id}")
        case.timeline.append(event)
        case.timeline_by_id.put(event.event_id, event)
    for item in optional_list(raw, "contradictions", source):
        where = source + ", contradiction"
        events = need_list(item, "events", where)
        if len(events) != 2:
            raise CaseFileError(where + ": 'events' needs exactly two event IDs")
        contradiction = Contradiction(str(events[0]), str(events[1]))
        reveals = optional_text(item, "reveals")
        if reveals != "":
            contradiction.reveals = reveals
        contradiction.note = optional_text(item, "note")
        case.contradictions.append(contradiction)
    position = 0
    for item in optional_list(raw, "witnesses", source):
        position += 1
        witness = read_witness(item, f"{source}, witness {position}")
        if case.witness_by_id.contains(witness.witness_id):
            raise CaseFileError(f"{source}: two witnesses share the ID {witness.witness_id}")
        case.witnesses.append(witness)
        case.witness_by_id.put(witness.witness_id, witness)
    case.people = read_board(raw, "people", "people", "relationships", source)
    case.museum = read_board(raw, "map", "rooms", "corridors", source)
    for item in optional_list(raw, "key_connections", source):
        where = source + ", key connection"
        connection = KeyConnection(need_text(item, "board", where), need_text(item, "from", where),
                                   need_text(item, "to", where))
        reveals = optional_text(item, "reveals")
        if reveals != "":
            connection.reveals = reveals
        connection.note = optional_text(item, "note")
        case.key_connections.append(connection)


def read_event(item, where):
    event_id = need_text(item, "id", where)
    try:
        event = TimelineEvent(event_id, need_text(item, "time", where), need_text(item, "text", where))
    except ValueError:
        raise CaseFileError(where + ": 'time' must look like 21:45")
    event.source = optional_text(item, "source")
    unlocked_by = optional_text(item, "unlocked_by")
    if unlocked_by != "":
        event.unlocked_by = unlocked_by
    return event


def read_witness(item, where):
    witness = Witness(need_text(item, "id", where), need_text(item, "name", where))
    witness.role = optional_text(item, "role")
    witness.photo = optional_text(item, "photo")
    witness.tree = BinaryTree()
    witness.tree.root = read_dialogue(need(item, "dialogue", where), where + ", dialogue",
                                      witness.witness_id, True)
    return witness


def read_dialogue(item, where, code, opening):
    """Build the dialogue tree below one JSON node, using recursion: read
    this node, then call read_dialogue again for its "a" and "b" children.
    `code` records the path, e.g. "W1ab", so every line has a unique name."""
    ask = ""
    if not opening:
        ask = need_text(item, "ask", where)
    line = DialogueLine(code, ask, need_text(item, "line", where))
    reveals = optional_text(item, "reveals")
    if reveals != "":
        line.reveals = reveals
    line.note = optional_text(item, "note")
    node = TreeNode(line)
    if item.get("a") is not None:
        node.left = read_dialogue(item["a"], where + " > a", code + "a", False)
    if item.get("b") is not None:
        node.right = read_dialogue(item["b"], where + " > b", code + "b", False)
    return node


def read_board(raw, kind, spots_field, links_field, source):
    """One evidence-board graph, or None if the case file does not have it."""
    if raw.get(spots_field) is None:
        return None
    board = Board(kind)
    position = 0
    for item in need_list(raw, spots_field, source):
        position += 1
        where = f"{source}, {spots_field} {position}"
        spot = Spot(need_text(item, "name", where), need_number(item, "x", where),
                    need_number(item, "y", where))
        if board.has(spot.name):
            raise CaseFileError(f"{source}: '{spot.name}' appears twice in '{spots_field}'")
        suspect_id = optional_text(item, "suspect")
        if suspect_id != "":
            spot.suspect_id = suspect_id
        board.add_spot(spot)
    position = 0
    for item in optional_list(raw, links_field, source):
        position += 1
        where = f"{source}, {links_field} {position}"
        first = need_text(item, "from", where)
        second = need_text(item, "to", where)
        for name in (first, second):
            if not board.has(name):
                raise CaseFileError(f"{where}: there is no '{name}' in '{spots_field}'")
        if kind == "map":
            weight = need_number(item, "minutes", where)
            if weight < 0:
                raise CaseFileError(where + ": 'minutes' cannot be negative")
            label = f"{weight} min"
        else:
            weight = 1
            label = optional_text(item, "label")
        board.add_link(Link(first, second, label, weight))
    return board


# ======================================================================
#  Checking the case makes sense
# ======================================================================

def check_links(case):
    """Every ID a case file mentions must exist."""
    source = case.source
    if case.suspects.count() < 3:
        raise CaseFileError(source + ": a case needs at least 3 suspects (tries = suspects - 2)")
    for record in case.records.in_order:
        must_be_evidence(case, record.reveals, f"{source}, record {record.number}: 'reveals'")
    for lead in case.leads:
        where = f"{source}, lead {lead.lead_id}"
        must_be_evidence(case, lead.unlocked_by, where + ": 'unlocked_by'")
        for evidence_id in lead.reveals:
            must_be_evidence(case, evidence_id, where + ": 'reveals'")
    solution = case.solution
    if case.suspects.get(solution.culprit) is None:
        raise CaseFileError(f"{source}, solution: there is no suspect {solution.culprit}")
    for slot in slot_names():
        for evidence_id in solution.accepted_for(slot):
            must_be_evidence(case, evidence_id, f"{source}, solution '{slot}'")
    for suspect in case.suspects:
        if suspect.suspect_id != solution.culprit and suspect.cleared_reason == "":
            raise CaseFileError(f"{source}, suspect {suspect.suspect_id}: an innocent "
                                f"suspect needs a 'cleared_reason'")
    check_phase_5_links(case)


def check_phase_5_links(case):
    source = case.source
    for event in case.timeline:
        must_be_evidence(case, event.unlocked_by, f"{source}, event {event.event_id}: 'unlocked_by'")
    for contradiction in case.contradictions:
        for event_id in (contradiction.first_id, contradiction.second_id):
            if not case.timeline_by_id.contains(event_id):
                raise CaseFileError(f"{source}, contradiction: there is no timeline event {event_id}")
        must_be_evidence(case, contradiction.reveals, f"{source}, contradiction: 'reveals'")
    for witness in case.witnesses:
        for line in witness.tree.preorder():
            must_be_evidence(case, line.reveals, f"{source}, witness {witness.witness_id}: 'reveals'")
    if case.people is not None:
        for spot in case.people.spots:
            if spot.suspect_id is not None and case.suspects.get(spot.suspect_id) is None:
                raise CaseFileError(f"{source}, people: there is no suspect {spot.suspect_id}")
    for connection in case.key_connections:
        where = f"{source}, key connection {connection.first} - {connection.second}"
        board = board_for(case, connection.board_kind)
        if board is None:
            raise CaseFileError(where + ": 'board' must be \"people\" or \"map\" (and that section must exist)")
        for name in (connection.first, connection.second):
            if not board.has(name):
                raise CaseFileError(f"{where}: there is no '{name}' on the {connection.board_kind} board")
        must_be_evidence(case, connection.reveals, where + ": 'reveals'")


def board_for(case, kind):
    """The people board or the map board, by name (None if missing)."""
    if kind == "people":
        return case.people
    if kind == "map":
        return case.museum
    return None


def must_be_evidence(case, evidence_id, where):
    if evidence_id is not None and not case.evidence.contains(evidence_id):
        raise CaseFileError(f"{where} names {evidence_id}, but there is no evidence {evidence_id}")


def index_leads(case):
    """Build the HashTable: evidence ID -> Array of the leads it unlocks."""
    for lead in case.leads:
        if lead.unlocked_by is not None:
            waiting = case.leads_unlocked_by.get(lead.unlocked_by)
            if waiting is None:
                waiting = Array()
                case.leads_unlocked_by.put(lead.unlocked_by, waiting)
            waiting.append(lead)


def findable_evidence(case):
    """Every evidence ID a player can reach with the game's tools, as a
    HashTable (ID -> True). Crime-scene clues, records, witness answers and
    key connections can always be reached. Then we keep following the leads
    and contradictions those unlock until nothing new turns up."""
    found = HashTable()
    for evidence in case.evidence:
        if evidence.starts_found:
            found.put(evidence.evidence_id, True)
    for record in case.records.in_order:
        if record.reveals is not None:
            found.put(record.reveals, True)
    for witness in case.witnesses:
        for line in witness.tree.preorder():        # every answer can be heard
            if line.reveals is not None:
                found.put(line.reveals, True)
    for connection in case.key_connections:
        board = board_for(case, connection.board_kind)
        if connection.reveals is not None and board.route(connection.first, connection.second).found():
            found.put(connection.reveals, True)
    used = HashTable()
    changed = True
    while changed:
        changed = False
        for lead in case.leads:
            if not used.contains(lead.lead_id) and is_open(lead.unlocked_by, found):
                used.put(lead.lead_id, True)
                changed = True
                for evidence_id in lead.reveals:
                    found.put(evidence_id, True)
        for contradiction in case.contradictions:
            if used.contains(contradiction.key()):
                continue
            first = case.timeline_by_id.get(contradiction.first_id)
            second = case.timeline_by_id.get(contradiction.second_id)
            if is_open(first.unlocked_by, found) and is_open(second.unlocked_by, found):
                used.put(contradiction.key(), True)
                changed = True
                if contradiction.reveals is not None:
                    found.put(contradiction.reveals, True)
    return found


def is_open(unlocked_by, found):
    """Is something with this unlocked_by available, given the clues found?"""
    return unlocked_by is None or found.contains(unlocked_by)


def check_solvable(case):
    """Each slot of the solution needs at least one clue a player can find."""
    found = findable_evidence(case)
    for slot in slot_names():
        reachable = False
        for evidence_id in case.solution.accepted_for(slot):
            if found.contains(evidence_id):
                reachable = True
        if not reachable:
            raise CaseFileError(f"{case.source}: this case cannot be solved - no clue for "
                                f"the {slot} can ever be found")


# ======================================================================
#  Field helpers: read a value or explain exactly what is wrong
# ======================================================================

def need(data, field, where):
    if not isinstance(data, dict):
        raise CaseFileError(where + ": expected a { ... } section")
    if field not in data:
        raise CaseFileError(where + ": missing '" + field + "'")
    return data[field]


def need_text(data, field, where):
    value = need(data, field, where)
    if not isinstance(value, str) or value.strip() == "":
        raise CaseFileError(where + ": '" + field + "' must be some text")
    return value.strip()


def need_number(data, field, where):
    value = need(data, field, where)
    if not isinstance(value, int) or isinstance(value, bool):
        raise CaseFileError(where + ": '" + field + "' must be a whole number")
    return value


def need_list(data, field, where):
    value = need(data, field, where)
    if not isinstance(value, list):
        raise CaseFileError(where + ": '" + field + "' must be a list [ ... ]")
    return value


def optional_text(data, field):
    value = data.get(field)
    if value is None:
        return ""
    return str(value).strip()


def optional_number(data, field, where):
    if data.get(field) is None:
        return 0
    return need_number(data, field, where)


def optional_list(data, field, where):
    if data.get(field) is None:
        return []
    return need_list(data, field, where)
