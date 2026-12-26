"""
screens - one file per screen. Each screen is a class built on Screen
(base_screen.py). Screens never import each other: to change screen they
call a navigation method on the app (see main.py), so the whole route
through the game is written in one place.

Phase 4: main_menu, case_select, briefing, hub, suspects_panel, search_lab,
         accusation_screen, result
"""
