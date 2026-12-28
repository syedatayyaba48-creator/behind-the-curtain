"""
audio.py - Sound effects and background music.

The effects are short .wav files in assets/sounds/ and the music is
assets/sounds/music.ogg. If the computer has no sound device, or a file is
missing, the game simply stays quiet. The main menu has a Sound on/off
button, and save.py remembers the choice.

    audio.start()          once, after pygame.init()
    audio.play("clue")     play an effect (does nothing when sound is off)
    audio.set_enabled(on)  turn all sound on or off (music too)
"""

import os

import pygame

from dsa.hash_table import HashTable
from support import theme

SOUND_FOLDER = os.path.join(theme.ASSETS_FOLDER, "sounds")
EFFECTS = ("click", "clue", "hint", "wrong", "solved", "paper")
EFFECT_VOLUME = 0.6
MUSIC_VOLUME = 0.3


class SoundBox:
    """Everything the audio functions share."""

    def __init__(self):
        self.working = False        # True once a sound device opened
        self.enabled = True         # the player's on/off choice
        self.effects = HashTable()  # name -> pygame Sound
        self.has_music = False


box = SoundBox()


def start():
    """Open the sound device and load the sounds. Quiet if anything fails."""
    try:
        if pygame.mixer.get_init() is None:
            pygame.mixer.init()
    except pygame.error:
        return                      # no sound device: stay quiet
    box.working = True
    for name in EFFECTS:
        path = os.path.join(SOUND_FOLDER, name + ".wav")
        if not os.path.exists(path):
            continue
        try:
            sound = pygame.mixer.Sound(path)
        except pygame.error:
            continue
        sound.set_volume(EFFECT_VOLUME)
        box.effects.put(name, sound)
    music = os.path.join(SOUND_FOLDER, "music.ogg")
    if os.path.exists(music):
        try:
            pygame.mixer.music.load(music)
            pygame.mixer.music.set_volume(MUSIC_VOLUME)
            box.has_music = True
        except pygame.error:
            box.has_music = False
    if box.enabled:
        start_music()


def play(name):
    if not box.working or not box.enabled:
        return
    sound = box.effects.get(name)
    if sound is not None:
        sound.play()


def start_music():
    if box.working and box.has_music:
        pygame.mixer.music.play(-1)         # -1: loop for ever


def set_enabled(on):
    box.enabled = on
    if not box.working:
        return
    if on:
        start_music()
    else:
        pygame.mixer.stop()
        if box.has_music:
            pygame.mixer.music.stop()


def is_enabled():
    return box.enabled
