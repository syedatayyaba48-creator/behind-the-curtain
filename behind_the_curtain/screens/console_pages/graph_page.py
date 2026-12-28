"""
graph_page.py - Test Console: a weighted graph (a small town map).

Click one place for FROM and another for TO, then:
    BFS order       visit places nearest-first, using a queue
    DFS order       go as deep as possible first, then back up (recursion)
    Fewest stops    BFS again: the route with the fewest roads
    Quickest route  Dijkstra: the route with the smallest total minutes
The two routes are not always the same: from Station to Library the fewest
stops (3 roads, over the slow Market-Theatre road) take 20 minutes, but the
quickest route (4 roads, through the Museum and the Docks) takes 12.
"""

import pygame

from game.board import Board, Spot, Link
from screens.console_pages.controls import op_button, clicked_label, draw_all
from visuals.structure_view import draw_graph

PLACES = (("Station", 340, 200), ("Market", 560, 150), ("Museum", 780, 240), ("Theatre", 1010, 160),
          ("Park", 420, 380), ("Hotel", 660, 360), ("Docks", 900, 380), ("Library", 1170, 300),
          ("Bank", 560, 470))
ROADS = (("Station", "Market", 4), ("Market", "Museum", 3), ("Market", "Theatre", 12),
         ("Museum", "Theatre", 5), ("Station", "Park", 3), ("Park", "Hotel", 4), ("Market", "Hotel", 6),
         ("Hotel", "Docks", 3), ("Museum", "Docks", 2), ("Theatre", "Library", 4),
         ("Docks", "Library", 3), ("Hotel", "Bank", 2), ("Park", "Bank", 5))


def make_town():
    town = Board("map")
    for name, x, y in PLACES:
        town.add_spot(Spot(name, x, y))
    for first, second, minutes in ROADS:
        town.add_link(Link(first, second, f"{minutes} min", minutes))
    return town


class GraphPage:
    title = "Graph"
    about = ("Places joined by roads with travel times. BFS, DFS and Dijkstra explore "
             "it in different orders.")

    def __init__(self, console):
        self.console = console
        self.town = make_town()
        labels = ("BFS order", "DFS order", "Fewest stops", "Quickest route", "Clear choice")
        self.buttons = []
        for slot in range(len(labels)):
            self.buttons.append(op_button(labels[slot], slot))
        self.start = "Station"
        self.goal = "Library"
        self.order = None
        self.path = None

    def handle_event(self, event):
        label = clicked_label(self.buttons, event)
        if label != "":
            self.run(label)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for spot in self.town.spots:
                if (event.pos[0] - spot.x) ** 2 + (event.pos[1] - spot.y) ** 2 <= 28 ** 2:
                    self.choose(spot.name)

    def choose(self, name):
        """First click picks FROM, the second TO, a third starts again."""
        self.order = None
        self.path = None
        if self.start is None or self.goal is not None:
            self.start = name
            self.goal = None
            self.console.say(f"FROM {name}. Click another place for TO, or show the BFS or DFS order.")
        elif name != self.start:
            self.goal = name
            self.console.say(f"FROM {self.start} TO {name}. Find the fewest stops or the quickest route.")

    def run(self, label):
        graph = self.town.graph
        if label == "Clear choice":
            self.start = None
            self.goal = None
            self.order = None
            self.path = None
            self.console.say("Click a place for FROM.")
            return
        if self.start is None or (label in ("Fewest stops", "Quickest route") and self.goal is None):
            self.console.say("Click a place for FROM (and another for TO) first.")
            return
        graph.counter.reset()
        self.order = None
        self.path = None
        if label == "BFS order":
            self.order = graph.bfs(self.start)
            message = "BFS uses a queue: places one road away first, then two roads, and so on."
        elif label == "DFS order":
            self.order = graph.dfs(self.start)
            message = "DFS follows one road as far as it can, then backs up to try the next."
        else:
            if label == "Fewest stops":
                result = graph.bfs_path(self.start, self.goal)
                total = minutes_along(self.town, result.path)
                message = f"Fewest stops: {result.path.size - 1} roads, {total} minutes."
            else:
                result = graph.shortest_path(self.start, self.goal)
                message = f"Quickest (Dijkstra): {result.distance} minutes over {result.path.size - 1} roads."
            self.path = result.path
        self.console.say(message)
        self.console.show_cost(graph.counter)

    def update(self, seconds):
        pass

    def draw(self, surface):
        draw_graph(surface, self.town, self.start, self.goal, self.order, self.path)
        draw_all(surface, self.buttons, ())


def minutes_along(town, path):
    """Add up the minutes of each road along a path."""
    total = 0
    for i in range(path.size - 1):
        for link in town.links:
            if (link.first == path.get(i) and link.second == path.get(i + 1)) or \
                    (link.second == path.get(i) and link.first == path.get(i + 1)):
                total += link.weight
    return total
