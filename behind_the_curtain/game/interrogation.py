"""
interrogation.py - Questioning witnesses through branching dialogue.

Each witness has a BinaryTree of DialogueLines. The root is their opening
line; the LEFT child follows question A and the RIGHT child follows
question B. A leaf ends that line of questioning. The case loader builds
these trees recursively from the case file.

DialogueLine   one answer: the question that leads to it, what the witness
               says, and an optional clue or note it gives you
Witness        a person you can question, with their dialogue tree
Conversation   one interrogation in progress:
                 current  the node you are on
                 earlier  a Stack of the nodes you came from, so you can
                          go back a question (backtracking)
                 heard    HashTable of the lines you have already heard
"""

from dsa.array import Array
from dsa.hash_table import HashTable
from dsa.stack_queue import Stack


class DialogueLine:
    def __init__(self, code, ask, line):
        self.code = code            # unique, e.g. "W1ab" (witness W1, answer a, then b)
        self.ask = ask              # the question that leads here ("" for the opening line)
        self.line = line            # what the witness says
        self.reveals = None         # evidence ID, or None
        self.note = ""

    def __str__(self):
        return self.code


class Witness:
    def __init__(self, witness_id, name):
        self.witness_id = witness_id
        self.name = name
        self.role = ""
        self.photo = ""
        self.tree = None            # a BinaryTree of DialogueLines


class Conversation:
    def __init__(self, witness):
        self.witness = witness
        self.current = witness.tree.root
        self.earlier = Stack()
        self.heard = HashTable()
        self.heard.put(self.current.value.code, True)

    def question(self, side):
        """The question for choice "a" or "b" here, or "" if there is none."""
        child = self.child(side)
        if child is None:
            return ""
        return child.value.ask

    def child(self, side):
        if side == "a":
            return self.current.left
        return self.current.right

    def ask(self, side):
        """Ask question "a" or "b". Returns the new DialogueLine, or None."""
        child = self.child(side)
        if child is None:
            return None
        self.earlier.push(self.current)
        self.current = child
        self.heard.put(child.value.code, True)
        return child.value

    def go_back(self):
        """Step back to the previous question. False if we are at the start."""
        if self.earlier.is_empty():
            return False
        self.current = self.earlier.pop()
        return True

    def restart(self):
        self.earlier.clear()
        self.current = self.witness.tree.root

    def is_finished(self):
        return self.current.left is None and self.current.right is None

    def path(self):
        """The lines from the opening line to the current one, as an Array.
        The Stack holds the earlier nodes oldest first, then we add the current."""
        lines = Array()
        for node in self.earlier:
            lines.append(node.value)
        lines.append(self.current.value)
        return lines

    def heard_count(self):
        return self.heard.size

    def line_count(self):
        return self.witness.tree.size()
