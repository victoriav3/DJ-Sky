
import random
import time
from datetime import datetime
from collections import deque

from aircraft import identify_airline


# --------------------------------------------------
# CHAT HISTORY
# --------------------------------------------------

chat_history = deque(maxlen=100)
pending_messages = deque()

next_message_time = 0

previous_aircraft = {}
triggered_events = set()


# --------------------------------------------------
# CHAT COLOURS
# --------------------------------------------------

CHAT_COLOURS = {
    "SYSTEM": (180, 120, 255),
    "ATC": (80, 255, 180),
    "BOUNCER": (255, 180, 70),
    "MANAGER": (255, 100, 180),
    "YOU": (255, 255, 255)
}


# --------------------------------------------------
# AIRLINE PERSONALITIES
# --------------------------------------------------

AIRLINE_MESSAGES = {
    "Ryanair": [
        "Bass is an additional £19.99.",
        "You paid for economy. Expect economy beats.",
        "Requests are available at an extra charge."
    ],
    "British Airways": [
        "Is there a first-class DJ booth?",
        "This venue is beneath me.",
        "Complimentary beats for business class only."
    ],
    "easyJet": [
        "Hope everyone is wearing orange.",
        "Who put Ryanair on aux again?",
        "Budget airline, premium vibes."
    ],
    "Emirates": [
        "I could buy this entire nightclub.",
        "Where is the VIP section?",
        "Champagne for everyone."
    ],
    "Lufthansa": [
        "Techno. No negotiations.",
        "The beat will drop precisely on schedule.",
        "Fun must be organised efficiently."
    ],
    "KLM": [
        "Amsterdam afterparty starts now.",
        "Did somebody say house music?"
    ],
    "Jet2": [
        "Nothing beats a Jet2 holiday.",
        "You cannot escape this song."
    ],
    "Loganair": [
        "Local DJ reporting for duty.",
        "Finally, some Scottish representation."
    ],
    "Air France": [
        "This playlist lacks sophistication.",
        "Where is the wine?"
    ],
    "Aer Lingus": [
        "The Irish have arrived.",
        "Last one out owes me a Guinness."
    ],
    "Wizz Air": [
        "Nobody invited me but here I am.",
        "Surprise guest DJ."
    ],
    "Default": [
    "International guest DJ reporting for duty.",
    "Who wants to hear my mixtape?",
    "I was promised a better venue.",
    "First time at this venue.",
    "Where's my own soundtrack?!??",
    "My baggage allowance includes a DJ deck."
    ],
    "Unknown": [
        "My identity is classified.",
        "You saw nothing.",
        "No questions, just vibes."
    ]
}


# --------------------------------------------------
# GENERAL MESSAGES
# --------------------------------------------------

ARRIVAL_MESSAGES = [
    "{callsign} has entered the nightclub.",
    "Make some noise for {airline}!",
    "{callsign} has been granted access to the aux.",
    "New DJ unlocked: {airline}."
]

DEPARTURE_MESSAGES = [
    "{callsign} has left without saying goodbye.",
    "{airline} has abandoned the aux.",
    "{callsign} has been escorted off the dance floor.",
    "{airline} has somewhere better to be."
]


# --------------------------------------------------
# ADD CHAT MESSAGE
# --------------------------------------------------

def add_message(username, message):

    colour = CHAT_COLOURS.get(
        username,
        (100, 200, 255)
    )

    pending_messages.append({
        "username": username,
        "message": message,
        "colour": colour
    })

# ==================================================
# RELEASE QUEUED CHAT MESSAGES
# ==================================================

def process_chat():

    global next_message_time

    current_time = time.monotonic()

    if not pending_messages:
        return

    if current_time < next_message_time:
        return

    entry = pending_messages.popleft()

    entry["time"] = datetime.now().strftime("%H:%M")

    chat_history.append(entry)

    print(
        f"[{entry['time']}] "
        f"{entry['username']}: {entry['message']}"
    )

    # Speed up chat when lots of messages are waiting
    if len(pending_messages) > 20:

        delay = random.uniform(0.15, 0.35)

    elif len(pending_messages) > 8:

        delay = random.uniform(0.3, 0.7)

    else:

        delay = random.uniform(0.7, 1.8)

    next_message_time = current_time + delay

