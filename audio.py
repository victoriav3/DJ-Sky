import pygame
from pathlib import Path
import math
import config


SOUND_DIR = Path(__file__).parent / "sounds"

SOUNDS = {
    "Aer Lingus": "aer_lingus.mp3",
    "Air France": "air_france.mp3",
    "British Airways": "british_airways.mp3",
    "easyJet": "easyjet.mp3",
    "Emirates": "emirates.mp3",
    "Jet2": "jet2.mp3",
    "KLM": "klm.mp3",
    "Loganair": "loganair.mp3",
    "Lufthansa": "lufthansa.mp3",
    "Ryanair": "ryanair.mp3",
    "Wizz Air": "wizz_air.mp3",
    "Unknown": "unknown.mp3"
}


def play_sound(airline):

    filename = SOUNDS.get(airline, "default.mp3")

    path = SOUND_DIR / filename

    if not path.exists():
        print(f"Missing sound: {filename}")
        return None

    sound = pygame.mixer.Sound(str(path))

    channel = sound.play(
        loops=-1,
        fade_ms=1500
    )

    return channel


if __name__ == "__main__":

    pygame.mixer.init()

    channel = play_sound("Ryanair")

    while channel and channel.get_busy():
        pygame.time.wait(100)

    pygame.mixer.quit()



# Stereo Audio

def calculate_audio(x, y, altitude=0):

    z = max(0, altitude or 0) / 1000

    horizontal_distance = math.hypot(x, y)

    distance = math.sqrt(x**2 + y**2 + z**2)

    volume = max(
        0,
        1 - distance / config.RADAR_RADIUS_KM
    )

    altitude_gain = 1 / (1 + z / 5)

    volume *= altitude_gain

    pan = (
        x / horizontal_distance
        if horizontal_distance > 0
        else 0
    )

    left = volume * math.sqrt((1 - pan) / 2)

    right = volume * math.sqrt((1 + pan) / 2)

    return left, right
