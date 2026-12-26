"""
lead_desk.py - Where leads wait, and the desk where you work on them.

  left top     urgent leads: a max-heap, drawn as a tree AND as the array
               it really lives in (children of slot i are 2i+1 and 2i+2)
  left bottom  routine leads: a queue, first in first out
  right        the desk: a circular queue with 3 fixed slots. FRONT and
               REAR move round the slots; nothing is ever shifted.

Fill moves waiting leads onto the desk (urgent first), Follow works on the
FRONT folder, Postpone sends the front folder to the back.
"""

import pygame

from game.investigation import DESK_SIZE
from screens.base_screen import Screen
from support import theme
from support.button import Button

HEAP_AREA = pygame.Rect(44, 160, 560, 220)
SLOT_WIDTH = 176
ARRAY_BOXES = 5         # how many heap slots fit in the array picture


class LeadDeskScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        self.fill = Button("Fill the desk", (660, 586, 180, 46), size=19)
        self.follow = Button("Follow front lead", (852, 586, 206, 46), size=19)
        self.postpone = Button("Postpone", (1070, 586, 166, 46), "quiet", 19)
        self.back = Button("Back", (24, 652, 150, 48), "quiet")

    def handle_event(self, event):
        investigation = self.app.investigation
        desk = investigation.leads
        if self.back.is_clicked(event):
            self.app.go_back()
        elif self.fill.is_clicked(event):
            before = len(desk.desk)
            desk.fill()
            moved = len(desk.desk) - before
            if moved == 0:
                self.app.notify("Nothing moved: the desk is full or no leads are waiting.")
            else:
                self.app.notify(f"Moved {moved} waiting lead(s) onto the desk.")
        elif self.follow.is_clicked(event):
            lead = investigation.follow_next_lead()
            if lead is None:
                self.app.notify("No leads left to follow.")
                return
            self.app.notify("Lead followed: " + lead.title)
            for evidence in investigation.just_found:
                self.app.notify("New evidence: " + evidence.name)
        elif self.postpone.is_clicked(event):
            lead = investigation.postpone_lead()
            if lead is not None:
                self.app.notify("Moved to the back of the desk: " + lead.title)

    # ----- drawing -----

    def draw(self, surface):
        desk = self.app.investigation.leads
        theme.draw_background(surface, "backgrounds/desk.png", theme.DARK_WOOD)
        top = pygame.Rect(24, 16, 1232, 76)
        theme.draw_panel(surface, top)
        theme.draw_text(surface, "LEAD DESK", 28, theme.OLD_GOLD, (48, 26), bold=True)
        theme.draw_text(surface, "Urgent leads wait in a max-heap, routine leads in a queue. "
                        f"Only {DESK_SIZE} folders fit on the desk.", 17, theme.CREAM, (48, 62), "sans")
        self.draw_heap(surface, desk.urgent.heap.items)
        self.draw_routine(surface, desk.routine)
        self.draw_desk(surface, desk.desk)
        self.back.draw(surface)

    def draw_heap(self, surface, items):
        panel = pygame.Rect(24, 108, 600, 372)
        theme.draw_panel(surface, panel)
        theme.draw_text(surface, "URGENT LEADS  -  max-heap (priority queue)", 16, theme.OLD_GOLD,
                        (44, 122), "sans", True)
        if items.size == 0:
            theme.draw_text(surface, "No urgent leads waiting.", 18, theme.MUTED, (44, 170), "sans")
        for index in range(1, items.size):          # lines first, so circles sit on top
            parent_x, parent_y = heap_position((index - 1) // 2)
            x, y = heap_position(index)
            pygame.draw.line(surface, theme.OLD_GOLD, (parent_x, parent_y), (x, y), 3)
        for index in range(items.size):
            item = items.get(index)
            x, y = heap_position(index)
            color = theme.BLOOD_RED if index == 0 else theme.SLATE
            pygame.draw.circle(surface, color, (x, y), 26)
            pygame.draw.circle(surface, theme.OLD_GOLD, (x, y), 26, 2)
            theme.draw_text(surface, item.value.lead_id, 16, theme.CREAM, (x, y - 18), "sans", True, "center")
            theme.draw_text(surface, str(item.priority), 15, theme.OLD_GOLD, (x, y + 1), "sans", True, "center")
        # the same heap as the array it is stored in
        theme.draw_text(surface, "stored in an array:", 14, theme.MUTED, (44, 392), "sans")
        for index in range(min(items.size, ARRAY_BOXES)):
            box = pygame.Rect(44 + index * 92, 414, 86, 36)
            pygame.draw.rect(surface, theme.MIDNIGHT, box, border_radius=4)
            pygame.draw.rect(surface, theme.OLD_GOLD, box, width=2, border_radius=4)
            item = items.get(index)
            theme.draw_text(surface, f"{item.value.lead_id} ({item.priority})", 15, theme.CREAM,
                            box.center, "sans", True, "center")
            theme.draw_text(surface, f"[{index}]", 12, theme.MUTED, (box.centerx, box.bottom + 2),
                            "sans", align="center")
        if items.size > ARRAY_BOXES:
            theme.draw_text(surface, f"+{items.size - ARRAY_BOXES} more", 14, theme.MUTED,
                            (48 + ARRAY_BOXES * 92, 424), "sans")
        if items.size > 0:
            first = items.get(0).value
            theme.draw_text(surface, "Next out: " + first.title, 15, theme.CREAM, (604, 392),
                            "sans", True, "right")

    def draw_routine(self, surface, routine):
        panel = pygame.Rect(24, 494, 600, 146)
        theme.draw_panel(surface, panel)
        theme.draw_text(surface, "ROUTINE LEADS  -  queue (first in, first out)", 16, theme.OLD_GOLD,
                        (44, 508), "sans", True)
        if routine.is_empty():
            theme.draw_text(surface, "No routine leads waiting.", 18, theme.MUTED, (44, 548), "sans")
            return
        x = 44
        number = 0
        for lead in routine:
            folder = pygame.Rect(x, 540, 180, 60)
            draw_folder(surface, folder, lead)
            if number == 0:
                theme.draw_text(surface, "FRONT", 12, theme.BLOOD_RED, (folder.centerx, 604), "sans", True, "center")
            x += 192
            number += 1
        theme.draw_text(surface, "REAR", 12, theme.OLD_GOLD, (x - 192 + 90, 618), "sans", True, "center")

    def draw_desk(self, surface, queue):
        panel = pygame.Rect(640, 108, 616, 532)
        theme.draw_panel(surface, panel)
        theme.draw_text(surface, f"ON THE DESK  -  circular queue with {queue.capacity} slots",
                        16, theme.OLD_GOLD, (660, 122), "sans", True)
        for slot in range(queue.capacity):
            box = pygame.Rect(660 + slot * (SLOT_WIDTH + 12), 186, SLOT_WIDTH, 150)
            theme.draw_text(surface, f"slot {slot}", 14, theme.MUTED, (box.centerx, 156), "sans", True, "center")
            lead = queue.slots.get(slot)
            if lead is None:
                pygame.draw.rect(surface, theme.MIDNIGHT, box, border_radius=6)
                pygame.draw.rect(surface, theme.MUTED, box, width=2, border_radius=6)
                theme.draw_text(surface, "(empty)", 16, theme.MUTED, box.center, "sans", align="center")
            else:
                draw_folder(surface, box, lead)
            if not queue.is_empty() and slot == queue.front:
                theme.draw_text(surface, "^ FRONT", 15, theme.BLOOD_RED, (box.centerx, 344), "sans", True, "center")
            if not queue.is_empty() and slot == queue.rear_index():
                theme.draw_text(surface, "^ REAR", 15, theme.OLD_GOLD, (box.centerx, 364), "sans", True, "center")
        rule = (f"front = {queue.front}    count = {queue.count}    "
                f"rear = (front + count - 1) % {queue.capacity}")
        if not queue.is_empty():
            rule += f" = {queue.rear_index()}"
        theme.draw_text(surface, rule, 15, theme.CREAM, (660, 396), "mono")
        sheet = pygame.Rect(660, 428, 576, 140)
        theme.draw_paper(surface, sheet)
        if queue.is_empty():
            theme.draw_text(surface, "The desk is empty. Fill it, or find more clues.", 18,
                            theme.FADED_INK, (676, 444), "sans")
        else:
            lead = queue.peek()
            theme.draw_text(surface, "NEXT TO FOLLOW", 13, theme.BLOOD_RED, (676, 440), "sans", True)
            theme.draw_text(surface, lead.title, 21, theme.INK, (676, 458), bold=True)
            theme.draw_wrapped(surface, lead.text, 16, theme.INK, pygame.Rect(676, 490, 544, 72), "sans")
        self.fill.enabled = not queue.is_full()
        self.follow.enabled = not queue.is_empty()
        self.postpone.enabled = len(queue) > 1
        self.fill.draw(surface)
        self.follow.draw(surface)
        self.postpone.draw(surface)


def heap_position(index):
    """Where heap slot `index` goes in the tree picture. Level 0 holds slot 0,
    level 1 holds slots 1-2, level 2 holds slots 3-6, and so on."""
    level = 0
    first = 0           # first slot on this level
    width = 1           # how many slots fit on this level
    while index >= first + width:
        first += width
        width *= 2
        level += 1
    spacing = HEAP_AREA.width / width
    x = HEAP_AREA.left + spacing * (index - first) + spacing / 2
    y = HEAP_AREA.top + 28 + level * 56
    return int(x), int(y)


def draw_folder(surface, rect, lead):
    """A manila folder with the lead's ID, title and urgency."""
    pygame.draw.rect(surface, (196, 154, 82), (rect.left + 8, rect.top - 6, 56, 10), border_radius=3)
    pygame.draw.rect(surface, theme.PAPER, rect, border_radius=5)
    pygame.draw.rect(surface, theme.OLD_GOLD, rect, width=2, border_radius=5)
    theme.draw_text(surface, lead.lead_id, 14, theme.BLOOD_RED, (rect.left + 8, rect.top + 6), "sans", True)
    theme.draw_wrapped(surface, lead.title, 14, theme.INK,
                       pygame.Rect(rect.left + 8, rect.top + 24, rect.width - 14, rect.height - 40), "sans", True)
    if lead.urgency > 0:
        for dot in range(lead.urgency):
            pygame.draw.circle(surface, theme.BLOOD_RED, (rect.left + 14 + dot * 13, rect.bottom - 11), 5)
    else:
        theme.draw_text(surface, "routine", 12, theme.FADED_INK, (rect.left + 8, rect.bottom - 18), "sans")
