"""
theme.py - Colours, fonts, images and small drawing helpers for every screen.

Images come from the assets/ folder. If an image is missing, the helpers
draw a plain placeholder instead, so the game always runs.
"""

import os

import pygame

from dsa.array import Array
from dsa.hash_table import HashTable

WIDTH = 1280
HEIGHT = 720
FPS = 60

# ----- colours (the style guide palette, plus paper, wood and ink) -----
MIDNIGHT = (16, 21, 27)        # #10151B
SLATE = (32, 42, 50)           # #202A32
BLOOD_RED = (125, 41, 45)      # #7D292D
OLD_GOLD = (196, 154, 82)      # #C49A52
PAPER = (236, 226, 204)        # warm paper
PAPER_SHADE = (214, 199, 168)
DARK_WOOD = (58, 38, 26)
INK = (43, 36, 31)             # text on paper
FADED_INK = (112, 99, 86)
CREAM = (232, 226, 212)        # text on dark panels
MUTED = (128, 134, 138)        # disabled and locked things
GREEN = (78, 122, 76)          # "holds up", "cleared"

ASSETS_FOLDER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                             "assets")

_fonts = HashTable()           # "serif:24:True" -> pygame Font
_images = HashTable()          # "backgrounds/desk.png:None" -> Surface (or None if missing)


def with_alpha(color, alpha):
    """A colour with transparency added, e.g. for see-through panels."""
    return (color[0], color[1], color[2], alpha)


# ======================================================================
#  Fonts
# ======================================================================

def font(size, kind="serif", bold=False):
    """A font from the computer, cached. kind is "serif", "sans" or "mono".
    SysFont tries each name in turn and falls back to pygame's own font."""
    key = kind + ":" + str(size) + ":" + str(bold)
    if not _fonts.contains(key):
        if kind == "mono":
            names = "couriernew,courier,liberationmono,dejavusansmono"
        elif kind == "sans":
            names = "segoeui,trebuchetms,verdana,liberationsans,dejavusans,arial"
        else:
            names = "georgia,palatinolinotype,bookantiqua,liberationserif,dejavuserif,timesnewroman"
        _fonts.put(key, pygame.font.SysFont(names, size, bold=bold))
    return _fonts.get(key)


def draw_text(surface, text, size, color, position, kind="serif", bold=False, align="left"):
    """Draw one line of text. align: "left", "center" or "right" of position.
    Returns the Rect the text covers."""
    image = font(size, kind, bold).render(str(text), True, color)
    rect = image.get_rect()
    if align == "center":
        rect.midtop = position
    elif align == "right":
        rect.topright = position
    else:
        rect.topleft = position
    surface.blit(image, rect)
    return rect


def wrap_text(text, the_font, width):
    """Split text into lines that fit in `width` pixels. Returns an Array."""
    lines = Array()
    for paragraph in str(text).split("\n"):
        line = ""
        for word in paragraph.split(" "):
            attempt = word
            if line != "":
                attempt = line + " " + word
            if the_font.size(attempt)[0] <= width or line == "":
                line = attempt
            else:
                lines.append(line)
                line = word
        lines.append(line)
    return lines


def draw_wrapped(surface, text, size, color, rect, kind="serif", bold=False, gap=3):
    """Draw text wrapped inside rect (lines that do not fit are cut off).
    Returns the y position just below the last line drawn."""
    the_font = font(size, kind, bold)
    y = rect.top
    for line in wrap_text(text, the_font, rect.width):
        if y + the_font.get_height() > rect.bottom:
            break
        surface.blit(the_font.render(line, True, color), (rect.left, y))
        y += the_font.get_height() + gap
    return y


# ======================================================================
#  Images
# ======================================================================

def load_image(relative_path, size=None):
    """An image from assets/, scaled to size (width, height), or None if
    the file is missing. Each image is loaded from disk only once."""
    if relative_path == "":
        return None
    key = relative_path + ":" + str(size)
    if not _images.contains(key):
        image = None
        path = os.path.join(ASSETS_FOLDER, relative_path)
        if os.path.exists(path):
            try:
                image = pygame.image.load(path).convert_alpha()
                if size is not None:
                    image = pygame.transform.smoothscale(image, size)
            except pygame.error:
                image = None
        _images.put(key, image)
    return _images.get(key)


def draw_background(surface, relative_path, fallback_color=MIDNIGHT):
    """Fill the window with a background image, or a plain colour if the
    image is missing (with a small note saying which file to add)."""
    image = load_image(relative_path, (WIDTH, HEIGHT))
    if image is not None:
        surface.blit(image, (0, 0))
        return
    surface.fill(fallback_color)
    draw_text(surface, "missing image: assets/" + relative_path, 14, MUTED,
              (12, HEIGHT - 24), "sans")


# ======================================================================
#  Panels, paper and placeholders
# ======================================================================

