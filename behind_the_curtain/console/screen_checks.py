"""
screen_checks.py - Quick checks that the Pygame screens open and that the
buttons lead where they should. No window opens: SDL's "dummy" video
driver draws everything off screen. Runs as part of:
    python text_console.py check
"""

import os
import tempfile


def run_checks(report):
    report.section("Screens (Phases 4, 5 and 6, and How to Play)")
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

    save_file = os.path.join(tempfile.mkdtemp(), "save.json")    # never touch the real save
    app = GameApp(save_file=save_file)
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

    check_how_to_play(report, app, click, showing)
    click(236, 319)
    report.check("Start opens the case select screen", showing() == "CaseSelectScreen")
    click(115, 671)
    report.check("Back returns to the main menu (the screen Stack)", showing() == "MainMenuScreen")
    click(236, 319)
    click(640, 353)
    report.check("a grey (locked) folder does not open", showing() == "CaseSelectScreen")
    click(416, 353)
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
    check_phase_6_screens(report, app, click, type_keys, showing, save_file)
    pygame.quit()


def check_how_to_play(report, app, click, showing):
    """Open How to Play from the main menu, read all four pages, go back."""
    from game.scoring import rank_for
    from screens.how_to_play import SCORING

    click(236, 447)                                 # How to Play
    guide = app.scenes.current
    click(495, 671)                                 # < Previous: there is no page before the first
    report.check("How to Play opens from the main menu on page 1 of 4",
                 showing() == "HowToPlayScreen" and guide.page == 0)
    pages_seen = [guide.page]
    tallest = guide.bottom
    for turn in range(4):                           # the 4th click is on the last page
        click(785, 671)                             # Next >
        pages_seen.append(guide.page)
        tallest = max(tallest, guide.bottom)
    report.check("Next turns through all four pages and stops at the last",
                 pages_seen == [0, 1, 2, 3, 3] and not guide.next.enabled)
    report.check("every page fits on its sheet, above the buttons", tallest <= guide.sheet.bottom - 16)
    click(495, 671)                                 # < Previous
    report.check("Previous turns back a page", guide.page == 2)
    title, opening, rows, box_label, box_text = SCORING
    ranks = ""
    for label, text in rows:
        if label == "Ranks":
            ranks = text
    edges_match = True
    for edge in (900, 750, 550):                    # each must be where rank_for() changes rank
        if str(edge) not in ranks or rank_for(edge) == rank_for(edge - 1):
            edges_match = False
    report.check("the rank edges on page 4 match rank_for() in game/scoring.py", edges_match)
    click(215, 671)                                 # Back
    report.check("Back returns to the main menu", showing() == "MainMenuScreen")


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


def check_phase_6_screens(report, app, click, type_keys, showing, save_file):
    """Sound, the test console, hints, the score page and saving."""
    from game.case_manager import CaseManager
    from game.save import load_game, rebuild_investigation
    from game.scoring import score_investigation
    from main import GameApp, CASES_FOLDER
    from dsa.sorting import is_sorted
    from support import audio
    from console.game_checks import accuse

    click(236, 629)                                 # Sound: on -> off
    sound_off = not audio.is_enabled()
    click(236, 629)
    report.check("the Sound button turns sound off and on again", sound_off and audio.is_enabled())

    check_console_pages(report, app, click, type_keys, showing, is_sorted)

    click(236, 383)                                 # Continue
    click(1174, 46)                                 # Hint
    hub = app.scenes.current
    shown = hub.hint_text != "" and app.investigation.hints_used == 1
    click(640, 493)                                 # Got it
    report.check("the Hint button shows a hint card (and counts the hint)", shown and hub.hint_text == "")

    app.autosave()                                  # what the main loop does every frame
    saved = load_game(save_file, CaseManager(CASES_FOLDER))
    again = rebuild_investigation(app.cases.find(saved.open_case_id).case, saved.journal)
    report.check("the game saves itself: replaying save.json rebuilds the same clues",
                 again.inventory.count() == app.investigation.inventory.count()
                 and again.hints_used == 1 and again.actions == app.investigation.actions)

    accuse(app.investigation, "S1", "E5", "E4", "E12")
    expected = score_investigation(app.investigation)
    app.open_result()
    for step in range(7):
        click(1010, 671)                            # Next step ... Why the others were innocent
    click(980, 671)                                 # See your score
    result = app.scenes.current
    report.check("the result screen ends on the score page with the right score",
                 result.page == 3 and result.score.points == expected.points)
    later = GameApp(save_file=save_file)            # as if the game were started again
    entry = later.cases.find("nightingale")
    report.check("after a restart: case 1 solved with its best rank, case 2 open, no case in progress",
                 entry.solved and entry.best_rank == expected.rank and later.cases.find("encore").unlocked
                 and not later.has_open_case())


def check_console_pages(report, app, click, type_keys, showing, is_sorted):
    """Open the DSA Test Console and use every page once."""
    click(236, 511)
    console = app.scenes.current
    report.check("DSA Test Console opens from the main menu", showing() == "TestConsoleScreen")

    def page():
        return app.scenes.current.page

    click(380, 612)
    type_keys("9")                                  # Enter appends: the 4th slot fills the block
    full = page().array.capacity == 4
    type_keys("4")                                  # the 5th item does not fit: the block doubles
    report.check("console, Array: append 9 and 4, and the full block of 4 grows to 8",
                 full and page().array.size == 5 and page().array.get(4) == 4 and page().array.capacity == 8)
    click(134, 174)
    click(380, 612)
    type_keys("6")
    report.check("console, Linked lists: add 6 at the tail", page().lists[0].tail.value == 6)
    click(134, 222)
    click(380, 612)
    type_keys("1")
    report.check("console, Stack: push 1 on top", page().stack.peek() == 1 and len(page().stack) == 4)
    click(134, 270)
    click(1021, 612)                                # Add 9 clues
    report.check("console, Hash table: nine entries, grown from 8 to 16 buckets",
                 page().table.size == 9 and page().table.capacity == 16)
    click(134, 318)
    click(380, 612)
    type_keys("2")
    report.check("console, Heap: push 2 and it rises to the top of the min-heap", page().heaps[0].peek() == 2)
    click(134, 366)
    click(276 + 166 + 78, 121)                      # AVL tab
    for number in ("10", "5"):
        click(380, 612)
        type_keys(number)
    report.check("console, Trees: inserting 10 then 5 makes the AVL tree rotate",
                 page().trees[1].rotation_log.size > 0)
    click(134, 414)
    click(1021, 612)                                # Quickest route
    quickest = page().path
    click(871, 612)                                 # Fewest stops
    report.check("console, Graph: Station to Library, quickest has 4 roads, fewest stops 3",
                 quickest.size == 5 and page().path.size == 4)
    click(134, 462)
    target = page().numbers.get(5)
    click(380, 612)
    type_keys(str(target))                          # Enter races both searches
    click(1021, 612)                                # Skip
    views = page().views
    report.check("console, Searching: both searches find the target, binary in at most 5 looks",
                 len(views) == 2 and views[0].found == 5 and views[1].found == 5 and views[1].looks <= 5)
    click(134, 510)
    click(721, 664)                                 # Race all six
    click(1021, 664)                                # Skip
    all_sorted = True
    for view in page().views:
        if not is_sorted(view.shown):
            all_sorted = False
    report.check("console, Sorting: all six algorithms race and finish sorted",
                 len(page().views) == 6 and all_sorted)
    click(134, 674)
    report.check("Main menu leaves the console", showing() == "MainMenuScreen" and console is not None)
