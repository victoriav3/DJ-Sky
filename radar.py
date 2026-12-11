import pygame
import math
import config

from config import *
from aircraft import get_position

CENTRE = (SCREEN_WIDTH // 2, 370)
RADIUS = 250


def draw_radar(screen, angle):

    screen.fill(BACKGROUND)

    for radius in [RADIUS // 3, 2 * RADIUS // 3, RADIUS]:

        pygame.draw.circle(
            screen,
            DARK_GREEN,
            CENTRE,
            radius,
            1
        )

    pygame.draw.line(
        screen, DARK_GREEN,
        (CENTRE[0] - RADIUS, CENTRE[1]),
        (CENTRE[0] + RADIUS, CENTRE[1])
    )

    pygame.draw.line(
        screen, DARK_GREEN,
        (CENTRE[0], CENTRE[1] - RADIUS),
        (CENTRE[0], CENTRE[1] + RADIUS)
    )

    pygame.draw.circle(
        screen, GREEN, CENTRE, 5
    )

    # Rotating radar sweep
    end_x = CENTRE[0] + RADIUS * math.cos(angle)
    end_y = CENTRE[1] + RADIUS * math.sin(angle)

    pygame.draw.line(
        screen,
        GREEN,
        CENTRE,
        (int(end_x), int(end_y)),
        2
    )

def get_flight_status(plane):

    if plane["on_ground"]:
        return "ON GROUND"

    vertical_rate = plane["vertical_rate"]

    if vertical_rate is None:
        return "UNKNOWN"

    if vertical_rate > 1:
        return "CLIMBING"

    if vertical_rate < -1:
        return "DESCENDING"

    return "CRUISING"

def draw_aircraft(screen, planes, font):

    scale = RADIUS / config.RADAR_RADIUS_KM

    for plane in planes:

        # Calculate radar position
        x, y = get_position(
            plane["latitude"],
            plane["longitude"]
        )

        screen_x = int(CENTRE[0] + x * scale)
        screen_y = int(CENTRE[1] - y * scale)

        # Retrieve aircraft information
        callsign = plane["callsign"] or "Unknown"
        altitude = plane["altitude"]
        velocity = plane["velocity"]

        # Convert altitude to feet
        altitude_text = (
            f"{altitude * 3.28084:,.0f} ft"
            if altitude is not None else "N/A"
        )

        # Convert velocity to km/h
        speed_text = (
            f"{velocity * 3.6:.0f} km/h"
            if velocity is not None else "N/A"
        )

        flight_status = get_flight_status(plane)

        # Assign colour based on flight behaviour
        if flight_status == "CLIMBING":
            colour = (0, 220, 255)

        elif flight_status == "DESCENDING":
            colour = (255, 80, 180)

        elif flight_status == "ON GROUND":
            colour = (120, 120, 120)

        else:
            colour = GREEN

        # Draw aircraft marker
        pygame.draw.circle(
            screen,
            colour,
            (screen_x, screen_y),
            5
        )

        # Aircraft information
        lines = [
            callsign,
            f"{altitude_text} | {speed_text}",
            flight_status
        ]

        for i, line in enumerate(lines):

            label = font.render(
                line,
                True,
                colour if i == 0 else WHITE
            )

            screen.blit(
                label,
                (screen_x + 10, screen_y - 10 + i * 18)
            )