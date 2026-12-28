"""
tree_page.py - Test Console: binary search tree and AVL tree.

In a binary search tree, smaller keys go left and bigger keys go right, so
searching follows one path from the root. Insert 10, 20, 30, 40 into a plain
BST and it becomes a long line; the AVL tree rotates to stay balanced (each
node shows its balance factor, which never leaves -1..+1).
"""

import random

import pygame

from dsa.trees import BinarySearchTree, AVLTree
from screens.console_pages.controls import (VISUAL, TOP, op_button, value_box, read_number, mode_buttons,
                                            clicked_mode, draw_modes, clicked_label, draw_all)
from support import theme
from visuals.tree_view import draw_tree

LABELS = ("Insert", "Delete", "Search", "Insert 7 random", "Clear",
          "Preorder", "Inorder", "Postorder", "Level order")


class TreePage:
    title = "Trees"
    about = ("Smaller keys to the left, bigger to the right. The AVL tree rotates "
             "itself to stay short, so searches stay O(log n).")

    def __init__(self, console):
        self.console = console
        self.trees = (BinarySearchTree(), AVLTree())
        for tree in self.trees:
            for value in (50, 30, 70, 20, 40, 60, 80):
                tree.insert(value)
        self.modes = mode_buttons(("Binary search tree", "AVL tree"))
        self.value = value_box("Number", 3)
        self.buttons = []
        for slot in range(len(LABELS)):
            self.buttons.append(op_button(LABELS[slot], slot))
        self.kind = 0
        self.path = None

    def handle_event(self, event):
        mode = clicked_mode(self.modes, event)
        if mode != -1:
            self.kind = mode
            self.path = None
            return
        if self.value.handle_event(event):
            self.run("Insert")
        label = clicked_label(self.buttons, event)
        if label != "":
            self.run(label)

    def run(self, label):
        tree = self.trees[self.kind]
        number = read_number(self.value)
        if label in ("Insert", "Delete", "Search") and number is None:
            self.console.say("Type a whole number first.")
            return
        tree.counter.reset()
        rotations = 0
        if self.kind == 1:
            rotations = tree.rotation_log.size
        self.path = None
        if label == "Insert":
            tree.insert(number)
            self.value.text = ""
            self.path = tree.search_path(number)
            message = f"Inserted {number}: it went left or right at each node down the gold path."
        elif label == "Delete":
            tree.delete(number)
            if tree.removed:
                message = f"Deleted {number}."
            else:
                message = f"{number} is not in the tree."
        elif label == "Search":
            self.path = tree.search_path(number)
            if tree.contains(number):
                message = f"Found {number} after {self.path.size} nodes."
            else:
                message = f"{number} is not here: the search fell off the tree after {self.path.size} nodes."
        elif label == "Insert 7 random":
            for count in range(7):
                tree.insert(random.randint(1, 99))
            message = "Inserted seven random numbers."
        elif label == "Clear":
            self.trees = replace(self.trees, self.kind)
            self.console.say("An empty tree.")
            return
        else:
            message = label + ": " + traversal(tree, label)
        if self.kind == 1 and tree.rotation_log.size > rotations:
            message += "  Rotated: " + tree.rotation_log.get(tree.rotation_log.size - 1) + "."
        self.console.say(message)
        self.console.show_cost(tree.counter)

    def update(self, seconds):
        pass

    def draw(self, surface):
        draw_modes(surface, self.modes, self.kind)
        tree = self.trees[self.kind]
        area = pygame.Rect(VISUAL.left + 20, TOP, VISUAL.width - 40, VISUAL.bottom - TOP - 36)
        draw_tree(surface, tree.root, area, self.path, self.kind == 1)
        theme.draw_text(surface, f"{tree.size()} nodes, height {tree.height()}", 15, theme.CREAM,
                        (VISUAL.right - 20, VISUAL.top + 20), "sans", True, "right")
        draw_all(surface, self.buttons, (self.value,))


def traversal(tree, label):
    """The keys in the order a traversal visits them, as text."""
    if label == "Preorder":
        keys = tree.preorder()
    elif label == "Inorder":
        keys = tree.inorder()
    elif label == "Postorder":
        keys = tree.postorder()
    else:
        keys = tree.level_order()
    text = ""
    for key in keys:
        text += str(key) + " "
    return text


def replace(trees, kind):
    """The pair of trees, with a new empty one in place of number `kind`."""
    if kind == 0:
        return (BinarySearchTree(), trees[1])
    return (trees[0], AVLTree())
