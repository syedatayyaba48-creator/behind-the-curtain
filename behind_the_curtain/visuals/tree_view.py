"""
tree_view.py - Draw a binary tree (BST or AVL).

Where does each node go?
  across  its position in an INORDER walk (left subtree, node, right
          subtree). In a search tree that is the sorted order, so smaller
          keys sit further left, and two nodes can never overlap.
  down    its depth: the root at the top, its children one level lower.

A search path is drawn in gold, with a red ring on the node it ended at.
For an AVL tree each node also shows its balance factor (left height minus
right height), which always stays between -1 and +1.
"""

import pygame

from dsa.array import Array
from dsa.trees import balance_factor
from support import theme


class Placed:
    """A tree node and where it is drawn."""

    def __init__(self, node, depth):
        self.node = node
        self.depth = depth
        self.x = 0
        self.y = 0


def collect(node, depth, placed):
    """Recursive inorder walk that lists every node with its depth."""
    if node is None:
        return
    collect(node.left, depth + 1, placed)
    placed.append(Placed(node, depth))
    collect(node.right, depth + 1, placed)


def place_nodes(root, area):
    """Every node of the tree with its x and y inside `area`."""
    placed = Array()
    collect(root, 0, placed)
    deepest = 0
    for item in placed:
        deepest = max(deepest, item.depth)
    level_gap = min(70, (area.height - 60) // max(1, deepest))
    for column in range(placed.size):
        item = placed.get(column)
        item.x = int(area.left + (column + 0.5) * area.width / placed.size)
        item.y = area.top + 30 + item.depth * level_gap
    return placed


def find_placed(placed, node):
    """The Placed for a node (linear search: trees here are small)."""
    for item in placed:
        if item.node is node:
            return item
    return None


def draw_tree(surface, root, area, path=None, show_balance=False):
    """`path` is an Array of keys visited by a search (or None)."""
    if root is None:
        theme.draw_text(surface, "(empty tree)   root = None", 18, theme.MUTED,
                        (area.left + 20, area.top + 40), "sans")
        return
    placed = place_nodes(root, area)
    radius = max(12, min(20, area.width // (placed.size * 3)))
    for item in placed:                         # lines first, circles on top
        for child in (item.node.left, item.node.right):
            if child is not None:
                below = find_placed(placed, child)
                color = theme.MUTED
                if path is not None and path.contains(item.node.value) and path.contains(child.value):
                    color = theme.OLD_GOLD
                pygame.draw.line(surface, color, (item.x, item.y), (below.x, below.y), 3)
    for item in placed:
        on_path = path is not None and path.contains(item.node.value)
        fill = theme.SLATE
        if on_path:
            fill = (74, 60, 34)
        pygame.draw.circle(surface, fill, (item.x, item.y), radius)
        pygame.draw.circle(surface, theme.OLD_GOLD if on_path else theme.CREAM, (item.x, item.y), radius, 2)
        image = theme.font(15 if radius >= 16 else 12, "sans", True).render(str(item.node.value), True, theme.CREAM)
        surface.blit(image, image.get_rect(center=(item.x, item.y)))
        if path is not None and path.size > 0 and item.node.value == path.get(path.size - 1):
            pygame.draw.circle(surface, theme.BLOOD_RED, (item.x, item.y), radius + 5, 3)
        if show_balance:
            balance = balance_factor(item.node)
            text = str(balance)
            if balance > 0:
                text = "+" + text
            theme.draw_text(surface, text, 12, theme.MUTED, (item.x, item.y + radius + 1), "sans", True, "center")
