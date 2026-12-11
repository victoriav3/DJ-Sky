
import pygame
import threading
import queue
import requests

from config import *
from aircraft import (
    get_aircraft,
    filter_aircraft,
    identify_airline,
    get_position
)
from radar import draw_radar, draw_aircraft
from audio import play_sound, calculate_audio
import config

from airports import AIRPORTS

from ui import (
    draw_header,
    draw_controls,
    draw_status,
    draw_chat,
    draw_dropdown_menu,
    handle_dropdown_click
)

from chat import (
    add_message,
    update_chat,
    previous_aircraft,
    triggered_events,
    process_chat
)

from chat import ambient_chat


# --------------------------------------------------
# INITIALISATION
# --------------------------------------------------

pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
pygame.mixer.set_num_channels(64)

screen = pygame.display.set_mode(
    (SCREEN_WIDTH, SCREEN_HEIGHT)
)

pygame.display.set_caption("DJ Sky | Edinburgh Airport")

clock = pygame.time.Clock()

font = pygame.font.SysFont("consolas", 16)
title_font = pygame.font.SysFont("consolas", 36, bold=True)
chat_font = pygame.font.SysFont("consolas", 14)

# --------------------------------------------------
# APPLICATION VARIABLES
# --------------------------------------------------

updates = queue.Queue()
stop_event = threading.Event()
refresh_event = threading.Event()
settings_lock = threading.Lock()

settings_version = 0

planes = []
active_channels = {}

MASTER_VOLUME = 0.7

now_playing = "Waiting for aircraft..."
status = "Connecting to OpenSky..."

running = True
angle = 0


# --------------------------------------------------
# LIVE AIRCRAFT DATA
# --------------------------------------------------


def update_aircraft():

    while not stop_event.is_set():

        refresh_event.clear()

        # Capture current settings
        with settings_lock:

            latitude = config.AIRPORT_LAT
            longitude = config.AIRPORT_LON
            radius = config.RADAR_RADIUS_KM

            version = settings_version

        delay = UPDATE_INTERVAL
        rate_limited = False

        try:

            data = get_aircraft(
                latitude,
                longitude,
                radius
            )

            data = filter_aircraft(
                data,
                latitude,
                longitude,
                radius
            )

            updates.put(("success", data, version))

        except requests.RequestException as error:

            updates.put(("error", str(error), version))

            if error.response is not None:

                if error.response.status_code == 429:

                    rate_limited = True
                    delay = 3600

                    retry = error.response.headers.get(
                        "X-Rate-Limit-Retry-After-Seconds"
                    )

                    if retry and retry.isdigit():
                        delay = max(delay, int(retry))

        if rate_limited:

            # Do not bypass API rate limits
            stop_event.wait(delay)

        else:

            # Wait for timer or dropdown change
            refresh_event.wait(delay)



# Start background thread
worker = threading.Thread(
    target=update_aircraft,
    daemon=True
)


# ==================================================
# CHANGE RADAR SETTINGS
# ==================================================

def change_settings(selection):

    global planes
    global status
    global settings_version
    global now_playing

    setting, value = selection

    with settings_lock:

        if setting == "airport":

            if value == config.AIRPORT_CODE:
                return

            config.AIRPORT_CODE = value

            (
                config.AIRPORT_NAME,
                config.AIRPORT_LAT,
                config.AIRPORT_LON
            ) = AIRPORTS[value]

        elif setting == "radius":

            if value == config.RADAR_RADIUS_KM:
                return

            config.RADAR_RADIUS_KM = value

        settings_version += 1

    # Fade out existing aircraft
    for channel in active_channels.values():

        channel.fadeout(1000)

    active_channels.clear()

    # Clear radar
    planes = []

    # Reset aircraft commentary tracking
    import chat

    chat.previous_aircraft.clear()
    chat.triggered_events.clear()
    chat.pending_messages.clear()
    chat.next_message_time = 0

    now_playing = "Waiting for aircraft..."

    status = "Refreshing aircraft data..."

    # Announce changes
    if setting == "airport":

        pygame.display.set_caption(
            f"DJ Sky | {config.AIRPORT_NAME}"
        )

        add_message(
            "SYSTEM",
            f"Welcome to {config.AIRPORT_NAME}."
        )

        add_message(
            "MANAGER",
            "New location. Same questionable music taste."
        )

    elif setting == "radius":

        add_message(
            "BOUNCER",
            f"Club radius changed to {value} km."
        )

    # Request new aircraft data
    refresh_event.set()


