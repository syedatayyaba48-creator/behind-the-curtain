"""
board.py - The evidence board: two graphs from the case file.

  people  the suspect relationship network (every link counts 1)
  map     the museum map (each corridor's weight is minutes on foot)

Spot           a vertex's place on the board (for drawing)
Link           an edge's two ends and its label (for drawing the string)
Board          one graph plus where to draw it
KeyConnection  two vertices; finding a route between them proves a clue
               or adds a note (e.g. Clara Voss -> Haldane & Rook)
"""

from dsa.array import Array
from dsa.graph import Graph
from dsa.hash_table import HashTable


class Spot:
    def __init__(self, name, x, y):
        self.name = name
        self.x = x
        self.y = y
        self.suspect_id = None      # people board: the suspect this person is, if any


class Link:
    def __init__(self, first, second, label, weight):
        self.first = first
        self.second = second
        self.label = label          # e.g. "sisters" or "2 min"
        self.weight = weight


class Board:
    def __init__(self, kind):
        self.kind = kind            # "people" or "map"
        self.graph = Graph()
        self.spots = Array()
        self.spot_by_name = HashTable()
        self.links = Array()

    def add_spot(self, spot):
        self.spots.append(spot)
        self.spot_by_name.put(spot.name, spot)
        self.graph.add_vertex(spot.name)

    def add_link(self, link):
        self.links.append(link)
        self.graph.add_edge(link.first, link.second, link.weight)

    def has(self, name):
        return self.spot_by_name.contains(name)

    def route(self, start, goal):
        """People: the route with the fewest links (BFS).
        Map: the quickest route in minutes (Dijkstra)."""
        if self.kind == "map":
            return self.graph.shortest_path(start, goal)
        return self.graph.bfs_path(start, goal)


class KeyConnection:
    def __init__(self, board_kind, first, second):
        self.board_kind = board_kind
        self.first = first
        self.second = second
        self.reveals = None
        self.note = ""

    def matches(self, board_kind, one, other):
        return board_kind == self.board_kind and (
            (one == self.first and other == self.second)
            or (one == self.second and other == self.first))

    def key(self):
        return self.board_kind + ":" + self.first + "+" + self.second
