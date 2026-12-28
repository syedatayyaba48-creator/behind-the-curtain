"""
investigation.py - The investigation tools, and one play-through of a case.

Record           one entry on the records computer
RecordsComputer  the Search Lab's data, built once when the case loads:
                   in_order        Array in filing order   -> linear search
                   by_subject      sorted copy (merge sort) -> binary search
                   plain_index     BinarySearchTree by record number
                   balanced_index  AVLTree by record number (stays short,
                                   so looking up a number is O(log n))
Lead             one thing worth checking
LeadDesk         routine leads wait in a Queue (first come, first served),
                 urgent leads in a PriorityQueue (most urgent first), and
                 the desk itself is a CircularQueue: only 3 folders fit
Investigation    everything that changes while you play one case: clues
                 found, leads, notebook (Deque, with a Stack to undo tearing
                 out notes), trail of actions (SinglyLinkedList), the timeline
                 wall, conversations with witnesses, routes found on the
                 evidence board, hints, and the accusation rules
JournalEntry     one thing the player did. The journal (an Array of them)
                 is what save.py stores: replaying it rebuilds the game.
"""

from dsa.array import Array
from dsa.hash_table import HashTable
from dsa.heap import PriorityQueue
from dsa.linked_lists import SinglyLinkedList
from dsa.searching import linear_search_all, binary_search_all
from dsa.sorting import merge_sort
from dsa.stack_queue import Queue, CircularQueue, Deque, Stack
from dsa.trees import BinarySearchTree, AVLTree
from game.accusation import AccusationRules
from game.evidence import EvidenceInventory
from game.hints import next_hint
from game.interrogation import Conversation
from game.timeline import TimelineWall

DESK_SIZE = 3           # lead folders that fit on the desk
NOTEBOOK_SIZE = 30      # notes kept before the oldest is dropped


# ======================================================================
#  Records computer (Search Lab)
# ======================================================================

class Record:
    def __init__(self, number, subject, kind, text):
        self.number = number        # e.g. 1005
        self.subject = subject      # who or what the record is about
        self.kind = kind            # e.g. "Phone log"
        self.text = text
        self.reveals = None         # evidence ID this record proves, or None

    def __str__(self):
        return f"#{self.number} {self.subject} ({self.kind})"


def subject_key(record):
    """Key function: compare records by subject, ignoring capital letters."""
    return record.subject.lower()


class RecordsComputer:
    def __init__(self, records):
        self.in_order = records
        self.by_subject = records.copy()
        merge_sort(self.by_subject, key=subject_key)
        self.plain_index = BinarySearchTree()
        self.balanced_index = AVLTree()
        for record in records:
            self.plain_index.insert(record.number, record)
            self.balanced_index.insert(record.number, record)

    def count(self):
        return self.in_order.size

    def search_by_name(self, name, use_binary, counter=None):
        """Every record about `name` (capitals ignored), as an Array.
        Linear search checks every record in filing order: O(n).
        Binary search uses the copy sorted by subject: O(log n) to land on
        one match, then it collects the neighbours with the same subject."""
        target = name.strip().lower()
        if use_binary:
            source = self.by_subject
            positions = binary_search_all(source, target, subject_key, counter)
        else:
            source = self.in_order
            positions = linear_search_all(source, target, subject_key, counter)
        found = Array()
        for position in positions:
            found.append(source.get(position))
        return found

    def look_up(self, number, balanced=True):
        """The record with this number, or None. The tree's counter shows the
        work: reset it first, e.g. computer.balanced_index.counter.reset()."""
        if balanced:
            node = self.balanced_index.find(number)
        else:
            node = self.plain_index.find(number)
        if node is None:
            return None
        return node.data


# ======================================================================
#  Leads and the lead desk
# ======================================================================

class Lead:
    def __init__(self, lead_id, title):
        self.lead_id = lead_id
        self.title = title
        self.text = ""
        self.urgency = 0            # 0 = routine, 1 to 5 = urgent (5 = most urgent)
        self.unlocked_by = None     # evidence ID that makes it appear (None = from the start)
        self.reveals = Array()      # evidence IDs found by following it
        self.note = ""              # written in the notebook when followed

    def __str__(self):
        if self.urgency > 0:
            return f"{self.title} (urgency {self.urgency})"
        return self.title


