"""
main.py - Start the game:   python main.py

GameApp holds what every screen shares (the window, the case list and the
investigation in progress) and every way of moving between screens. The
navigation methods below are the whole route through the game:

  main menu -> case select -> briefing -> hub -> one of the tools
  (suspects, search lab, timeline wall, interrogation, evidence board,
  lead desk, notebook) or the accusation -> result

Screens never import each other; they call these methods instead.
"""

import os

import pygame

from game.case_manager import CaseManager
from game.investigation import Investigation
from support import theme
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

CASES_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cases")


class GameApp:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Behind the Curtain: Case Files")
        self.window = pygame.display.set_mode((theme.WIDTH, theme.HEIGHT))
        self.clock = pygame.time.Clock()
        self.scenes = SceneManager()
        self.cases = CaseManager(CASES_FOLDER)
        self.entry = None               # the CaseEntry being played
        self.investigation = None       # the Investigation in progress
        self.running = True
        for message in self.cases.errors:
            print("Problem with a case file:", message)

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
        pygame.quit()

    # ----- shared state -----

    def has_open_case(self):
        """True while an investigation is started and not yet solved or failed."""
        return self.investigation is not None and not self.investigation.is_over()

    def notify(self, text):
        self.scenes.notify(text)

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
        self.scenes.replace(HubScreen(self))

    def continue_investigation(self):
        """Back to the hub of the case in progress (from the main menu)."""
        self.scenes.restart_at(MainMenuScreen(self))
        self.scenes.show(CaseSelectScreen(self))
        self.scenes.show(HubScreen(self))

    def restart_case(self):
        """Try the same case again after failing it."""
        self.investigation = Investigation(self.entry.case)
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

    def back_to_case_select(self):
        self.scenes.restart_at(MainMenuScreen(self))
        self.scenes.show(CaseSelectScreen(self))

    def go_back(self):
        self.scenes.back()


if __name__ == "__main__":
    GameApp().run()
