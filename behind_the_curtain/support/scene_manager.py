"""
scene_manager.py - Shows one screen at a time.

  show(screen)        go to a new screen; the current one waits on a Stack
  back()              return to the screen on top of the Stack (backtracking)
  replace(screen)     switch screens without remembering the current one
  restart_at(screen)  forget every earlier screen (e.g. back to the main menu)
  notify(text)        a short message; messages wait in a Queue and appear
                      one at a time at the top of the window
"""

import pygame

from dsa.stack_queue import Stack, Queue
from support import theme

MESSAGE_SECONDS = 2.6


class SceneManager:
    def __init__(self):
        self.current = None
        self.history = Stack()          # screens we came from, latest on top
        self.messages = Queue()         # messages still waiting to be shown
        self.message = ""               # the message on screen now
        self.message_time = 0.0

    def show(self, screen):
        if self.current is not None:
            self.history.push(self.current)
        self._enter(screen)

    def back(self):
        if not self.history.is_empty():
            self._enter(self.history.pop())

    def replace(self, screen):
        self._enter(screen)

    def restart_at(self, screen):
        self.history.clear()
        self._enter(screen)

    def notify(self, text):
        self.messages.enqueue(text)

    def _enter(self, screen):
        self.current = screen
        screen.on_enter()

    # ----- called by the main loop -----

    def handle_event(self, event):
        self.current.handle_event(event)

    def update(self, seconds):
        self.current.update(seconds)
        if self.message != "":
            self.message_time -= seconds
            if self.message_time <= 0:
                self.message = ""
        if self.message == "" and not self.messages.is_empty():
            self.message = self.messages.dequeue()
            self.message_time = MESSAGE_SECONDS
            if not self.messages.is_empty():
                self.message_time = MESSAGE_SECONDS / 2    # more waiting: move along faster

    def draw(self, surface):
        self.current.draw(surface)
        if self.message != "":
            image = theme.font(20, "sans", True).render(self.message, True, theme.CREAM)
            box = image.get_rect(midtop=(theme.WIDTH // 2, 24)).inflate(40, 20)
            theme.draw_shadow(surface, box, 4, 140, 8)
            pygame.draw.rect(surface, theme.BLOOD_RED, box, border_radius=8)
            pygame.draw.rect(surface, theme.OLD_GOLD, box, width=2, border_radius=8)
            surface.blit(image, image.get_rect(center=box.center))