class LeadDesk:
    def __init__(self):
        self.routine = Queue()
        self.urgent = PriorityQueue(highest_first=True)
        self.desk = CircularQueue(DESK_SIZE)
        self.status = HashTable()   # lead ID -> "waiting", "on desk" or "done"

    def add(self, lead):
        """A new lead arrives. Returns False if we already have it."""
        if self.status.contains(lead.lead_id):
            return False
        self.status.put(lead.lead_id, "waiting")
        if lead.urgency > 0:
            self.urgent.push(lead, lead.urgency)
        else:
            self.routine.enqueue(lead)
        return True

    def fill(self):
        """Move waiting leads onto the desk until it is full: urgent ones
        first (most urgent first), then routine ones (oldest first)."""
        while not self.desk.is_full():
            if not self.urgent.is_empty():
                lead = self.urgent.pop()
            elif not self.routine.is_empty():
                lead = self.routine.dequeue()
            else:
                return
            self.desk.enqueue(lead)
            self.status.put(lead.lead_id, "on desk")

    def take_next(self):
        """Take the front folder off the desk, or None if the desk is empty."""
        if self.desk.is_empty():
            return None
        lead = self.desk.dequeue()
        self.status.put(lead.lead_id, "done")
        return lead

    def postpone(self):
        """Move the front folder to the back of the desk. In a circular queue
        that is one dequeue and one enqueue: nothing else moves. Returns it."""
        if self.desk.is_empty():
            return None
        lead = self.desk.dequeue()
        self.desk.enqueue(lead)
        return lead

    def waiting_count(self):
        return len(self.routine) + len(self.urgent)


class JournalEntry:
    """One action the player took, with up to four details (all text).
    For example ("search", "Iris Kane", "binary") or ("ask", "W1", "a")."""

    def __init__(self, kind, first="", second="", third="", fourth=""):
        self.kind = kind
        self.first = first
        self.second = second
        self.third = third
        self.fourth = fourth


class TornNote:
    """A note torn out of the notebook, kept so it can be put back (undo)."""

    def __init__(self, text, from_front):
        self.text = text
        self.from_front = from_front


# ======================================================================
#  One play-through
# ======================================================================

