"""
test_console.py - The DSA Test Console: try every structure and algorithm
by hand, and see what each operation costs.

    left     one button per page, and a sentence about the page's structure
    top      the cost of the last operation: comparisons, swaps, steps
    middle   the page's picture of its structure
    bottom   what the last operation did, then the page's boxes and buttons

Each page lives in screens/console_pages/. The text version of this console
is still there too:  python text_console.py
"""

import pygame

from dsa.counter import StepCounter
from screens.base_screen import Screen
from screens.console_pages.array_page import ArrayPage
from screens.console_pages.controls import VISUAL, MESSAGE, CONTROLS
from screens.console_pages.graph_page import GraphPage
from screens.console_pages.hash_page import HashPage
from screens.console_pages.heap_page import HeapPage
from screens.console_pages.list_page import LinkedListPage
from screens.console_pages.search_page import SearchPage
from screens.console_pages.sort_page import SortPage
from screens.console_pages.stack_page import StackQueuePage
from screens.console_pages.tree_page import TreePage
from support import theme
from support.button import Button

PAGES = (ArrayPage, LinkedListPage, StackQueuePage, HashPage, HeapPage, TreePage, GraphPage,
         SearchPage, SortPage)


class TestConsoleScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        self.menu = []
        for number in range(len(PAGES)):
            self.menu.append(Button(PAGES[number].title, (40, 106 + number * 48, 188, 40), "quiet", 18))
        self.back = Button("Main menu", (40, 652, 188, 44), "quiet", 20)
        self.cost = None
        self.message = ""
        self.open_page(0)

    def open_page(self, number):
        self.chosen = number
        self.page = PAGES[number](self)
        self.cost = None
        self.message = self.page.about

    # ----- used by the pages -----

    def say(self, text):
        self.message = text

    def show_cost(self, counter):
        """Keep a copy of an operation's counts to show at the top."""
        self.cost = StepCounter()
        self.cost.comparisons = counter.comparisons
        self.cost.swaps = counter.swaps
        self.cost.steps = counter.steps

    # ----- the screen -----

    def handle_event(self, event):
        if self.back.is_clicked(event):
            self.app.go_back()
            return
        for number in range(len(self.menu)):
            if self.menu[number].is_clicked(event):
                self.open_page(number)
                return
        self.page.handle_event(event)

    def update(self, seconds):
        self.page.update(seconds)

    def draw(self, surface):
        theme.draw_background(surface, "backgrounds/desk.png", theme.DARK_WOOD)
        self.draw_top(surface)
        self.draw_menu(surface)
        theme.draw_panel(surface, VISUAL)
        pygame.draw.rect(surface, theme.MIDNIGHT, MESSAGE, border_radius=6)
        theme.draw_wrapped(surface, self.message, 16, theme.CREAM, MESSAGE.inflate(-24, -8), "sans")
        theme.draw_panel(surface, CONTROLS)
        self.page.draw(surface)

    def draw_top(self, surface):
        bar = pygame.Rect(24, 16, 1232, 60)
        theme.draw_panel(surface, bar)
        theme.draw_text(surface, "DSA TEST CONSOLE", 26, theme.OLD_GOLD, (48, 28), bold=True)
        theme.draw_text(surface, self.page.title, 20, theme.CREAM, (370, 33), "sans", True)
        if self.cost is None:
            text = "cost of the last operation appears here"
            color = theme.MUTED
        else:
            text = (f"last operation:  comparisons {self.cost.comparisons}   swaps {self.cost.swaps}"
                    f"   steps {self.cost.steps}")
            color = theme.CREAM
        theme.draw_text(surface, text, 17, color, (1232, 34), "sans", True, "right")

    def draw_menu(self, surface):
        theme.draw_panel(surface, pygame.Rect(24, 92, 220, 612))
        for number in range(len(self.menu)):
            if number == self.chosen:
                self.menu[number].style = "normal"
            else:
                self.menu[number].style = "quiet"
            self.menu[number].draw(surface)
        theme.draw_wrapped(surface, self.page.about, 14, theme.MUTED, pygame.Rect(40, 548, 188, 96), "sans")
        self.back.draw(surface)
