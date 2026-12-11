# DJ SKY 🎧✈️

### FLIGHTS ON AUX.

What if the sky was a nightclub and every aircraft was a DJ?

DJ Sky is an interactive aviation data sonification application that transforms real-world air traffic into a dynamic spatial audio experience. Aircraft become individual DJs, with their music influenced by airline identity, geographical position, distance and altitude.

## Demo

![DJ Sky Interface](media/screenshot.png)

## Features

- **Live aviation data:** Real-time aircraft tracking using the OpenSky Network API.
- **Interactive radar:** Visualisation of aircraft positions, altitude, velocity and flight behaviour.
- **Spatial audio:** Independent looping audio channels with distance-based attenuation, altitude-based attenuation and stereo panning.
- **Airline recognition:** Airline-specific soundtracks with default and unknown-aircraft fallbacks.
- **Global airport selection:** Switch between international airports using interactive dropdown menus.
- **Adjustable radar radius:** Explore air traffic within different geographical ranges.
- **Live club chat:** Animated, event-driven commentary with airline personalities and humorous flight announcements.
- **Multithreaded architecture:** Background API requests keep the graphical interface responsive.
- **API rate-limit handling:** Handles request limits and outdated responses.

## Tech Stack

- Python
- Pygame Community Edition
- OpenSky Network REST API
- Requests
- Multithreading
- Digital audio processing

## Installation

Clone the repository:

```bash
git clone https://github.com/victoriav3/DJ-Sky.git
cd DJ-Sky
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `sounds` directory and add your own audio files. Refer to the sound mappings in `audio.py` for filenames.

At minimum, provide `default.mp3` and `unknown.mp3`.

Launch the application:

```bash
python main.py
```

## How It Works

Aircraft data is retrieved from the OpenSky Network and filtered according to the selected airport and radar radius.

Each aircraft is assigned an audio channel. Its relative geographical position determines stereo panning, while distance and altitude influence volume.

Aircraft arrivals, departures and flight behaviour also trigger messages in an animated livestream-style chat.

## Project Structure

| File | Purpose |
|---|---|
| `main.py` | Application and thread management |
| `aircraft.py` | API requests and aircraft identification |
| `airports.py` | Airport database |
| `audio.py` | Spatial audio engine |
| `radar.py` | Aircraft visualisation |
| `chat.py` | Event-driven commentary |
| `ui.py` | Interactive graphical interface |
| `config.py` | Application configuration |

## Future Improvements

- Aircraft selection and solo/mute controls
- Expanded airline soundtrack library
- Audio visualisation
- Beat synchronisation
- Recorded flight replay mode

## Data and Audio

Aircraft data is provided by the [OpenSky Network](https://opensky-network.org/).

Commercial music is not distributed with this repository. Users must provide their own appropriately licensed audio files.

## Author

Victoria Veprek

Built as a personal project exploring the intersection of aviation, software engineering, signal processing and creative technology. This was created post-exam where I came out not feeling confident about how I did.

*Because apparently the sky needed a DJ.*
