"""
how_to_play.py - The rules of the game on four pages of a case file:
  1 your goal   2 the investigation tools   3 accusing   4 hints, score and saving
Previous and Next turn the pages, and Back returns to the main menu.

The rules come from game/accusation.py, game/scoring.py, game/hints.py and
game/save.py. The points are the constants from scoring.py and the tries come
from the accusation rules, so those numbers stay right if the rules change.
"""

import pygame

from game.accusation import AccusationRules
from game.scoring import START_POINTS, TRY_PENALTY, HINT_PENALTY, ACTION_PENALTY
from screens.base_screen import Screen
from support import theme
from support.button import Button

LABEL_WIDTH = 214           # the bold labels on the left; the text starts after them


def tries_for(suspects):
    """How many tries a case with this many suspects gives (see accusation.py)."""
    return AccusationRules(suspects).tries_left


# Each page is (title, opening line, rows of (label, text), box label, box text).

GOAL = (
    "Your goal",
    "Every case is a theft, and one of the suspects is the thief. Find out who did it and prove it.",
    (("1. Pick a case", "Open a gold folder on the case select screen. A grey folder opens once "
                        "you solve the case before it."),
     ("2. Read the briefing", "It tells the story of the crime and introduces the suspects."),
     ("3. Gather clues", "Use the investigation tools in the hub. The next page explains each one."),
     ("4. Accuse", "Press Accuse in the hub. Name one suspect and attach one clue for each slot below.")),
    "THE THREE SLOTS",
    "Motive: why they did it\nMeans: how they could do it\nOpportunity: when and where they had the chance")

TOOLS = (
    "Investigation tools",
    "Open each tool from the hub. A new clue is announced at the top of the screen and added to "
    "your evidence.",
    (("Suspects", "Read each suspect's file. Cleared suspects are stamped CLEARED."),
     ("Search Lab", "Search the records by name, or look up a record by its number."),
     ("Timeline Wall", "Sort the events by time, then expose two that clash."),
     ("Interrogation", "Question the witnesses. Each answer can lead to new questions."),
     ("Evidence Board", "Trace routes between people, or between rooms on the map."),
     ("Lead Desk", "Follow leads, most urgent first, or postpone the front folder."),
     ("Notebook", "Your notes and hints, and a trail of everything you did.")),
    "WHERE CLUES COME FROM",
    "A record, a lead, a witness's answer, a contradiction on the Timeline Wall or a route on the "
    "Evidence Board can each prove a clue.")

ACCUSING = (
    "Accusing",
    "In the accusation screen, pick a suspect and put one clue in each slot. Undo steps back one "
    "change, and Clear empties everything.",
    (("Tries", f"The number of suspects minus two (at least one): {tries_for(5)} tries with "
               f"5 suspects, {tries_for(6)} with 6."),
     ("Thrown out", "No try lost. This happens when no suspect is picked, a slot is empty, a clue "
                    "has not been found yet, or the suspect was already cleared."),
     ("Cleared", "Costs a try. The suspect is innocent: you are told why, and they cannot be "
                 "accused again."),
     ("Not proven", "Costs a try. The right suspect, but a clue does not hold up. You see which "
                    "slots failed, and the suspect is not cleared."),
     ("Solved", "The right suspect, and all three clues hold up.")),
    "OUT OF TRIES",
    "When your last try is spent, the case fails. Try again starts a fresh investigation of the "
    "same case.")

