"""
structure_view.py - Pictures of our data structures, drawn with Pygame.

Each function draws one structure inside an `area` (a pygame.Rect). They
only READ the structures (head, next, block, front...), never change them.

    draw_array            the fixed block, used slots and empty ones
    draw_linked_list      nodes and arrows (singly, doubly or circular)
    draw_stack            a pile, top at the top
    draw_row              a queue or deque, front on the left
    draw_circular_queue   slots on a ring, with FRONT and REAR
    draw_hash_table       buckets, each with its chain of entries
    draw_heap             the heap as a tree and as the array it lives in
    draw_graph            vertices, weighted edges, a visit order or a path
"""

import math

import pygame

from support import theme

BOX = 58                # width of one value box
GAP = 30                # space for an arrow between boxes
GOLD_FILL = (74, 60, 34)
FOUND_FILL = (40, 78, 46)


def draw_box(surface, rect, text, highlight=False, empty=False):
    """One value in a box. Gold border when highlighted, dim when empty."""
    if empty:
        pygame.draw.rect(surface, theme.MIDNIGHT, rect, border_radius=6)
        pygame.draw.rect(surface, theme.MUTED, rect, width=1, border_radius=6)
        draw_centered(surface, text, 13, theme.MUTED, rect)
        return
    fill = GOLD_FILL if highlight else theme.SLATE
    pygame.draw.rect(surface, fill, rect, border_radius=6)
    border = theme.OLD_GOLD if highlight else theme.CREAM
    pygame.draw.rect(surface, border, rect, width=3 if highlight else 1, border_radius=6)
    draw_centered(surface, short_text(text), 17, theme.CREAM, rect)


def draw_centered(surface, text, size, color, rect, bold=True):
    image = theme.font(size, "sans", bold).render(str(text), True, color)
    surface.blit(image, image.get_rect(center=rect.center))


def short_text(value):
    """Keep long values from spilling out of their box."""
    text = str(value)
    if len(text) > 6:
        return text[:5] + "."
    return text


def draw_arrow(surface, start, end, color=None, width=2, head=8):
    """A line with an arrow head at `end`."""
    if color is None:
        color = theme.OLD_GOLD
    pygame.draw.line(surface, color, start, end, width)
    angle = math.atan2(end[1] - start[1], end[0] - start[0])
    left = (end[0] - head * math.cos(angle - 0.45), end[1] - head * math.sin(angle - 0.45))
    right = (end[0] - head * math.cos(angle + 0.45), end[1] - head * math.sin(angle + 0.45))
    pygame.draw.polygon(surface, color, [end, left, right])


def label(surface, text, position, color=None, size=13):
    if color is None:
        color = theme.MUTED
    theme.draw_text(surface, text, size, color, position, "sans", True, "center")


# ----- Array -----

