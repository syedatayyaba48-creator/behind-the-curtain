# Behind the Curtain: Case Files

A 2D detective puzzle game in Python 3 + Pygame, built for a Data Structures
and Algorithms course. Every data structure and algorithm is written by hand
in `dsa/` and has a job in the game.

## Install

```
pip install -r requirements.txt
```

(On Windows you can use `py -m pip install -r requirements.txt`.)

## Run

| Command | What it does |
|---|---|
| `python main.py` | play the game (1280 x 720 window) |
| `python text_game.py` | play the same cases in the terminal (records, leads, notebook and accusation; the Phase 5 tools are in the window version only) |
| `python text_console.py` | the text DSA test console: menus for every structure and algorithm |
| `python text_console.py check` | every self-check: DSA library, game logic, screens and the rules scan |

Run them from this folder (the one that contains `dsa/`).

## Folders

| Folder | What is inside |
|---|---|
| `dsa/` | the hand-written DSA library (no Pygame, no built-in containers) |
| `game/` | the game rules: loading cases, suspects, evidence, investigation, accusations, timeline wall, interrogation, evidence board |
| `screens/` | one Pygame screen per file, all built on `Screen` in `base_screen.py` |
| `support/` | theme (colours, fonts, images), `Button`, `TextBox`, the scene manager |
| `console/` | the text test console's menus and all the self-checks |
| `cases/` | one JSON file per case; drop in a new file to add a case |
| `assets/` | background art and (optional) portraits and evidence photos |

## Where each structure is used

| Structure / algorithm | In the game |
|---|---|
| Array | evidence inventory, suspect list, timeline cards |
| Singly linked list | the trail of actions (Notebook > Trail) |
| Doubly linked list | Back / Next in the hub's clue viewer |
| Circular linked list | the photo carousel on the Evidence Board |
| Stack | screen history (Back), accusation undo, dialogue Go back, torn-out notes |
| Queue | routine leads, messages at the top of the window, BFS |
| Circular queue | the 3-folder Lead Desk |
| Deque | the Notebook (add or tear out at both ends) |
| Heap / priority queue | urgent leads, Dijkstra |
| Hash table | suspects and evidence by ID, what you have found or heard |
| Binary tree | witness dialogue (A = left, B = right) |
| BST / AVL tree | the records computer's index (Search Lab) |
| Graph: BFS, DFS, Dijkstra | the Evidence Board: people network and museum map |
| Linear / binary search | the Search Lab |
| Six sorts | the Timeline Wall (watch each one sort the cards) |

## Adding a case

Copy `cases/case_01_nightingale.json`, give it a new `id` and `number`, and
change the story. The loader explains any mistake (a missing field, an ID
that does not exist, or a case that cannot be solved).

These sections are optional, so a case can leave any of them out:

| Section | Each item |
|---|---|
| `timeline` | `id`, `time` ("21:45"), `text`, optional `source` and `unlocked_by` (a clue ID) |
| `contradictions` | `events` (two event IDs), optional `reveals` (a clue ID) and `note` |
| `witnesses` | `id`, `name`, `role`, `photo`, `dialogue`: a `line`, with answers `a` and `b` that each have an `ask` and a `line` (and their own `a`/`b`) |
| `people` + `relationships` | people: `name`, `x`, `y`, optional `suspect`; links: `from`, `to`, `label` |
| `rooms` + `corridors` | rooms: `name`, `x`, `y`; corridors: `from`, `to`, `minutes` |
| `key_connections` | `board` ("people" or "map"), `from`, `to`, optional `reveals` and `note` |
