"""
timeline_wall.py - Sort the events by time, then expose a contradiction.

Choosing an algorithm sorts the real wall straight away and records every
move (compare, swap, write) in a Queue. The screen then replays those moves
one by one on its own copy of the cards, so you watch the algorithm work,
with live counters. When the wall is sorted, click two cards that cannot
both be true and press "Expose contradiction".
"""

import pygame

from dsa.counter import StepCounter
from dsa.sorting import sort_names
from dsa.stack_queue import Queue
from screens.base_screen import Screen
from support import theme
from support.button import Button

CARD_WIDTH = 164
CARD_HEIGHT = 170
PER_ROW = 7
SLOW = 5            # moves per second
FAST = 30


class TimelineWallScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        self.sort_buttons = []
        names = sort_names()
        for number in range(names.size):
            label = names.get(number).capitalize()
            self.sort_buttons.append(Button(label, (196 + number * 118, 548, 110, 40), size=18))
        self.speed_button = Button("Speed: slow", (918, 548, 150, 40), "quiet", 18)
        self.skip = Button("Skip", (1080, 548, 152, 40), "quiet", 18)
        self.expose = Button("Expose contradiction", (980, 600, 252, 44), "danger", 20)
        self.back = Button("Back", (24, 652, 150, 48), "quiet")
        self.display = None         # the cards as shown (an Array of events)
        self.moves = Queue()        # recorded moves still to replay
        self.live = StepCounter()   # counts the moves replayed so far
        self.speed = SLOW
        self.timer = 0.0
        self.first_lit = -1         # positions lit up by the last move
        self.second_lit = -1
        self.lit_kind = ""
        self.algorithm = ""
        self.selected = []          # up to two event IDs picked by the player
        self.message = "Pick an algorithm to sort the wall by time."

    def on_enter(self):
        self.display = self.app.investigation.timeline.cards.copy()

    def animating(self):
        return not self.moves.is_empty()

    def card_rect(self, position):
        row = position // PER_ROW
        column = position % PER_ROW
        return pygame.Rect(44 + column * (CARD_WIDTH + 8), 144 + row * (CARD_HEIGHT + 20),
                           CARD_WIDTH, CARD_HEIGHT)

    # ----- input -----

    def handle_event(self, event):
        if self.back.is_clicked(event):
            self.finish_animation()
            self.app.go_back()
            return
        if self.speed_button.is_clicked(event):
            if self.speed == SLOW:
                self.speed = FAST
                self.speed_button.label = "Speed: fast"
            else:
                self.speed = SLOW
                self.speed_button.label = "Speed: slow"
            return
        if self.skip.is_clicked(event):
            self.finish_animation()
            return
        if self.animating():
            return                  # wait for the animation (or Skip)
        for button in self.sort_buttons:
            if button.is_clicked(event):
                self.start_sort(button.label.lower())
                return
        if self.expose.is_clicked(event):
            self.try_expose()
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for position in range(self.display.size):
                if self.card_rect(position).collidepoint(event.pos):
                    self.toggle(self.display.get(position).event_id)

    def start_sort(self, algorithm):
        self.display = self.app.investigation.timeline.cards.copy()   # the order before sorting
        self.moves = Queue()
        self.app.investigation.sort_timeline(algorithm, self.moves)    # sorts the real wall now
        self.live = StepCounter()
        self.algorithm = algorithm
        self.selected = []
        self.message = f"Watching {algorithm} sort..."
        if self.moves.is_empty():
            self.message = "Already sorted: nothing had to move."

    def finish_animation(self):
        """Skip to the end: replay every move that is left at once."""
        while not self.moves.is_empty():
            self.replay(self.moves.dequeue())
        self.after_animation()

    def after_animation(self):
        self.display = self.app.investigation.timeline.cards.copy()
        self.first_lit = -1
        self.second_lit = -1
        self.timer = 0.0
        if self.algorithm != "":
            self.message = (f"Sorted with {self.algorithm} sort. Now click two events "
                            f"that cannot both be true.")

    def toggle(self, event_id):
        if event_id in self.selected:
            self.selected.remove(event_id)
        else:
            self.selected.append(event_id)
            if len(self.selected) > 2:
                self.selected.pop(0)            # keep the two most recent picks

    def try_expose(self):
        if len(self.selected) != 2:
            self.message = "Click two cards first."
            return
        investigation = self.app.investigation
        self.message = investigation.expose_contradiction(self.selected[0], self.selected[1])
        for evidence in investigation.just_found:
            self.app.notify("New evidence: " + evidence.name)
        self.display = investigation.timeline.cards.copy()     # a new clue may pin a new event

    # ----- animation -----

    def update(self, seconds):
        if not self.animating():
            return
        self.timer += seconds
        while self.timer >= 1 / self.speed and not self.moves.is_empty():
            self.timer -= 1 / self.speed
            self.replay(self.moves.dequeue())
        if self.moves.is_empty():
            self.after_animation()

    def replay(self, move):
        """Apply one recorded move to the cards on screen."""
        self.first_lit = move.first
        self.second_lit = move.second
        self.lit_kind = move.kind
        if move.kind == "compare":
            self.live.comparisons += 1
        elif move.kind == "swap":
            self.display.swap(move.first, move.second)
            self.live.swaps += 1
        elif move.kind == "write":
            self.display.set(move.first, move.value)
            self.live.steps += 1

    # ----- drawing -----

    def draw(self, surface):
        investigation = self.app.investigation
        wall = investigation.timeline
        theme.draw_background(surface, "backgrounds/desk.png", theme.DARK_WOOD)
        top = pygame.Rect(24, 16, 1232, 92)
        theme.draw_panel(surface, top)
        theme.draw_text(surface, "TIMELINE WALL", 28, theme.OLD_GOLD, (48, 28), bold=True)
        theme.draw_text(surface, "Sort the events by time, then find two that cannot both be true.",
                        17, theme.CREAM, (48, 70), "sans")
        sorted_now = wall.is_sorted() and not self.animating()
        status = "SORTED BY TIME" if sorted_now else "NOT SORTED"
        color = (120, 180, 112) if sorted_now else (214, 96, 90)
        theme.draw_text(surface, status, 18, color, (1232, 30), "sans", True, "right")
        theme.draw_text(surface, f"Contradictions found: {wall.count_exposed()} of "
                        f"{investigation.case.contradictions.size}", 16, theme.CREAM,
                        (1232, 70), "sans", align="right")
        strip = pygame.Rect(24, 124, 1232, 404)
        pygame.draw.rect(surface, (118, 88, 58), strip, border_radius=8)
        pygame.draw.rect(surface, theme.DARK_WOOD, strip, width=6, border_radius=8)
        for position in range(self.display.size):
            self.draw_card(surface, position, self.display.get(position))
        self.draw_controls(surface)

    def draw_card(self, surface, position, event):
        rect = self.card_rect(position)
        theme.draw_shadow(surface, rect, 4, 130, 4)
        pygame.draw.rect(surface, theme.PAPER, rect, border_radius=4)
        border = theme.PAPER_SHADE
        width = 2
        if position in (self.first_lit, self.second_lit) and self.animating():
            border = theme.OLD_GOLD if self.lit_kind == "compare" else theme.BLOOD_RED
            width = 5
        if event.event_id in self.selected:
            border = theme.BLOOD_RED
            width = 5
        pygame.draw.rect(surface, border, rect, width=width, border_radius=4)
        pygame.draw.circle(surface, theme.BLOOD_RED, (rect.centerx, rect.top + 8), 6)
        theme.draw_text(surface, event.time_text, 26, theme.INK, (rect.left + 12, rect.top + 18),
                        "mono", True)
        theme.draw_wrapped(surface, event.text, 15, theme.INK,
                           pygame.Rect(rect.left + 12, rect.top + 54, rect.width - 22, 88), bold=True)
        theme.draw_wrapped(surface, event.source, 12, theme.FADED_INK,
                           pygame.Rect(rect.left + 12, rect.bottom - 26, rect.width - 22, 22), "sans")

    def draw_controls(self, surface):
        panel = pygame.Rect(24, 538, 1232, 110)
        theme.draw_panel(surface, panel)
        theme.draw_text(surface, "SORT WITH:", 16, theme.OLD_GOLD, (44, 558), "sans", True)
        busy = self.animating()
        for button in self.sort_buttons:
            button.enabled = not busy
            button.draw(surface)
        self.speed_button.draw(surface)
        self.skip.enabled = busy
        self.skip.draw(surface)
        counts = (f"comparisons {self.live.comparisons}    swaps {self.live.swaps}    "
                  f"writes {self.live.steps}")
        theme.draw_text(surface, counts, 18, theme.CREAM, (44, 604), "mono", True)
        self.expose.enabled = not busy and len(self.selected) == 2
        self.expose.draw(surface)
        theme.draw_wrapped(surface, self.message, 17, theme.CREAM,
                           pygame.Rect(196, 656, 1060, 48), "sans")
        self.back.draw(surface)
