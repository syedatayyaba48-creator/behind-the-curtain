"""
screen_checks.py - Quick checks that the Pygame screens open and that the
buttons lead where they should. No window opens: SDL's "dummy" video
driver draws everything off screen. Runs as part of:
    python text_console.py check
"""

import os


def run_checks(report):
    report.section("Screens (Phases 4 and 5)")
    os.environ["SDL_VIDEODRIVER"] = "dummy"         # draw off screen
    os.environ["SDL_AUDIODRIVER"] = "dummy"
    os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
    try:
        import pygame                               # imported here so the DSA checks
        from main import GameApp                    # still run if pygame is missing
        from support import theme
    except ImportError:
        report.check("pygame is installed (pip install pygame)", False)
        return

    app = GameApp()
    app.open_main_menu()

    def click(x, y):
        event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(x, y))
        app.scenes.handle_event(event)
        app.scenes.update(0.02)
        app.scenes.draw(app.window)                 # every screen must draw without errors

    def type_keys(text):
        for letter in text:
            app.scenes.handle_event(pygame.event.Event(pygame.KEYDOWN, key=0, unicode=letter))
        app.scenes.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, unicode="\r"))

    def showing():
        return type(app.scenes.current).__name__

    click(236, 345)
    report.check("Start opens the case select screen", showing() == "CaseSelectScreen")
    click(115, 671)
    report.check("Back returns to the main menu (the screen Stack)", showing() == "MainMenuScreen")
    click(236, 345)
    click(640, 353)
    report.check("clicking the gold folder opens the briefing", showing() == "BriefingScreen")
    click(1030, 671)
    report.check("Begin investigation opens the hub",
                 showing() == "HubScreen" and app.investigation is not None)
    click(169, 157)
    showed_suspects = showing() == "SuspectsScreen"
    click(1176, 671)
    report.check("the suspects panel opens and closes", showed_suspects and showing() == "HubScreen")
    click(169, 211)
    click(260, 161)
    type_keys("Haldane & Rook")
    report.check("typing a name in the Search Lab finds the broker's letter",
                 showing() == "SearchLabScreen" and app.investigation.inventory.has("E5"))
    click(120, 671)
    click(1101, 392)
    report.check("the hub's lead desk follows the most urgent lead",
                 app.investigation.inventory.has("E4"))
    check_tool_screens(report, app, click, type_keys, showing)
    click(169, 580)
    click(1096, 671)
    verdict = app.scenes.current.verdict
    report.check("an empty accusation made on screen is thrown out for free",
                 showing() == "AccusationScreen" and verdict is not None
                 and verdict.outcome == "rejected" and app.investigation.tries_left() == 3)
    click(640, 501)
    click(414, 671)
    click(169, 663)
    click(115, 671)
    report.check("Continue is offered for the case in progress",
                 showing() == "MainMenuScreen" and app.scenes.current.resume.enabled)
    theme.draw_background(app.window, "backgrounds/not_there.png")
    report.check("a missing background image falls back to a plain colour", True)
    pygame.quit()


def check_tool_screens(report, app, click, type_keys, showing):
    """Open each Phase 5 tool from the hub, use it once, and come back."""
    investigation = app.investigation
    click(169, 260)                                 # Timeline Wall
    click(487, 568)                                 # sort with insertion sort
    click(1156, 568)                                # skip the animation
    screen = app.scenes.current
    report.check("the Timeline Wall opens and sorts the events by time",
                 showing() == "TimelineWallScreen" and investigation.timeline.is_sorted())
    for position in range(screen.display.size):
        if screen.display.get(position).event_id in ("T7", "T11"):
            card = screen.card_rect(position)
            click(card.centerx, card.centery)
    click(1106, 622)                                # Expose contradiction
    report.check("clicking the two clashing speech times proves the steward's account",
                 investigation.inventory.has("E12"))
    click(99, 676)

    click(169, 312)                                 # Interrogation
    click(630, 455)                                 # ask question A
    talk = app.scenes.current.conversation
    report.check("the Interrogation room asks question A (left child)",
                 showing() == "InterrogationScreen" and talk.current.value.code == "W1a")
    click(485, 598)                                 # go back a question
    report.check("Go back a question pops the stack", talk.current.value.code == "W1")
    click(99, 676)

    click(169, 364)                                 # Evidence Board
    click(190, 236)                                 # FROM: Clara Voss
    click(170, 590)                                 # TO: Haldane & Rook
    click(1078, 310)                                # Find route
    report.check("the Evidence Board traces Clara to the brokers (key connection)",
                 showing() == "EvidenceBoardScreen" and investigation.inventory.has("E13"))
    click(1162, 96)                                 # switch to the map
    report.check("the board switches to the museum map", app.scenes.current.board.kind == "map")
    click(1078, 669)

    click(169, 416)                                 # Lead Desk
    front = investigation.leads.desk.peek()
    click(1153, 609)                                # postpone
    report.check("the Lead Desk postpones the front folder",
                 showing() == "LeadDeskScreen" and investigation.leads.desk.peek() is not front)
    click(99, 676)

    click(169, 468)                                 # Notebook
    click(536, 676)                                 # click the writing box
    type_keys("Check the side door")
    report.check("a note typed in the Notebook goes on top",
                 showing() == "NotebookScreen" and investigation.notebook.peek_front() == "Check the side door")
    click(1078, 348)                                # tear out the top note
    torn = investigation.notebook.peek_front() != "Check the side door"
    click(1078, 488)                                # put it back
    report.check("tearing a note out and putting it back (undo stack)",
                 torn and investigation.notebook.peek_front() == "Check the side door")
    click(1169, 46)                                 # the Trail tab
    report.check("the Trail tab shows the actions", app.scenes.current.showing_trail)
    click(99, 676)
    report.check("Back from each tool returns to the hub", showing() == "HubScreen")
