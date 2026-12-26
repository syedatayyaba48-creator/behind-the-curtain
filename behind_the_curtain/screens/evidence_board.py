"""
evidence_board.py - The cork board: two graphs from the case file.

  People  who knows whom. Polaroids are vertices, red strings are edges.
          "Find route" uses BFS: the route with the fewest links.
  Map     the museum. Rooms are vertices, corridors are weighted edges
          (minutes on foot). "Find route" uses Dijkstra: the quickest route.

Click one card for FROM and another for TO. "BFS order" / "DFS order"
number the cards in the order each search visits them. Some routes are
key connections that prove a clue. The panel on the right also has the
photo carousel: a circular linked list, so "Next" never runs out.
"""

import pygame

from screens.base_screen import Screen
from support import theme
from support.button import Button

POLAROID_WIDTH = 104
POLAROID_HEIGHT = 120
ROOM_WIDTH = 150
ROOM_HEIGHT = 56
STRING_RED = (168, 34, 40)
CORRIDOR = (74, 54, 40)


class EvidenceBoardScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        self.people_tab = Button("People", (916, 76, 156, 40), size=19)
        self.map_tab = Button("Map", (1084, 76, 156, 40), "quiet", 19)
        self.bfs = Button("BFS order", (916, 238, 156, 40), "quiet", 18)
        self.dfs = Button("DFS order", (1084, 238, 156, 40), "quiet", 18)
        self.find = Button("Find route", (916, 288, 324, 44), size=20)
        self.next_photo = Button("Next >", (1110, 540, 130, 40), "quiet", 18)
        self.back = Button("Back to the hub", (916, 646, 324, 46), "quiet", 20)
        case = app.investigation.case
        self.board = case.people
        if self.board is None:
            self.board = case.museum
        self.clear_choice()

    def clear_choice(self):
        self.start = None           # name of the FROM card
        self.goal = None            # name of the TO card
        self.order = None           # names in visit order, after BFS/DFS
        self.route = None           # PathResult, after Find route
        self.result = "Click a card for FROM, then another for TO."

    # ----- input -----

    def handle_event(self, event):
        case = self.app.investigation.case
        if self.back.is_clicked(event):
            self.app.go_back()
        elif self.people_tab.is_clicked(event):
            self.switch(case.people)
        elif self.map_tab.is_clicked(event):
            self.switch(case.museum)
        elif self.next_photo.is_clicked(event):
            self.app.investigation.inventory.photos.rotate()
        elif self.board is None:
            return
        elif self.bfs.is_clicked(event):
            self.show_order(True)
        elif self.dfs.is_clicked(event):
            self.show_order(False)
        elif self.find.is_clicked(event):
            self.find_route()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            spot = self.spot_at(event.pos)
            if spot is not None:
                self.choose(spot.name)

    def switch(self, board):
        if board is not None and board is not self.board:
            self.board = board
            self.clear_choice()

    def choose(self, name):
        """First click picks FROM, the second picks TO, a third starts again."""
        if self.start is None or self.goal is not None:
            self.clear_choice()
            self.start = name
            self.result = "Now click a second card for TO, or show the BFS / DFS order."
        elif name == self.start:
            self.clear_choice()
        else:
            self.goal = name
            self.route = None
            self.result = "Press Find route."

    def show_order(self, breadth_first):
        graph = self.board.graph
        graph.counter.reset()
        self.route = None
        if breadth_first:
            self.order = graph.bfs(self.start)
            how = "Breadth-first search uses a queue: nearest cards first."
        else:
            self.order = graph.dfs(self.start)
            how = "Depth-first search goes as deep as it can, then backs up (recursion)."
        self.result = f"{how} Visited {self.order.size} in {graph.counter.total()} steps."

    def find_route(self):
        investigation = self.app.investigation
        graph = self.board.graph
        graph.counter.reset()
        connections_before = investigation.connections_found.size
        self.order = None
        self.route = investigation.trace_route(self.board, self.start, self.goal)
        if not self.route.found():
            self.result = "There is no route between those two."
            return
        names = ""
        for name in self.route.path:
            if names != "":
                names += " -> "
            names += name
        if self.board.kind == "map":
            self.result = (f"Quickest route (Dijkstra): {names}. "
                           f"{self.route.distance} min on foot, {graph.counter.total()} steps.")
        else:
            self.result = (f"Fewest links (BFS): {names}. "
                           f"{self.route.distance} link(s), {graph.counter.total()} steps.")
        if investigation.connections_found.size > connections_before:
            self.result += " KEY CONNECTION: noted in your notebook."
        for evidence in investigation.just_found:
            self.app.notify("New evidence: " + evidence.name)

    def spot_at(self, point):
        if self.board is None:
            return None
        for spot in self.board.spots:
            if self.spot_rect(spot).collidepoint(point):
                return spot
        return None

    def spot_rect(self, spot):
        if self.board.kind == "map":
            rect = pygame.Rect(0, 0, ROOM_WIDTH, ROOM_HEIGHT)
        else:
            rect = pygame.Rect(0, 0, POLAROID_WIDTH, POLAROID_HEIGHT)
        rect.center = (spot.x, spot.y)
        return rect

    # ----- drawing -----

    def draw(self, surface):
        theme.draw_background(surface, "backgrounds/evidence_board.png", (118, 88, 58))
        if self.board is not None:
            self.draw_links(surface)
            for spot in self.board.spots:
                self.draw_spot(surface, spot)
            self.draw_link_labels(surface)
            self.draw_order_numbers(surface)
        self.draw_panel(surface)

    def on_route(self, first, second):
        """True if first-second is one step of the route found."""
        if self.route is None:
            return False
        path = self.route.path
        for i in range(path.size - 1):
            here = path.get(i)
            there = path.get(i + 1)
            if (here == first and there == second) or (here == second and there == first):
                return True
        return False

    def draw_links(self, surface):
        for link in self.board.links:
            one = self.board.spot_by_name.get(link.first)
            two = self.board.spot_by_name.get(link.second)
            if self.board.kind == "map":
                pygame.draw.line(surface, CORRIDOR, (one.x, one.y), (two.x, two.y), 10)
            else:
                pygame.draw.line(surface, STRING_RED, (one.x, one.y), (two.x, two.y), 3)
            if self.on_route(link.first, link.second):
                pygame.draw.line(surface, theme.OLD_GOLD, (one.x, one.y), (two.x, two.y), 8)

    def draw_link_labels(self, surface):
        for link in self.board.links:
            if link.label == "":
                continue
            one = self.board.spot_by_name.get(link.first)
            two = self.board.spot_by_name.get(link.second)
            middle = ((one.x + two.x) // 2, (one.y + two.y) // 2)
            image = theme.font(12, "sans", True).render(link.label, True, theme.INK)
            tag = image.get_rect(center=middle).inflate(10, 6)
            pygame.draw.rect(surface, theme.PAPER, tag, border_radius=3)
            pygame.draw.rect(surface, theme.FADED_INK, tag, width=1, border_radius=3)
            surface.blit(image, image.get_rect(center=tag.center))

    def draw_spot(self, surface, spot):
        rect = self.spot_rect(spot)
        theme.draw_shadow(surface, rect, 4, 120, 4)
        if self.board.kind == "map":
            pygame.draw.rect(surface, theme.PAPER, rect, border_radius=4)
            pygame.draw.rect(surface, theme.OLD_GOLD, rect, width=2, border_radius=4)
            draw_centered_lines(surface, spot.name, 16, rect.center, rect.width - 10)
        else:
            pygame.draw.rect(surface, (238, 232, 218), rect)
            photo = pygame.Rect(rect.left + 8, rect.top + 8, rect.width - 16, 74)
            theme.draw_portrait(surface, photo, "", spot.name)
            draw_centered_lines(surface, spot.name, 12, (rect.centerx, rect.top + 101), rect.width - 8)
            pygame.draw.circle(surface, theme.BLOOD_RED, (rect.centerx, rect.top + 4), 6)
            if spot.suspect_id is not None:
                tag = pygame.Rect(rect.left + 8, rect.top + 66, 54, 16)
                pygame.draw.rect(surface, theme.BLOOD_RED, tag)
                theme.draw_text(surface, "SUSPECT", 10, theme.CREAM, (tag.centerx, tag.top + 2), "sans", True, "center")
        if spot.name == self.start:
            pygame.draw.rect(surface, theme.BLOOD_RED, rect.inflate(8, 8), width=4, border_radius=6)
            theme.draw_text(surface, "FROM", 13, theme.CREAM, (rect.left, rect.top - 22), "sans", True)
        if spot.name == self.goal:
            pygame.draw.rect(surface, theme.OLD_GOLD, rect.inflate(8, 8), width=4, border_radius=6)
            theme.draw_text(surface, "TO", 13, theme.CREAM, (rect.left, rect.top - 22), "sans", True)

    def draw_order_numbers(self, surface):
        if self.order is None:
            return
        for number in range(self.order.size):
            spot = self.board.spot_by_name.get(self.order.get(number))
            rect = self.spot_rect(spot)
            pygame.draw.circle(surface, theme.MIDNIGHT, rect.topright, 15)
            pygame.draw.circle(surface, theme.OLD_GOLD, rect.topright, 15, 2)
            theme.draw_text(surface, str(number + 1), 15, theme.OLD_GOLD,
                            (rect.right, rect.top - 10), "sans", True, "center")

    def draw_panel(self, surface):
        panel = pygame.Rect(900, 24, 356, 672)
        theme.draw_panel(surface, panel)
        theme.draw_text(surface, "EVIDENCE BOARD", 24, theme.OLD_GOLD, (916, 36), bold=True)
        case = self.app.investigation.case
        self.people_tab.enabled = case.people is not None
        self.map_tab.enabled = case.museum is not None
        showing_map = self.board is not None and self.board.kind == "map"
        self.people_tab.style = "quiet" if showing_map else "normal"
        self.map_tab.style = "normal" if showing_map else "quiet"
        self.people_tab.draw(surface)
        self.map_tab.draw(surface)
        if self.board is None:
            theme.draw_wrapped(surface, "This case has no evidence board.", 17, theme.CREAM,
                               pygame.Rect(916, 136, 324, 60), "sans")
        else:
            if showing_map:
                about = "Corridors are labelled in minutes on foot (a weighted graph)."
            else:
                about = "Red string links people who know each other. Every link counts 1."
            theme.draw_wrapped(surface, about, 14, theme.MUTED, pygame.Rect(916, 128, 324, 40), "sans")
            theme.draw_text(surface, "FROM:  " + name_or_dash(self.start), 17, theme.CREAM, (916, 176), "sans", True)
            theme.draw_text(surface, "TO:  " + name_or_dash(self.goal), 17, theme.CREAM, (916, 202), "sans", True)
            self.bfs.enabled = self.start is not None
            self.dfs.enabled = self.start is not None
            self.find.enabled = self.start is not None and self.goal is not None
            self.bfs.draw(surface)
            self.dfs.draw(surface)
            self.find.draw(surface)
            theme.draw_wrapped(surface, self.result, 16, theme.CREAM, pygame.Rect(916, 344, 324, 140), "sans")
        self.draw_carousel(surface)
        self.back.draw(surface)

    def draw_carousel(self, surface):
        photos = self.app.investigation.inventory.photos
        theme.draw_text(surface, "PHOTO CAROUSEL  (circular list)", 14, theme.OLD_GOLD, (916, 494), "sans", True)
        self.next_photo.enabled = photos.size > 1
        self.next_photo.draw(surface)
        if photos.head is None:
            theme.draw_text(surface, "No photos found yet.", 16, theme.MUTED, (916, 524), "sans")
            return
        evidence = photos.current()
        theme.draw_clue_picture(surface, pygame.Rect(916, 520, 180, 100), evidence)
        theme.draw_wrapped(surface, evidence.name, 15, theme.CREAM, pygame.Rect(916, 624, 324, 20), "sans", True)
        theme.draw_text(surface, f"{photos.size} in the loop", 14, theme.MUTED, (1110, 590), "sans")


def name_or_dash(name):
    if name is None:
        return "-"
    return name


def draw_centered_lines(surface, text, size, center, width):
    """Draw text centred on a point, wrapped onto lines no wider than `width`."""
    the_font = theme.font(size, "sans", True)
    lines = theme.wrap_text(text, the_font, width)
    height = the_font.get_height()
    y = center[1] - lines.size * height // 2
    for line in lines:
        theme.draw_text(surface, line, size, theme.INK, (center[0], y), "sans", True, "center")
        y += height