worker.start()
add_message("SYSTEM", "Welcome to DJ Sky.")
add_message("MANAGER", "Edinburgh's highest nightclub is now open.")
add_message("BOUNCER", "Waiting for tonight's DJs...")


# --------------------------------------------------
# MAIN APPLICATION LOOP
# --------------------------------------------------

while running:
    dt = clock.tick(FPS) / 1000.0

    # Handle window events
    
    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                selection = handle_dropdown_click(
                    event.pos
                )

                if selection is not None:

                    change_settings(selection)


    # ----------------------------------------------
    # PROCESS AIRCRAFT UPDATES
    # ----------------------------------------------

    while not updates.empty():

        result, data, version = updates.get()

        if version != settings_version:
            continue

        if result == "error":
            status = "API error - data may be stale"
            print(data)
            continue

        planes = data
        update_chat(planes)

        current_ids = {
            plane["id"] for plane in planes
        }

        # ------------------------------------------
        # STOP MUSIC FOR DEPARTED AIRCRAFT
        # ------------------------------------------

        for aircraft_id in list(active_channels):

            if aircraft_id not in current_ids:

                active_channels[aircraft_id].fadeout(2000)

                del active_channels[aircraft_id]

        # Prevent excessive volume when mixing
        mix_gain = MASTER_VOLUME / max(1, len(planes))**0.05

        # ------------------------------------------
        # PROCESS INDIVIDUAL AIRCRAFT
        # ------------------------------------------

        for plane in planes:

            aircraft_id = plane["id"]
            airline = identify_airline(plane["callsign"])

            # Start music for newly detected aircraft
            if aircraft_id not in active_channels:

                channel = play_sound(airline)

                if channel is not None:

                    active_channels[aircraft_id] = channel

                    now_playing = (
                        f"{airline} - {plane['callsign']}"
                    )

                    print(f"Playing: {now_playing}")

            # Update volume and stereo panning
            if aircraft_id in active_channels:

                x, y = get_position(
                    plane["latitude"],
                    plane["longitude"]
                )

                left, right = calculate_audio(
                    x,
                    y,
                    plane["altitude"]
                )

                channel = active_channels[aircraft_id]

                channel.set_volume(
                    left * mix_gain,
                    right * mix_gain
                )

        status = "Live data connected"

        if not planes:
            now_playing = "No aircraft within range"


    ambient_chat(planes)
    process_chat()
    
    # ==================================================
    # DRAW APPLICATION
    # ==================================================

    draw_radar(screen, angle)

    draw_aircraft(screen, planes, font)

    draw_header(screen, font, title_font)

    draw_controls(
        screen,
        font,
        f"{config.AIRPORT_CODE} - {config.AIRPORT_NAME}",
        config.RADAR_RADIUS_KM
    )

    draw_status(
        screen,
        font,
        planes,
        status
    )

    draw_chat(screen, chat_font, dt)

    # Draw open menus on top of everything
    draw_dropdown_menu(screen, font)


    # ==================================================
    # UPDATE DISPLAY
    # ==================================================

    angle += 0.02

    pygame.display.flip()


# ==================================================
# SHUTDOWN
# ==================================================

stop_event.set()
refresh_event.set()

pygame.mixer.stop()
pygame.quit()