def draw_array(surface, array, area, highlight=-1):
    """The whole block: used slots hold values, the rest are empty (None)."""
    per_row = max(1, (area.width - 20) // (BOX + 6))
    for index in range(array.capacity):
        row = index // per_row
        column = index % per_row
        box = pygame.Rect(area.left + 10 + column * (BOX + 6), area.top + 40 + row * (BOX + 34), BOX, BOX)
        if index < array.size:
            draw_box(surface, box, array.get(index), index == highlight)
        else:
            draw_box(surface, box, "None", empty=True)
        label(surface, f"[{index}]", (box.centerx, box.bottom + 4))
    theme.draw_text(surface, f"size {array.size}   capacity {array.capacity}", 16, theme.CREAM,
                    (area.left + 10, area.top + 8), "sans", True)


# ----- Linked lists -----

def list_values(linked_list):
    """The values of any of our lists, front to back. A circular list is
    walked once round, so this always stops."""
    values = []
    node = linked_list.head
    for count in range(linked_list.size):
        values.append(node.value)
        node = node.next
    return values


def draw_linked_list(surface, linked_list, area, kind, highlight=None):
    """kind: "singly", "doubly" or "circular". `highlight` is a value to mark."""
    values = list_values(linked_list)
    if len(values) == 0:
        theme.draw_text(surface, "(empty)   head = None", 18, theme.MUTED, (area.left + 20, area.top + 60), "sans")
        return
    per_row = max(1, (area.width - 40) // (BOX + GAP))
    places = []
    for position in range(len(values)):
        row = position // per_row
        column = position % per_row
        box = pygame.Rect(area.left + 20 + column * (BOX + GAP), area.top + 50 + row * (BOX + 56), BOX, BOX)
        places.append(box)
    for position in range(len(values) - 1):
        here = places[position]
        there = places[position + 1]
        if here.top == there.top:
            draw_arrow(surface, (here.right + 2, here.centery - 6), (there.left - 2, there.centery - 6))
            if kind == "doubly":
                draw_arrow(surface, (there.left - 2, there.centery + 8), (here.right + 2, here.centery + 8),
                           theme.MUTED)
        else:                                   # the next node starts a new row
            draw_arrow(surface, (here.centerx, here.bottom + 2), (there.centerx, there.top - 2))
    for position in range(len(values)):
        draw_box(surface, places[position], values[position], values[position] == highlight)
    first = places[0]
    last = places[-1]
    label(surface, "head", (first.centerx, first.top - 20), theme.OLD_GOLD)
    if linked_list.size > 1 or kind != "singly":
        label(surface, "tail", (last.centerx, last.bottom + 4), theme.OLD_GOLD)
    if kind == "circular":
        bottom = max(first.bottom, last.bottom) + 30
        points = [(last.right - 10, last.bottom), (last.right - 10, bottom), (first.left + 10, bottom),
                  (first.left + 10, first.bottom + 2)]
        pygame.draw.lines(surface, theme.BLOOD_RED, False, points[:-1], 2)
        draw_arrow(surface, points[2], points[3], theme.BLOOD_RED)
        label(surface, "tail.next = head", ((first.left + last.right) // 2, bottom + 4), theme.BLOOD_RED)
    else:
        label(surface, "None", (last.right + 28, last.centery - 8))


# ----- Stack, queues, deque -----

def draw_stack(surface, stack, area):
    """A pile of boxes. The top of the stack is drawn at the top."""
    count = len(stack)
    height = min(44, (area.height - 70) // max(1, count))
    x = area.centerx - 80
    bottom = area.bottom - 30
    pygame.draw.line(surface, theme.CREAM, (x - 10, bottom + 2), (x + 170, bottom + 2), 3)
    position = 0
    for value in stack:                         # bottom first
        box = pygame.Rect(x, bottom - (position + 1) * height, 160, height - 4)
        draw_box(surface, box, value, position == count - 1)
        position += 1
    if count == 0:
        theme.draw_text(surface, "(empty)", 18, theme.MUTED, (x + 40, bottom - 40), "sans")
    else:
        top_y = bottom - count * height + height // 2 - 10
        theme.draw_text(surface, "<- top", 16, theme.OLD_GOLD, (x + 172, top_y), "sans", True)


def draw_row(surface, values, area, front_label, back_label):
    """A queue or a deque: a row of boxes, front on the left."""
    if len(values) == 0:
        theme.draw_text(surface, "(empty)", 18, theme.MUTED, (area.left + 20, area.top + 80), "sans")
        return
    per_row = max(1, (area.width - 40) // (BOX + 10))
    for position in range(len(values)):
        row = position // per_row
        column = position % per_row
        box = pygame.Rect(area.left + 20 + column * (BOX + 10), area.top + 70 + row * (BOX + 44), BOX, BOX)
        draw_box(surface, box, values[position], position == 0)
        if position == 0:
            label(surface, front_label, (box.centerx, box.top - 20), theme.BLOOD_RED)
        if position == len(values) - 1:
            label(surface, back_label, (box.centerx, box.bottom + 4), theme.OLD_GOLD)


def draw_circular_queue(surface, queue, area):
    """Every slot of the fixed block on a ring. FRONT and REAR move round."""
    center = (area.centerx - 120, area.centery + 10)
    radius = min(area.height // 2 - 60, 150)
    for slot in range(queue.capacity):
        angle = -math.pi / 2 + 2 * math.pi * slot / queue.capacity
        box = pygame.Rect(0, 0, BOX, BOX)
        box.center = (center[0] + radius * math.cos(angle), center[1] + radius * math.sin(angle))
        value = queue.slots.get(slot)
        if value is None:
            draw_box(surface, box, "None", empty=True)
        else:
            draw_box(surface, box, value)
        label(surface, f"slot {slot}", (box.centerx, box.bottom + 2))
        if not queue.is_empty() and slot == queue.front:
            label(surface, "FRONT", (box.centerx, box.top - 18), theme.BLOOD_RED, 14)
        if not queue.is_empty() and slot == queue.rear_index():
            label(surface, "REAR", (box.centerx, box.top - 34), theme.OLD_GOLD, 14)
    text_left = area.centerx + 120
    lines = (f"front = {queue.front}", f"count = {queue.count}",
             f"rear = (front + count - 1) % {queue.capacity}")
    y = area.top + 80
    for line in lines:
        theme.draw_text(surface, line, 17, theme.CREAM, (text_left, y), "mono")
        y += 30
    if not queue.is_empty():
        theme.draw_text(surface, f"     = {queue.rear_index()}", 17, theme.CREAM, (text_left, y), "mono")


# ----- Hash table -----

def draw_hash_table(surface, table, area, highlight_bucket=-1):
    """Buckets in one or two columns. Each bucket shows its chain of entries."""
    columns = 1
    if table.capacity > 12:
        columns = 2
    rows = (table.capacity + columns - 1) // columns
    row_height = min(40, (area.height - 40) // rows)
    column_width = area.width // columns
    for bucket in range(table.capacity):
        column = bucket // rows
        row = bucket % rows
        left = area.left + 10 + column * column_width
        top = area.top + 36 + row * row_height
        color = theme.OLD_GOLD if bucket == highlight_bucket else theme.MUTED
        theme.draw_text(surface, f"[{bucket}]", 14, color, (left, top + row_height // 2 - 8), "mono", True)
        node = table.buckets.get(bucket)
        x = left + 42
        while node is not None and x < left + column_width - 60:
            entry = pygame.Rect(x, top + 2, 120, row_height - 6)
            pygame.draw.rect(surface, theme.SLATE, entry, border_radius=4)
            pygame.draw.rect(surface, color, entry, width=1, border_radius=4)
            text = str(node.key) + ": " + str(node.value)
            if len(text) > 15:
                text = text[:14] + "."
            draw_centered(surface, text, 12, theme.CREAM, entry, False)
            if node.next is not None:
                draw_arrow(surface, (entry.right, entry.centery), (entry.right + 14, entry.centery), color, 1, 5)
            x += 136
            node = node.next
    theme.draw_text(surface, f"{table.size} entries in {table.capacity} buckets   load factor "
                    f"{table.load_factor():.2f}   collisions {table.count_collisions()}", 15, theme.CREAM,
                    (area.left + 10, area.top + 8), "sans", True)


# ----- Heap -----

def heap_position(index, area):
    """Where heap slot `index` goes in the tree picture. Level 0 holds slot
    0, level 1 slots 1-2, level 2 slots 3-6, and so on."""
    level = 0
    first = 0
    width = 1
    while index >= first + width:
        first += width
        width *= 2
        level += 1
    spacing = area.width / width
    return int(area.left + spacing * (index - first) + spacing / 2), area.top + 26 + level * 62


def draw_heap(surface, items, area):
    """The heap's Array drawn twice: as a tree (children of slot i are 2i+1
    and 2i+2) and as the row of slots it really is."""
    tree_area = pygame.Rect(area.left, area.top, area.width, area.height - 90)
    for index in range(1, items.size):
        pygame.draw.line(surface, theme.OLD_GOLD, heap_position((index - 1) // 2, tree_area),
                         heap_position(index, tree_area), 2)
    for index in range(items.size):
        x, y = heap_position(index, tree_area)
        pygame.draw.circle(surface, theme.BLOOD_RED if index == 0 else theme.SLATE, (x, y), 20)
        pygame.draw.circle(surface, theme.OLD_GOLD, (x, y), 20, 2)
        draw_centered(surface, short_text(items.get(index)), 15, theme.CREAM, pygame.Rect(x - 20, y - 20, 40, 40))
    top = area.bottom - 70
    for index in range(min(items.size, 15)):
        box = pygame.Rect(area.left + 10 + index * 62, top, 56, 40)
        draw_box(surface, box, items.get(index), index == 0)
        label(surface, f"[{index}]", (box.centerx, box.bottom + 2))


# ----- Graph -----

def draw_graph(surface, board, start=None, goal=None, order=None, path=None):
    """A Board (game/board.py): spots at their x, y and weighted links. `order`
    numbers the spots in visit order; `path` highlights a route."""
    for link in board.links:
        one = board.spot_by_name.get(link.first)
        two = board.spot_by_name.get(link.second)
        color = theme.MUTED
        width = 3
        if path is not None and on_path(path, link.first, link.second):
            color = theme.OLD_GOLD
            width = 7
        pygame.draw.line(surface, color, (one.x, one.y), (two.x, two.y), width)
        middle = pygame.Rect(0, 0, 30, 20)
        middle.center = ((one.x + two.x) // 2, (one.y + two.y) // 2)
        pygame.draw.rect(surface, theme.MIDNIGHT, middle, border_radius=4)
        draw_centered(surface, str(link.weight), 13, theme.CREAM, middle)
    for spot in board.spots:
        color = theme.SLATE
        if spot.name == start:
            color = theme.BLOOD_RED
        elif spot.name == goal:
            color = GOLD_FILL
        pygame.draw.circle(surface, color, (spot.x, spot.y), 26)
        pygame.draw.circle(surface, theme.OLD_GOLD, (spot.x, spot.y), 26, 2)
        theme.draw_text(surface, spot.name, 14, theme.CREAM, (spot.x, spot.y + 30), "sans", True, "center")
    if order is not None:
        for number in range(order.size):
            spot = board.spot_by_name.get(order.get(number))
            pygame.draw.circle(surface, theme.OLD_GOLD, (spot.x + 22, spot.y - 22), 12)
            draw_centered(surface, str(number + 1), 13, theme.MIDNIGHT,
                          pygame.Rect(spot.x + 10, spot.y - 34, 24, 24))


def on_path(path, first, second):
    """True if first-second is one step along the path (either direction)."""
    for i in range(path.size - 1):
        here = path.get(i)
        there = path.get(i + 1)
        if (here == first and there == second) or (here == second and there == first):
            return True
    return False
