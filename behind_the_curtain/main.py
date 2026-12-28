"""
main.py - Start the game:   python main.py

GameApp holds what every screen shares (the window, the case list and the
investigation in progress) and every way of moving between screens. The
navigation methods below are the whole route through the game:

  main menu -> case select -> briefing -> hub -> one of the tools
  (suspects, search lab, timeline wall, interrogation, evidence board,
  lead desk, notebook) or the accusation -> result
  main menu -> how to play
  main menu -> DSA test console

Screens never import each other; they call these methods instead.
The game saves itself to save.json (see game/save.py) whenever something
changes, and picks up where you left off next time.
"""

import os

import pygame

from game.case_manager import CaseManager
from game.investigation import Investigation
from game.save import save_game, load_game, rebuild_investigation, SaveError
from support import audio, theme
from support.scene_manager import SceneManager
from screens.main_menu import MainMenuScreen
from screens.case_select import CaseSelectScreen
from screens.briefing import BriefingScreen
from screens.hub import HubScreen
from screens.suspects_panel import SuspectsScreen
from screens.search_lab import SearchLabScreen
from screens.timeline_wall import TimelineWallScreen
from screens.interrogation_screen import InterrogationScreen
from screens.evidence_board import EvidenceBoardScreen
from screens.lead_desk import LeadDeskScreen
from screens.notebook import NotebookScreen
from screens.accusation_screen import AccusationScreen
from screens.result import ResultScreen
from screens.test_console import TestConsoleScreen
from screens.how_to_play import HowToPlayScreen

GAME_FOLDER = os.path.dirname(os.path.abspath(__file__))
CASES_FOLDER = os.path.join(GAME_FOLDER, "cases")
SAVE_FILE = os.path.join(GAME_FOLDER, "save.json")


class GameApp:
    def __init__(self, save_file=SAVE_FILE):
        pygame.init()
        pygame.display.set_caption("Behind the Curtain: Case Files")
        self.window = pygame.display.set_mode((theme.WIDTH, theme.HEIGHT))
        self.clock = pygame.time.Clock()
        self.scenes = SceneManager()
        self.cases = CaseManager(CASES_FOLDER)
        self.entry = None               # the CaseEntry being played
        self.investigation = None       # the Investigation in progress
        self.running = True
        self.save_file = save_file
        for message in self.cases.errors:
            print("Problem with a case file:", message)
        self.load_save()
        self.saved_moves = self.moves_made()
        audio.start()

    # ----- the main loop -----

    def run(self):
        self.open_main_menu()
        while self.running:
            seconds = self.clock.tick(theme.FPS) / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                else:
                    self.scenes.handle_event(event)
            self.scenes.update(seconds)
            self.scenes.draw(self.window)
            pygame.display.flip()
            self.autosave()
        self.save()
        pygame.quit()

    # ----- saving -----

    def load_save(self):
        """Read save.json: case progress, the sound setting, and the case in
        progress, rebuilt by replaying its journal."""
        try:
            saved = load_game(self.save_file, self.cases)
        except SaveError as error:
            print("Could not read the save file:", error)
            return
        if saved is None:
            return                      # first run: nothing saved yet
        audio.set_enabled(saved.sound_on)
        entry = self.cases.find(saved.open_case_id)
        if entry is None or not entry.unlocked:
            return
        try:
            self.investigation = rebuild_investigation(entry.case, saved.journal)
            self.entry = entry
        except (SaveError, ValueError, TypeError, AttributeError, KeyError, IndexError) as error:
            print("Could not restore the case in progress:", error)
            self.investigation = None

    def autosave(self):
        """Called every frame: save if the player did something new."""
        if self.moves_made() != self.saved_moves:
            self.save()

    def save(self):
        try:
            save_game(self.save_file, self.cases, self.investigation, audio.is_enabled())
        except OSError as error:
            print("Could not save the game:", error)
        self.saved_moves = self.moves_made()

    def moves_made(self):
        """How many actions the investigation's journal holds (-1 with no case)."""
        if self.investigation is None:
            return -1
        return self.investigation.journal.size

    # ----- shared state -----

    def has_open_case(self):
        """True while an investigation is started and not yet solved or failed."""
        return self.investigation is not None and not self.investigation.is_over()

    def notify(self, text):
        self.scenes.notify(text)

    def announce_new_evidence(self):
        """A message for every clue the last action found, and a chime."""
        found = self.investigation.just_found
        for evidence in found:
            self.notify("New evidence: " + evidence.name)
        if found.size > 0:
            audio.play("clue")

    def toggle_sound(self):
        audio.set_enabled(not audio.is_enabled())
        self.save()

    def quit(self):
        self.running = False

    # ----- navigation -----

    def open_main_menu(self):
        self.scenes.restart_at(MainMenuScreen(self))

    def open_case_select(self):
        self.scenes.show(CaseSelectScreen(self))

    def open_briefing(self, entry):
        self.scenes.show(BriefingScreen(self, entry, False))

    def reread_briefing(self):
        self.scenes.show(BriefingScreen(self, self.entry, True))

    def begin_investigation(self, entry):
        """Start a fresh investigation. The briefing makes way for the hub."""
        self.entry = entry
        self.investigation = Investigation(entry.case)
        self.save()
        self.scenes.replace(HubScreen(self))

    def continue_investigation(self):
        """Back to the hub of the case in progress (from the main menu)."""
        self.scenes.restart_at(MainMenuScreen(self))
        self.scenes.show(CaseSelectScreen(self))
        self.scenes.show(HubScreen(self))

    def restart_case(self):
        """Try the same case again after failing it."""
        self.investigation = Investigation(self.entry.case)
        self.save()
        self.continue_investigation()

    def open_suspects(self):
        self.scenes.show(SuspectsScreen(self))

    def open_search_lab(self):
        self.scenes.show(SearchLabScreen(self))

    def open_timeline_wall(self):
        self.scenes.show(TimelineWallScreen(self))

    def open_interrogation(self):
        self.scenes.show(InterrogationScreen(self))

    def open_evidence_board(self):
        self.scenes.show(EvidenceBoardScreen(self))

    def open_lead_desk(self):
        self.scenes.show(LeadDeskScreen(self))

    def open_notebook(self):
        self.scenes.show(NotebookScreen(self))

    def open_accusation(self):
        self.scenes.show(AccusationScreen(self))

    def open_result(self):
        self.scenes.replace(ResultScreen(self))

    def open_test_console(self):
        self.scenes.show(TestConsoleScreen(self))

    def open_how_to_play(self):
        self.scenes.show(HowToPlayScreen(self))

    def back_to_case_select(self):
        self.scenes.restart_at(MainMenuScreen(self))
        self.scenes.show(CaseSelectScreen(self))

    def go_back(self):
        self.scenes.back()


if __name__ == "__main__":
    GameApp().run()