# --------------------------------------------------
# PROCESS AIRCRAFT EVENTS
# --------------------------------------------------

def update_chat(planes):

    global previous_aircraft

    current_aircraft = {
        plane["id"]: plane for plane in planes
    }

    # Newly arrived aircraft
    for aircraft_id, plane in current_aircraft.items():

        if aircraft_id not in previous_aircraft:

            callsign = plane["callsign"] or aircraft_id
            airline = identify_airline(plane["callsign"])

            message = random.choice(ARRIVAL_MESSAGES)

            add_message(
                "BOUNCER",
                message.format(
                    callsign=callsign,
                    airline=airline
                )
            )

            messages = AIRLINE_MESSAGES.get(
                airline,
                AIRLINE_MESSAGES["Default"]
            )

            add_message(
                callsign,
                random.choice(messages)
            )

        # Flight behaviour
        check_flight_events(plane)

    # Departed aircraft
    for aircraft_id, plane in previous_aircraft.items():

        if aircraft_id not in current_aircraft:

            callsign = plane["callsign"] or aircraft_id
            airline = identify_airline(plane["callsign"])

            message = random.choice(DEPARTURE_MESSAGES)

            add_message(
                "BOUNCER",
                message.format(
                    callsign=callsign,
                    airline=airline
                )
            )

    # Remove event history for departed aircraft
    triggered_events.intersection_update({
        event for event in triggered_events
        if event[0] in current_aircraft
    })

    # Empty nightclub
    if not planes and previous_aircraft:

        add_message(
            "MANAGER",
            "This venue is financially struggling."
        )

    previous_aircraft = current_aircraft


# --------------------------------------------------
# FLIGHT BEHAVIOUR COMMENTARY
# --------------------------------------------------

def check_flight_events(plane):

    aircraft_id = plane["id"]
    callsign = plane["callsign"] or aircraft_id

    altitude = plane["altitude"] or 0
    velocity = plane["velocity"] or 0
    vertical_rate = plane["vertical_rate"] or 0
    distance = plane.get("distance", float("inf"))

    events = [
        (
            "high",
            altitude > 10668,
            "ATC",
            f"{callsign} is absolutely high right now."
        ),
        (
            "fast",
            velocity * 3.6 > 900,
            "BOUNCER",
            f"{callsign}, this is a nightclub, not a racetrack."
        ),
        (
            "descending",
            vertical_rate < -3,
            "ATC",
            f"{callsign}: the beat is dropping. Literally."
        ),
        (
            "climbing",
            vertical_rate > 3,
            "ATC",
            f"{callsign} is taking this party to new heights."
        ),
        (
            "close",
            distance < 5,
            "ATC",
            f"{callsign} is dangerously close to the aux."
        )
    ]

    for event, condition, username, message in events:

        event_key = (aircraft_id, event)

        if condition and event_key not in triggered_events:

            add_message(username, message)

            triggered_events.add(event_key)


# ==================================================
# AMBIENT COMMENTARY
# ==================================================

next_comment_time = time.monotonic() + 15


def ambient_chat(planes):

    global next_comment_time

    current_time = time.monotonic()

    if current_time < next_comment_time:
        return

    if pending_messages:
        return

    count = len(planes)

    if count == 0:

        messages = [
            "Is this club even open?",
            "Someone please invite their friends.",
            "The silence is becoming personal.",
            "Financially, this is not looking good."
        ]

    elif count == 1:

        messages = [
            "It's giving private listening session.",
            "One DJ. Zero competition.",
            "Someone is really hogging the aux.",
            "This could have been a Spotify playlist."
        ]

    elif count <= 5:

        messages = [
            "It's giving awkward pre-drinks.",
            "The guest list is looking a little thin.",
            "Everyone is a DJ these days.",
            "At least the entry is free."
        ]

    elif count <= 15:

        messages = [
            "The neighbours are drafting an email.",
            "Nobody here knows how to queue.",
            "Who approved this lineup?",
            "We are approaching questionable noise levels."
        ]

    else:

        messages = [
            "This is no longer a controlled environment.",
            "The aux has become a public resource.",
            "Management has lost control of the venue.",
            "Boiler Room could never."
        ]

    add_message(
        "MANAGER",
        random.choice(messages)
    )

    next_comment_time = (
        current_time + random.uniform(15, 35)
    )
