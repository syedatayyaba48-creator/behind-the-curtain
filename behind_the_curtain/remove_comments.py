"""Put this next to main.py and run:  python remove_comments.py"""
import pathlib, re, shutil

# (file, text to find, replacement) - regular expressions
S = r'(?:f?"(?:[^"\\\n]|\\.)*"\s*)+'          # one or more joined strings
CHANGES = [
    ("notebook.py", r'subtitle = "The trail:[^\n]*"', 'subtitle = ""'),
    ("notebook.py", r'subtitle = "Newest note[^\n]*"', 'subtitle = ""'),
    ("notebook.py", r'text = \("Each action is a node.*?Actions so far', 'text = (f"Actions so far'),
    ("notebook.py", r'torn notes on the stack', 'torn notes'),
    ("notebook.py", r'text = \("Torn-out notes.*?bottom\."\)', 'text = ""'),
    ("lead_desk.py", r'"Urgent leads wait[^"]*"\s*(?=f"Only)', ''),
    ("lead_desk.py", r'  -  max-heap \(priority queue\)', ''),
    ("lead_desk.py", r'"stored in an array:"', '""'),
    ("lead_desk.py", r'  -  queue \(first in, first out\)', ''),
    ("lead_desk.py", r'  -  circular queue with \{queue\.capacity\} slots', ''),
    ("lead_desk.py", r'theme\.draw_text\(surface, rule,', 'theme.draw_text(surface, "",'),
    ("interrogation_screen.py", r'"Each answer opens[^"]*"\s*"Going back uses a stack\."', '""'),
    ("interrogation_screen.py", r'Path on the stack: ', 'Path: '),
    ("evidence_board.py", r'how = "Breadth-first[^"]*"', 'how = ""'),
    ("evidence_board.py", r'how = "Depth-first[^"]*"', 'how = ""'),
    ("evidence_board.py", r'f"\{how\} Visited', 'f"{how}Visited'),
    ("evidence_board.py", r' \(a weighted graph\)', ''),
    ("evidence_board.py", r'Quickest route \(Dijkstra\)', 'Quickest route'),
    ("evidence_board.py", r'Fewest links \(BFS\)', 'Fewest links'),
    ("evidence_board.py", r'  \(circular list\)', ''),
    ("search_lab.py", r'"Binary search only works[^"]*"', '""'),
    ("search_lab.py", r'"Filed in number order[^"]*"\s*"tree rotates to stay short\."', '""'),
]

backed_up = set()
for name, old, new in CHANGES:
    path = pathlib.Path("screens") / name
    if path not in backed_up:
        backup = path.with_name(name + ".bak")
        if not backup.exists():
            shutil.copy(path, backup)
        backed_up.add(path)
    text, n = re.subn(old, lambda m: new, path.read_text(encoding="utf-8"), flags=re.S)
    path.write_text(text, encoding="utf-8")
    if n == 0:
        print("Not found (maybe already removed):", name, old)
print("Done.")
