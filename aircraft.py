import requests
import math
import config


URL = "https://opensky-network.org/api/states/all"


def get_position(latitude, longitude,
                 centre_lat=None, centre_lon=None):

    if centre_lat is None:
        centre_lat = config.AIRPORT_LAT

    if centre_lon is None:
        centre_lon = config.AIRPORT_LON

    x = (longitude - centre_lon) * 111.32

    x *= math.cos(math.radians(centre_lat))

    y = (latitude - centre_lat) * 111.32

    return x, y


def get_distance(latitude, longitude,
                 centre_lat=None, centre_lon=None):

    x, y = get_position(
        latitude,
        longitude,
        centre_lat,
        centre_lon
    )

    return math.hypot(x, y)


def filter_aircraft(planes, latitude, longitude, radius):

    nearby = []

    for plane in planes:

        if plane["on_ground"]:
            continue

        distance = get_distance(
            plane["latitude"],
            plane["longitude"],
            latitude,
            longitude
        )

        if distance <= radius:

            plane["distance"] = distance

            nearby.append(plane)

    return nearby


def get_aircraft(latitude, longitude, radius):

    lat_range = radius / 111.32

    lon_range = radius / (
        111.32 * math.cos(math.radians(latitude))
    )

    params = {
        "lamin": latitude - lat_range,
        "lamax": latitude + lat_range,
        "lomin": longitude - lon_range,
        "lomax": longitude + lon_range
    }

    response = requests.get(
        URL,
        params=params,
        timeout=10
    )

    response.raise_for_status()

    data = response.json()

    aircraft = []

    for plane in data.get("states") or []:

        if plane[5] is None or plane[6] is None:
            continue

        aircraft.append({
            "id": plane[0],
            "callsign": (plane[1] or "").strip(),
            "country": plane[2],
            "longitude": plane[5],
            "latitude": plane[6],
            "altitude": plane[7],
            "on_ground": plane[8],
            "velocity": plane[9],
            "heading": plane[10],
            "vertical_rate": plane[11]
        })

    return aircraft


# Airline Codes

AIRLINES = {

    # UK & Ireland
    "BAW": "British Airways",
    "RYR": "Ryanair",
    #"RUK": "Ryanair",
    "EZY": "easyJet",
    #"EJU": "easyJet",
    #"EZS": "easyJet",
    "EXS": "Jet2",
    "LOG": "Loganair",
    "EIN": "Aer Lingus",
    #"VIR": "Virgin Atlantic",
    #"TOM": "TUI Airways",

    # Europe
    "AFR": "Air France",
    "KLM": "KLM",
    "DLH": "Lufthansa",
    "SWR": "Swiss",
    #"AUA": "Austrian Airlines",
    #"IBE": "Iberia",
    #"VLG": "Vueling",
    #"TAP": "TAP Air Portugal",
    #"SAS": "SAS",
    #"FIN": "Finnair",
    "WZZ": "Wizz Air",
    #"WUK": "Wizz Air",
    #"THY": "Turkish Airlines",
    #"PGT": "Pegasus Airlines",
    #"ITY": "ITA Airways",
    #"EWG": "Eurowings",

    # North America
    "AAL": "American Airlines",
    "DAL": "Delta Air Lines",
    "UAL": "United Airlines",
    #"JBU": "JetBlue",
    #"SWA": "Southwest Airlines",
    #"ASA": "Alaska Airlines",
    "NKS": "Spirit Airlines",
    #"FFT": "Frontier Airlines",
    "ACA": "Air Canada",
    #"WJA": "WestJet",
    #"HAL": "Hawaiian Airlines",

    # Middle East
    "UAE": "Emirates",
    #"QTR": "Qatar Airways",
    #"ETD": "Etihad Airways",
    #"FDB": "flydubai",
    #"SVA": "Saudia",
    #"OMA": "Oman Air",
    #"GFA": "Gulf Air",

    # Asia
    "SIA": "Singapore Airlines",
    #"TGW": "Scoot",
    "CPA": "Cathay Pacific",
    #"HKE": "HK Express",
    #"ANA": "ANA",
    "JAL": "Japan Airlines",
    "KAL": "Korean Air",
    #"AAR": "Asiana Airlines",
    #"CCA": "Air China",
    #"CES": "China Eastern",
    #"CSN": "China Southern",
    #"CHH": "Hainan Airlines",
    "EVA": "EVA Air",
    "CAL": "China Airlines",
    #"THA": "Thai Airways",
    #"MAS": "Malaysia Airlines",
    "AXM": "AirAsia",
    #"GIA": "Garuda Indonesia",
    #"VJC": "VietJet Air",
    "HVN": "Vietnam Airlines",
    #"PAL": "Philippine Airlines",
    #"CEB": "Cebu Pacific",
    "AIC": "Air India",
    #"IGO": "IndiGo",

    # Australia & New Zealand
    "QFA": "Qantas",
    "JST": "Jetstar",
    #"VOZ": "Virgin Australia",
    #"ANZ": "Air New Zealand",

    # Africa
    #"ETH": "Ethiopian Airlines",
    #"KQA": "Kenya Airways",
    "MSR": "EgyptAir",
    #"RAM": "Royal Air Maroc",
    #"SAA": "South African Airways",

    # South America
    "LAN": "LATAM",
    #"TAM": "LATAM",
    #"GLO": "GOL",
    #"AZU": "Azul",
    "AVA": "Avianca",

    ## Cargo
    #"FDX": "FedEx",
    #"UPS": "UPS",
    #"GTI": "Atlas Air",
    #"CLX": "Cargolux",
    #"BOX": "AeroLogic",
    #"DHK": "DHL Air"
}



def identify_airline(callsign):

    prefix = (callsign or "").strip().upper()[:3]
    if prefix not in AIRLINES:
        print(f"Unknown aircraft: {callsign} | Prefix: {prefix}")

    return AIRLINES.get(prefix, "Unknown")


if __name__ == "__main__":

    planes = get_aircraft(
        config.AIRPORT_LAT,
        config.AIRPORT_LON,
        config.RADAR_RADIUS_KM
    )

    for plane in planes:

        airline = identify_airline(plane["callsign"])

        print(plane["callsign"], airline)