class Investigation:
    def __init__(self, case):
        self.case = case
        self.inventory = EvidenceInventory()
        self.leads = LeadDesk()
        self.notebook = Deque()             # newest note at the front
        self.trail = SinglyLinkedList()     # every action, in order
        self.rules = AccusationRules(case.suspects.count())
        self.actions = 0
        self.just_found = Array()           # clues found by the last action
        self.timeline = TimelineWall(case)
        self.conversations = HashTable()    # witness ID -> Conversation
        self.connections_found = HashTable()
        self.torn_notes = Stack()           # torn-out notes, latest on top (undo)
        self.journal = Array()              # JournalEntry for every player action
        self.hints_used = 0
        self.hint_levels = HashTable()      # clue ID -> hints given about it
        for evidence in case.evidence:
            if evidence.starts_found:
                self.discover(evidence.evidence_id, "at the crime scene")
        self.timeline.add_new_events(self.inventory)
        for lead in case.leads:
            if lead.unlocked_by is None:
                self.leads.add(lead)
        self.leads.fill()
        self.just_found = Array()           # the crime-scene clues are not "new"

    # ----- small helpers -----

    def log(self, text):
        """Add one line to the trail of actions (a singly linked list)."""
        self.trail.add_last(text)

    def remember(self, kind, first="", second="", third="", fourth=""):
        """Write a player action in the journal, so a save can replay it."""
        self.journal.append(JournalEntry(kind, first, second, third, fourth))

    def add_note(self, text):
        """Write a note at the front of the notebook. When it is full, the
        oldest note drops off the back: a deque works at both ends."""
        self.notebook.add_front(text)
        if len(self.notebook) > NOTEBOOK_SIZE:
            self.notebook.remove_back()

    def discover(self, evidence_id, how):
        """Add a clue to the inventory. Returns the Evidence, or None if it
        was already found. Finding a clue can unlock new leads."""
        evidence = self.case.evidence.get(evidence_id)
        if evidence is None or not self.inventory.add(evidence):
            return None
        self.just_found.append(evidence)
        self.log("Found " + evidence.name + " (" + how + ")")
        self.add_note("Found: " + evidence.name)
        new_leads = self.case.leads_unlocked_by.get(evidence_id)
        if new_leads is not None:
            for lead in new_leads:
                if self.leads.add(lead):
                    self.log("New lead: " + lead.title)
        if self.timeline.add_new_events(self.inventory) > 0:
            self.log("New event pinned to the timeline wall")
        return evidence

    # ----- Search Lab -----

    def search_records(self, name, use_binary, counter=None):
        """Search the records computer by name. Returns an Array of records;
        any clue they prove goes into the inventory (and self.just_found)."""
        self.just_found = Array()
        self.actions += 1
        records = self.case.records.search_by_name(name, use_binary, counter)
        method = "linear"
        if use_binary:
            method = "binary"
        self.remember("search", name, method)
        self.log(f"Searched the records for '{name.strip()}' ({method} search): "
                 f"{records.size} found")
        for record in records:
            if record.reveals is not None:
                self.discover(record.reveals, "records computer")
        return records

    def look_up_record(self, number, balanced=True):
        """Find one record by its number using an index tree."""
        self.just_found = Array()
        self.actions += 1
        record = self.case.records.look_up(number, balanced)
        tree = "bst"
        if balanced:
            tree = "avl"
        self.remember("lookup", str(number), tree)
        if record is None:
            self.log(f"Looked up record #{number}: no such record")
            return None
        self.log(f"Looked up record #{number}")
        if record.reveals is not None:
            self.discover(record.reveals, "records computer")
        return record

    # ----- Lead desk -----

    def follow_next_lead(self):
        """Follow the lead at the front of the desk. Returns it (or None)."""
        self.just_found = Array()
        self.leads.fill()
        lead = self.leads.take_next()
        if lead is None:
            return None
        self.actions += 1
        self.remember("follow")
        self.log("Followed the lead: " + lead.title)
        if lead.note != "":
            self.add_note(lead.note)
        for evidence_id in lead.reveals:
            self.discover(evidence_id, "lead: " + lead.title)
        self.leads.fill()
        return lead

    def postpone_lead(self):
        lead = self.leads.postpone()
        if lead is not None:
            self.remember("postpone")
            self.log("Postponed the lead: " + lead.title)
        return lead

    def fill_lead_desk(self):
        """Move waiting leads onto the desk. Returns how many moved."""
        before = len(self.leads.desk)
        self.leads.fill()
        moved = len(self.leads.desk) - before
        if moved > 0:
            self.remember("fill")
        return moved

    # ----- Notebook -----

    def add_note_at_back(self, text):
        """Write at the back (oldest end). Refused when the notebook is full."""
        if len(self.notebook) >= NOTEBOOK_SIZE:
            return False
        self.notebook.add_back(text)
        return True

    def write_note(self, text, at_top):
        """A note the player writes (at the top or the bottom). Returns False
        if a note at the bottom does not fit."""
        if at_top:
            self.add_note(text)
            self.remember("note", text, "top")
            return True
        if not self.add_note_at_back(text):
            return False
        self.remember("note", text, "bottom")
        return True

    def tear_out(self, from_front):
        """Remove the newest (front) or oldest (back) note. Returns its text."""
        if self.notebook.is_empty():
            return None
        if from_front:
            text = self.notebook.remove_front()
            self.remember("tear", "top")
        else:
            text = self.notebook.remove_back()
            self.remember("tear", "bottom")
        self.torn_notes.push(TornNote(text, from_front))
        return text

    def undo_tear(self):
        """Put the last torn-out note back where it came from (a Stack: last
        torn out, first put back). False if there is nothing to undo."""
        if self.torn_notes.is_empty():
            return False
        torn = self.torn_notes.pop()
        self.remember("untear")
        if torn.from_front:
            self.notebook.add_front(torn.text)
        else:
            self.notebook.add_back(torn.text)
        return True

    # ----- Timeline Wall -----

    def sort_timeline(self, algorithm, moves=None):
        """Sort the wall by time. Returns the StepCounter of that sort."""
        self.just_found = Array()
        self.actions += 1
        self.remember("sort", algorithm)
        counter = self.timeline.sort(algorithm, moves)
        self.log(f"Sorted the timeline wall with {algorithm} sort "
                 f"({counter.comparisons} comparisons)")
        return counter

    def expose_contradiction(self, one, other):
        """Point at two events that cannot both be true. Returns a message."""
        self.just_found = Array()
        if not self.timeline.is_sorted():
            return "Sort the wall by time first, so you can see what clashes."
        if one == other:
            return "Pick two different events."
        self.actions += 1
        self.remember("expose", one, other)
        contradiction = self.timeline.find_contradiction(one, other)
        if contradiction is None:
            self.log("Checked two events: no contradiction")
            return "Those two events can both be true. No contradiction there."
        if self.timeline.exposed.contains(contradiction.key()):
            return "You have already exposed that contradiction."
        self.timeline.exposed.put(contradiction.key(), True)
        self.log("Exposed a contradiction on the timeline wall")
        if contradiction.note != "":
            self.add_note(contradiction.note)
        if contradiction.reveals is not None:
            self.discover(contradiction.reveals, "timeline wall")
        return "Contradiction! " + contradiction.note

    # ----- Interrogation -----

    def talk_to(self, witness_id):
        """The conversation with a witness. It is kept, so you can come back
        and carry on where you stopped."""
        conversation = self.conversations.get(witness_id)
        if conversation is None:
            witness = self.case.witness_by_id.get(witness_id)
            conversation = Conversation(witness)
            self.conversations.put(witness_id, conversation)
            self.remember("talk", witness_id)
            self.log("Started questioning " + witness.name)
        return conversation

    def ask_question(self, conversation, side):
        """Ask question "a" or "b". A clue or note comes only the first time
        you hear an answer. Returns the DialogueLine, or None."""
        self.just_found = Array()
        child = conversation.child(side)
        if child is None:
            return None
        first_time = not conversation.heard.contains(child.value.code)
        line = conversation.ask(side)
        self.actions += 1
        self.remember("ask", conversation.witness.witness_id, side)
        self.log(f"Asked {conversation.witness.name}: {line.ask}")
        if first_time:
            if line.note != "":
                self.add_note(line.note)
            if line.reveals is not None:
                self.discover(line.reveals, "questioning " + conversation.witness.name)
        return line

    def back_a_question(self, conversation):
        """Go back to the question before (pops the conversation's stack)."""
        if conversation.go_back():
            self.remember("back", conversation.witness.witness_id)
            return True
        return False

    def start_over(self, conversation):
        """Back to the witness's opening statement."""
        if conversation.earlier.is_empty():
            return
        conversation.restart()
        self.remember("restart", conversation.witness.witness_id)

    # ----- Evidence board -----

    def trace_route(self, board, start, goal):
        """Find a route between two spots on a board (BFS for people, Dijkstra
        for the map). A key connection proves its clue. Returns a PathResult."""
        self.just_found = Array()
        self.actions += 1
        self.remember("route", board.kind, start, goal)
        result = board.route(start, goal)
        self.log(f"Traced a route from {start} to {goal}: {result}")
        if not result.found():
            return result
        for connection in self.case.key_connections:
            if connection.matches(board.kind, start, goal) and \
                    not self.connections_found.contains(connection.key()):
                self.connections_found.put(connection.key(), True)
                if connection.note != "":
                    self.add_note(connection.note)
                if connection.reveals is not None:
                    self.discover(connection.reveals, "evidence board")
        return result

    # ----- Accusing -----

    def accuse(self, accusation):
        """Judge an accusation (see accusation.py) and return the Verdict."""
        self.just_found = Array()
        verdict = self.rules.judge(accusation, self.case, self.inventory)
        self.remember("accuse", text_or_empty(accusation.suspect_id), text_or_empty(accusation.motive),
                      text_or_empty(accusation.means), text_or_empty(accusation.opportunity))
        if verdict.outcome != "rejected":
            self.actions += 1
            suspect = self.case.suspects.get(accusation.suspect_id)
            self.log("Accused " + suspect.name + ": " + verdict.headline)
        return verdict

    # ----- Hints -----

    def ask_for_hint(self):
        """A hint about what to do next (each one costs points: see
        scoring.py). The first hint about a clue names the tool to use;
        asking again says exactly what to do. Returns the hint's text."""
        hint = next_hint(self)
        times = self.hint_levels.get(hint.target, 0) + 1
        self.hint_levels.put(hint.target, times)
        self.hints_used += 1
        self.remember("hint")
        text = hint.short
        if times > 1:
            text = hint.full
        self.log("Asked for a hint")
        self.add_note("Hint: " + text)
        return text

    def is_cleared(self, suspect_id):
        return self.rules.is_cleared(suspect_id)

    def is_over(self):
        return self.rules.is_over()

    def tries_left(self):
        return self.rules.tries_left


def text_or_empty(value):
    """Journal entries hold text: an empty slot (None) is written as ""."""
    if value is None:
        return ""
    return value
