"""
base_screen.py - The one base class every screen builds on.

A screen only has to fill in the methods it needs:
  on_enter()          runs each time the screen appears (refresh what it shows)
  handle_event(event) a mouse click, key press ...
  update(seconds)     time passing (for small animations)
  draw(surface)       paint the screen
self.app gives every screen the shared game: self.app.investigation,
self.app.cases, and the navigation methods such as self.app.open_hub().
"""


class Screen:
    def __init__(self, app):
        self.app = app

    def on_enter(self):
        pass

    def handle_event(self, event):
        pass

    def update(self, seconds):
        pass

    def draw(self, surface):
        pass