SCORING = (
    "Hints, score and saving",
    f"A solved case is scored out of {START_POINTS} and given a rank.",
    (("Hints", f"The Hint button in the hub costs {HINT_PENALTY} points. The first hint about a "
               f"clue names the tool to use; ask again for the exact steps. Hints also go in your "
               f"notebook."),
     ("Score", f"Start at {START_POINTS}. Each wrong accusation costs {TRY_PENALTY}, each hint "
               f"{HINT_PENALTY}, and each action over the case's par {ACTION_PENALTY}. The score "
               f"never goes below 0."),
     ("Actions", "Par is the number of actions a careful detective needs. Searches, record "
                 "look-ups, leads followed, sorts, contradictions tried, questions, routes and "
                 "accusations all count; a thrown-out accusation does not."),
     # the rank edges are the ones in rank_for() in game/scoring.py
     ("Ranks", "S for 900 or more, A for 750 or more, B for 550 or more, C below that. Each case "
               "keeps your best score."),
     ("Saving", "The game saves itself after every move, so Continue on the main menu returns to "
                "the case in progress. Solved cases, best scores and the sound setting are kept too.")),
    "START OVER",
    "Delete save.json (next to main.py) to start again from scratch.")

PAGES = (GOAL, TOOLS, ACCUSING, SCORING)


class HowToPlayScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        self.sheet = pygame.Rect(130, 24, 1020, 608)
        self.back = Button("Back", (130, 646, 170, 50), "quiet")
        self.previous = Button("< Previous", (410, 646, 170, 50), "quiet")
        self.next = Button("Next >", (700, 646, 170, 50))
        self.bottom = 0             # y just below the last thing drawn on the sheet
        self.turn_to(0)

    def turn_to(self, page):
        """Show page `page` (0 is the first). There is no page before the
        first or after the last, so those buttons are switched off there."""
        self.page = page
        self.previous.enabled = page > 0
        self.next.enabled = page < len(PAGES) - 1

    def handle_event(self, event):
        if self.back.is_clicked(event):
            self.app.go_back()
        elif self.previous.is_clicked(event):
            self.turn_to(self.page - 1)
        elif self.next.is_clicked(event):
            self.turn_to(self.page + 1)

    def draw(self, surface):
        theme.draw_background(surface, "backgrounds/desk.png", theme.DARK_WOOD)
        sheet = self.sheet
        theme.draw_paper(surface, sheet)
        title, opening, rows, box_label, box_text = PAGES[self.page]
        left = sheet.left + 40
        width = sheet.width - 80
        theme.draw_text(surface, "HOW TO PLAY", 15, theme.FADED_INK, (left, sheet.top + 24), "sans", True)
        theme.draw_text(surface, title, 36, theme.INK, (left, sheet.top + 44), bold=True)
        pygame.draw.line(surface, theme.OLD_GOLD, (left, sheet.top + 98), (sheet.right - 40, sheet.top + 98), 2)
        y = theme.draw_wrapped(surface, opening, 19, theme.INK,
                               pygame.Rect(left, sheet.top + 112, width, 56)) + 14
        for label, text in rows:
            theme.draw_text(surface, label, 19, theme.INK, (left, y), bold=True)
            y = theme.draw_wrapped(surface, text, 18, theme.INK,
                                   pygame.Rect(left + LABEL_WIDTH, y + 1, width - LABEL_WIDTH, 100)) + 12
        self.bottom = self.draw_box(surface, left, y + 6, width, box_label, box_text)
        for button in (self.back, self.previous, self.next):
            button.draw(surface)
        theme.draw_text(surface, f"{self.page + 1} / {len(PAGES)}", 24, theme.CREAM, (640, 657),
                        bold=True, align="center")

    def draw_box(self, surface, left, top, width, label, text):
        """A shaded note with a red edge, like the briefing's objective.
        Returns the y just below it."""
        lines = theme.wrap_text(text, theme.font(18), width - 40)
        box = pygame.Rect(left, top, width, 44 + lines.size * (theme.font(18).get_height() + 3))
        pygame.draw.rect(surface, theme.PAPER_SHADE, box, border_radius=4)
        pygame.draw.rect(surface, theme.BLOOD_RED, (box.left, box.top, 8, box.height))
        theme.draw_text(surface, label, 15, theme.BLOOD_RED, (box.left + 22, box.top + 10), "sans", True)
        theme.draw_wrapped(surface, text, 18, theme.INK,
                           pygame.Rect(box.left + 22, box.top + 34, width - 40, box.height))
        return box.bottom
