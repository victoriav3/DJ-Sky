
import pygame

from config import *
from chat import chat_history

import config
from airports import AIRPORTS, RADIUS_OPTIONS

# Chat animation
chat_scroll_offset = 0.0
last_chat_entry = None

SCROLL_SPEED = 100


# ==================================================
# DROPDOWN SETTINGS
# ==================================================

DROPDOWN_HEIGHT = 30
DROPDOWN_WIDTH = (SCREEN_WIDTH - 80) // 2
OPTION_HEIGHT = 28
open_dropdown = None

AIRPORT_RECT = pygame.Rect(
    30, 80,
    DROPDOWN_WIDTH, DROPDOWN_HEIGHT
)

RADIUS_RECT = pygame.Rect(
    50 + DROPDOWN_WIDTH, 80,
    DROPDOWN_WIDTH, DROPDOWN_HEIGHT
)


# ==================================================
# DROPDOWN OPTIONS
# ==================================================

def get_dropdown_options(dropdown):

    if dropdown == "airport":

        return [
            (code, f"{code} - {details[0]}")
            for code, details in AIRPORTS.items()
        ]

    if dropdown == "radius":

        return [
            (radius, f"{radius} km")
            for radius in RADIUS_OPTIONS
        ]

    return []


def get_option_rect(parent, index):

    return pygame.Rect(
        parent.x,
        parent.bottom + index * OPTION_HEIGHT,
        parent.width,
        OPTION_HEIGHT
    )


# ==================================================
# DRAW OPEN DROPDOWN
# ==================================================

def draw_dropdown_menu(screen, font):

    if open_dropdown is None:
        return

    parent = (
        AIRPORT_RECT
        if open_dropdown == "airport"
        else RADIUS_RECT
    )

    options = get_dropdown_options(open_dropdown)

    mouse_position = pygame.mouse.get_pos()

    for index, (value, label) in enumerate(options):

        rect = get_option_rect(parent, index)

        hovered = rect.collidepoint(mouse_position)

        selected = (
            value == config.AIRPORT_CODE
            if open_dropdown == "airport"
            else value == config.RADAR_RADIUS_KM
        )

        if hovered:
            background = (25, 65, 40)

        elif selected:
            background = (15, 45, 28)

        else:
            background = (9, 26, 17)

        pygame.draw.rect(screen, background, rect)

        pygame.draw.rect(
            screen,
            DARK_GREEN,
            rect,
            width=1
        )

        text = font.render(
            label,
            True,
            GREEN if selected or hovered else WHITE
        )

        screen.blit(
            text,
            (
                rect.x + 12,
                rect.centery - text.get_height() // 2
            )
        )



# ==================================================
# HANDLE DROPDOWN CLICKS
# ==================================================

def handle_dropdown_click(position):

    global open_dropdown

    # Check airport button
    if AIRPORT_RECT.collidepoint(position):

        open_dropdown = (
            None if open_dropdown == "airport"
            else "airport"
        )

        return None

    # Check radius button
    if RADIUS_RECT.collidepoint(position):

        open_dropdown = (
            None if open_dropdown == "radius"
            else "radius"
        )

        return None

    # Check menu options
    if open_dropdown is not None:

        parent = (
            AIRPORT_RECT
            if open_dropdown == "airport"
            else RADIUS_RECT
        )

        options = get_dropdown_options(open_dropdown)

        for index, (value, label) in enumerate(options):

            rect = get_option_rect(parent, index)

            if rect.collidepoint(position):

                selection = (open_dropdown, value)

                open_dropdown = None

                return selection

    # Close when clicking outside
    open_dropdown = None

    return None


# ==================================================
# CHAT SETTINGS
# ==================================================

CHAT_X = 30
CHAT_Y = SCREEN_HEIGHT - 135
CHAT_WIDTH = SCREEN_WIDTH - 60
CHAT_HEIGHT = 115

MAX_MESSAGES = 4
LINE_HEIGHT = 20


# ==================================================
# DRAW DROPDOWN
# ==================================================

