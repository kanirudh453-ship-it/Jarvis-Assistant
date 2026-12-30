"""Time, weather and news for Jarvis.  Install: pip install requests feedparser"""
from datetime import datetime

import feedparser
import requests

DEFAULT_CITY = "Jamshedpur"


def get_time():
    return datetime.now().strftime("It's %I:%M %p on %A, %d %B %Y.")


def get_weather(city=DEFAULT_CITY):
    try:
        geo = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1},
            timeout=10,
        )
        geo.raise_for_status()
        results = geo.json().get("results")
        if not results:
            return f"I couldn't find a city called {city}."
        place = results[0]

        weather = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
            },
            timeout=10,
        )
        weather.raise_for_status()
        now = weather.json()["current"]
        return (
            f"In {place['name']} it's {now['temperature_2m']} degrees Celsius, "
            f"humidity {now['relative_humidity_2m']} percent, "
            f"wind {now['wind_speed_10m']} kilometres per hour."
        )
    except requests.RequestException:
        return "Sorry, I couldn't reach the weather service."


def get_news(count=5):
    feed = feedparser.parse("https://news.google.com/rss?hl=en-IN&gl=IN&ceid=IN:en")
    if not feed.entries:
        return "Sorry, I couldn't get the news right now."
    headlines = [entry.title for entry in feed.entries[:count]]
    return "Here are the top headlines. " + ". ".join(headlines)


def handle_command(command):
    """Return a reply, or None if this isn't a time, weather or news command."""
    command = command.lower().strip()
    if "weather" in command:
        # "weather in delhi" -> "delhi"
        city = command.split(" in ", 1)[1] if " in " in command else DEFAULT_CITY
        return get_weather(city)
    if "news" in command or "headlines" in command:
        return get_news()
    if "time" in command or "date" in command:
        return get_time()
    return None


if __name__ == "__main__":
    while True:
        text = input("You: ")
        if text.lower() in ("exit", "quit"):
            break
        print("Jarvis:", handle_command(text) or "I don't know that one yet.")