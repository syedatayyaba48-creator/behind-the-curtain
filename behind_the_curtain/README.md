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
| `python main.py` | play the game (1280 x 720 window). The main menu's DSA Test Console shows every structure and algorithm at work |
| `python text_game.py` | play the same cases in the terminal (records, leads, notebook and accusation; the Phase 5 tools, hints, scores and saving are in the window version only) |
| `python text_console.py` | the text DSA test console: menus for every structure and algorithm |
| `python text_console.py check` | every self-check: DSA library, game logic, all three cases, hints, scoring, saving, screens and the rules scan |

Run them from this folder (the one that contains `dsa/`).

## Folders

| Folder | What is inside |
|---|---|
| `dsa/` | the hand-written DSA library (no Pygame, no built-in containers) |
| `game/` | the game rules: loading cases, suspects, evidence, investigation, accusations, timeline wall, interrogation, evidence board |
| `screens/` | one Pygame screen per file, all built on `Screen` in `base_screen.py` |
| `screens/console_pages/` | the pages of the DSA Test Console, one per structure family |
| `visuals/` | pictures and animations of the structures (sort bars, search boxes, trees, lists...) |
| `support/` | theme (colours, fonts, images), `Button`, `TextBox`, the scene manager, audio |
| `console/` | the text test console's menus and all the self-checks |
| `cases/` | one JSON file per case; drop in a new file to add a case |
| `assets/` | background art, sounds and music, and (optional) portraits and evidence photos |

## Playing

- New to the game? **How to Play** on the main menu explains the goal, the
  tools, accusing, hints, scoring and saving in four short pages.
- Three cases, each unlocked by solving the one before.
- Stuck? The hub's **Hint** button (-50 points) tells you what to do next.
  Ask again about the same thing for a more exact hint.
- A solved case shows the solution step by step, why every innocent person
  was cleared, and your score: 1000, minus 150 per try used, 50 per hint and
  5 per action over the case's par. Rank S is 900+, A 750+, B 550+, C below.
- The game saves itself to `save.json` (next to `main.py`) after every action:
  your progress, best ranks, the sound setting and the case in progress.
  Delete `save.json` to start from scratch.
- Sound on or off: the button at the bottom of the main menu.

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
| Six sorts | the Timeline Wall (watch each one sort the cards), and the case select order |
| Recursion | tree traversals, merge and quick sort, DFS, loading dialogue trees, following a hint's chain of locked clues |
| Queue (again) | the save file: the journal of your actions is replayed in order to rebuild a saved case |

## Adding a case

Copy `cases/case_01_nightingale.json`, give it a new `id` and `number`, and
change the story. The loader explains any mistake (a missing field, an ID
that does not exist, or a case that cannot be solved). Then run
`python text_console.py check`: it plays every case by following only the
hints, so it also tells you if a case cannot be solved that way.

Two optional settings at the top of a case file:

| Field | Meaning |
|---|---|
| `par_actions` | how many actions a careful detective needs (for the score; 25 if left out) |
| `day_starts_at` | for a story that runs past midnight, e.g. "12:00": earlier times count as the next day, so 00:10 sorts after 23:58 |

These sections are optional, so a case can leave any of them out:

| Section | Each item |
|---|---|
| `timeline` | `id`, `time` ("21:45"), `text`, optional `source` and `unlocked_by` (a clue ID) |
| `contradictions` | `events` (two event IDs), optional `reveals` (a clue ID) and `note` |
| `witnesses` | `id`, `name`, `role`, `photo`, `dialogue`: a `line`, with answers `a` and `b` that each have an `ask` and a `line` (and their own `a`/`b`) |
| `people` + `relationships` | people: `name`, `x`, `y`, optional `suspect`; links: `from`, `to`, `label` |
| `rooms` + `corridors` | rooms: `name`, `x`, `y`; corridors: `from`, `to`, `minutes` |
| `key_connections` | `board` ("people" or "map"), `from`, `to`, optional `reveals` and `note` |