def draw_shadow(surface, rect, offset=6, alpha=120, radius=8):
    shadow = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.rect(shadow, (0, 0, 0, alpha), shadow.get_rect(), border_radius=radius)
    surface.blit(shadow, (rect.left + offset, rect.top + offset))


def draw_panel(surface, rect, alpha=230, border=OLD_GOLD):
    """A dark slate panel with a thin gold border."""
    draw_shadow(surface, rect)
    panel = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.rect(panel, with_alpha(SLATE, alpha), panel.get_rect(), border_radius=10)
    surface.blit(panel, rect.topleft)
    pygame.draw.rect(surface, border, rect, width=2, border_radius=10)


def draw_paper(surface, rect, border=OLD_GOLD, color=PAPER):
    """A sheet of warm paper with a soft shadow and a gold edge."""
    draw_shadow(surface, rect, 5, 140, 6)
    pygame.draw.rect(surface, color, rect, border_radius=6)
    pygame.draw.rect(surface, PAPER_SHADE, rect.inflate(-10, -10), width=1, border_radius=4)
    pygame.draw.rect(surface, border, rect, width=2, border_radius=6)


def draw_stamp(surface, text, center, color=BLOOD_RED, size=26):
    """A rubber-stamp word in a box, e.g. CLEARED or SOLVED."""
    image = font(size, "sans", True).render(text, True, color)
    box = image.get_rect(center=center).inflate(18, 8)
    pygame.draw.rect(surface, color, box, width=3, border_radius=4)
    surface.blit(image, image.get_rect(center=center))


def initials(name):
    letters = ""
    for word in name.split(" "):
        if word != "":
            letters += word[0]
    return letters.upper()


def draw_portrait(surface, rect, photo, name):
    """A suspect's photo from assets/, or a silhouette with their initials."""
    image = load_image(photo, (rect.width, rect.height))
    if image is not None:
        surface.blit(image, rect.topleft)
    else:
        pygame.draw.rect(surface, SLATE, rect)
        surface.set_clip(rect)
        shade = (64, 74, 82)
        head = rect.width // 5
        pygame.draw.circle(surface, shade, (rect.centerx, rect.top + rect.height * 38 // 100), head)
        body = pygame.Rect(0, 0, rect.width * 8 // 10, rect.height * 6 // 10)
        body.midtop = (rect.centerx, rect.top + rect.height * 62 // 100)
        pygame.draw.ellipse(surface, shade, body)
        surface.set_clip(None)
        draw_text(surface, initials(name), max(12, rect.height // 7), OLD_GOLD,
                  (rect.right - 6, rect.top + 4), "serif", True, "right")
    pygame.draw.rect(surface, OLD_GOLD, rect, width=2)


def draw_floor_plan(surface, rect):
    """A tiny floor plan: six rooms and a red route through them."""
    pygame.draw.rect(surface, PAPER, rect)
    room_width = rect.width // 3
    room_height = rect.height // 2
    for column in range(3):
        for row in range(2):
            room = pygame.Rect(rect.left + column * room_width, rect.top + row * room_height,
                               room_width, room_height)
            pygame.draw.rect(surface, FADED_INK, room, width=2)
    start = (rect.left + room_width // 2, rect.top + room_height // 2)
    turn = (rect.left + room_width // 2, rect.bottom - room_height // 2)
    end = (rect.right - room_width // 2, rect.bottom - room_height // 2)
    pygame.draw.lines(surface, BLOOD_RED, False, [start, turn, end], 3)


def draw_clue_picture(surface, rect, evidence):
    """An evidence photo from assets/, or a simple drawing for its kind."""
    image = load_image(evidence.photo, (rect.width, rect.height))
    if image is not None:
        surface.blit(image, rect.topleft)
        pygame.draw.rect(surface, INK, rect, width=2)
        return
    pygame.draw.rect(surface, PAPER_SHADE, rect)
    big = rect.height >= 90
    inner = rect.inflate(-rect.width // 3, -rect.height // 3)
    if big:
        inner = inner.move(0, -8)
    if evidence.kind == "Map":
        draw_floor_plan(surface, inner)
    elif evidence.kind == "Photo":
        pygame.draw.rect(surface, SLATE, inner)
        pygame.draw.polygon(surface, MUTED, [inner.bottomleft, (inner.left + inner.width // 3, inner.centery),
                                             (inner.centerx, inner.bottom - inner.height // 4),
                                             (inner.right - inner.width // 4, inner.top + inner.height // 3),
                                             inner.bottomright])
    else:
        pygame.draw.rect(surface, PAPER, inner)
        lines = 5 if big else 3
        for row in range(lines):
            y = inner.top + 6 + row * (inner.height - 8) // lines
            pygame.draw.line(surface, FADED_INK, (inner.left + 6, y), (inner.right - 6 - row * 6, y), 2)
    if big:
        draw_text(surface, evidence.kind.upper(), 13, FADED_INK, (rect.centerx, rect.bottom - 20),
                  "sans", True, "center")
    pygame.draw.rect(surface, INK, rect, width=2)