def draw_dropdown(screen, font, rect, text):

    hovered = rect.collidepoint(pygame.mouse.get_pos())

    background = (15, 35, 23) if hovered else (9, 26, 17)
    border = GREEN if hovered else DARK_GREEN

    # Background
    pygame.draw.rect(
        screen,
        background,
        rect,
        border_radius=4
    )

    # Border
    pygame.draw.rect(
        screen,
        border,
        rect,
        width=1,
        border_radius=4
    )

    # Text
    label = font.render(text, True, GREEN)

    screen.blit(
        label,
        (rect.x + 12,
         rect.centery - label.get_height() // 2)
    )

    # Dropdown arrow
    x = rect.right - 18
    y = rect.centery

    pygame.draw.lines(
        screen,
        GREEN,
        False,
        [
            (x - 5, y - 3),
            (x, y + 2),
            (x + 5, y - 3)
        ],
        2
    )


# ==================================================
# DRAW CONTROLS
# ==================================================

def draw_controls(screen, font, airport, radius):

    draw_dropdown(
        screen,
        font,
        AIRPORT_RECT,
        airport
    )

    draw_dropdown(
        screen,
        font,
        RADIUS_RECT,
        f"Radius: {radius} km"
    )


# ==================================================
# DRAW HEADER
# ==================================================

def draw_header(screen, font, title_font):

    title = title_font.render(
        "DJ SKY",
        True,
        GREEN
    )

    screen.blit(title, (30, 15))

    subtitle = font.render(
        "THE WORLD IS ON AUX.",
        True,
        WHITE
    )

    screen.blit(subtitle, (30, 55))


# ==================================================
# DRAW CONNECTION STATUS
# ==================================================

def draw_status(screen, font, planes, status):

    aircraft_count = font.render(
        f"Aircraft: {len(planes)}",
        True,
        GREY
    )

    screen.blit(aircraft_count, (30, 635))

    status_colour = (
        GREEN if status == "Live data connected"
        else GREY
    )

    connection = font.render(
        status,
        True,
        status_colour
    )

    screen.blit(
        connection,
        (SCREEN_WIDTH - connection.get_width() - 30, 635)
    )


# ==================================================
# DRAW CLUB CHAT
# ==================================================


def draw_chat(screen, font, dt):

    global chat_scroll_offset
    global last_chat_entry

    # --------------------------------------------------
    # DETECT NEW MESSAGE
    # --------------------------------------------------

    if chat_history:

        newest_entry = chat_history[-1]

        if newest_entry is not last_chat_entry:

            chat_scroll_offset += LINE_HEIGHT

            last_chat_entry = newest_entry

    # Smoothly move messages upwards
    chat_scroll_offset = max(
        0,
        chat_scroll_offset - SCROLL_SPEED * dt
    )

    # --------------------------------------------------
    # CHAT HEADER
    # --------------------------------------------------

    pygame.draw.line(
        screen,
        DARK_GREEN,
        (CHAT_X, CHAT_Y),
        (CHAT_X + CHAT_WIDTH, CHAT_Y)
    )

    heading = font.render(
        "CLUB CHAT",
        True,
        GREY
    )

    screen.blit(
        heading,
        (CHAT_X, CHAT_Y + 8)
    )

    # --------------------------------------------------
    # MESSAGE VIEWPORT
    # --------------------------------------------------

    message_top = CHAT_Y + 30

    old_clip = screen.get_clip()

    screen.set_clip(
        pygame.Rect(
            CHAT_X,
            message_top,
            CHAT_WIDTH,
            MAX_MESSAGES * LINE_HEIGHT
        )
    )

    # Include one extra message for smooth scrolling
    messages = list(chat_history)[-(MAX_MESSAGES + 1):]

    y = (
        message_top
        + (MAX_MESSAGES - len(messages)) * LINE_HEIGHT
        + chat_scroll_offset
    )

    # --------------------------------------------------
    # DRAW MESSAGES
    # --------------------------------------------------

    for entry in messages:

        timestamp = font.render(
            entry["time"] + "  ",
            True,
            GREY
        )

        username = font.render(
            entry["username"] + ": ",
            True,
            entry["colour"]
        )

        message = font.render(
            entry["message"],
            True,
            WHITE
        )

        x = CHAT_X

        screen.blit(timestamp, (x, int(y)))
        x += timestamp.get_width()

        screen.blit(username, (x, int(y)))
        x += username.get_width()

        screen.blit(message, (x, int(y)))

        y += LINE_HEIGHT

    screen.set_clip(old_clip)
