"""Weather outside the window.

By default it is invented from the date and is not tied to any place. Real
weather is looked up only when the user has written a city in config.toml.
"""

import json
import random
import sys
import urllib.parse
import urllib.request

# Made-up odds per season (by calendar month, northern-hemisphere style).
SEASONS = {
    "winter": {"snow": 5, "clear": 3, "cloudy": 2, "fog": 1},
    "spring": {"petals": 4, "rain": 3, "clear": 3, "cloudy": 1},
    "summer": {"clear": 5, "rain": 3, "cloudy": 2},
    "autumn": {"leaves": 4, "rain": 2, "clear": 3, "fog": 1, "cloudy": 1},
}
KINDS = sorted({kind for odds in SEASONS.values() for kind in odds})


def season(day):
    return ("winter", "spring", "summer", "autumn")[day.month % 12 // 3]


def decorative(day):
    odds = SEASONS[season(day)]
    return random.Random(day.isoformat()).choices(list(odds), list(odds.values()))[0]


def from_wmo(code):
    """Map a WMO weather code to something the window can draw."""
    if code <= 1:
        return "clear"
    if code <= 3:
        return "cloudy"
    if code in (45, 48):
        return "fog"
    if 71 <= code <= 77 or code in (85, 86):
        return "snow"
    return "rain"


def _get(url, params):
    request = urllib.request.Request(
        f"{url}?{urllib.parse.urlencode(params)}", headers={"User-Agent": "pixel-room-readme"}
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def real(city, get=_get):
    place = get("https://geocoding-api.open-meteo.com/v1/search", {"name": city, "count": 1})["results"][0]
    now = get(
        "https://api.open-meteo.com/v1/forecast",
        {"latitude": place["latitude"], "longitude": place["longitude"], "current": "weather_code"},
    )
    return from_wmo(int(now["current"]["weather_code"]))


def choose(day, city="", get=_get):
    if city.strip():
        try:
            return real(city.strip(), get)
        except (OSError, LookupError, TypeError, ValueError) as e:
            print(f"weather lookup failed ({type(e).__name__}), using decorative weather", file=sys.stderr)
    return decorative(day)
