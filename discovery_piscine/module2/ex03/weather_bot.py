import math
import re
import requests
import openmeteo_requests


def get_coordinates(location):
    url = "https://geocoding-api.open-meteo.com/v1/search"

    params = {
        "name": location,
        "count": 1,
        "language": "en",
        "format": "json"
    }

    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()

    data = response.json()

    if not data.get("results"):
        return None

    result = data["results"][0]

    return result["latitude"], result["longitude"]


def get_weather(latitude, longitude):
    client = openmeteo_requests.Client()

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": [
            "temperature_2m",
            "relative_humidity_2m",
            "cloud_cover",
            "wind_speed_10m"
        ]
    }

    responses = client.weather_api(url, params=params)
    current = responses[0].Current()

    temperature = current.Variables(0).Value()
    humidity = current.Variables(1).Value()
    cloud = current.Variables(2).Value()
    wind = current.Variables(3).Value()

    values = [temperature, humidity, cloud, wind]

    if not all(math.isfinite(value) for value in values):
        raise ValueError("Weather information is unavailable.")

    return temperature, humidity, cloud, wind


def is_weather_question(question):
    keywords = [
        "weather", "temperature", "humidity",
        "cloud", "clouds", "cloudy", "sky",
        "wind", "windy", "hot", "cold",
        "sunny", "warm"
    ]

    words = re.findall(r"\b\w+\b", question.lower())

    return any(keyword in words for keyword in keywords)


def extract_location(question):
    question = question.strip().rstrip("?.!")

    match = re.search(
        r"\b(?:in|at|for)\s+(.+)$",
        question,
        re.IGNORECASE
    )

    if match:
        location = match.group(1)

        location = re.sub(
            r"\s+(?:today|now|currently|right now)$",
            "",
            location,
            flags=re.IGNORECASE
        )

        return location.strip() or None

    match = re.fullmatch(
        r"(.+?)\s+weather",
        question,
        re.IGNORECASE
    )

    if match:
        location = match.group(1).strip()

        invalid_words = [
            "what", "what's", "is", "the",
            "how", "tell", "me", "can",
            "you", "current", "show",
            "today", "now"
        ]

        words = location.lower().split()

        if any(word in invalid_words for word in words):
            return None

        return location

    return None


def describe_clouds(cloud):
    if cloud == 0:
        return "there are no clouds in the sky"
    elif cloud <= 25:
        return "there are a few clouds in the sky"
    elif cloud <= 75:
        return "the sky is partly cloudy"
    else:
        return "there are a lot of clouds in the sky"


def main():
    while True:
        try:
            question = input("Ask?: ").strip()

            if question.lower() in ["exit", "quit", "bye"]:
                print("Goodbye!")
                break

            if not question:
                print("Error: Please enter a question.")
                continue

            if not is_weather_question(question):
                print("Error: I can only answer weather-related questions.")
                continue

            location = extract_location(question)

            if not location:
                print("Error: Please specify a location.")
                continue

            coordinates = get_coordinates(location)

            if coordinates is None:
                print("Error: Location not found.")
                continue

            latitude, longitude = coordinates

            temperature, humidity, cloud, wind = get_weather(
                latitude, longitude
            )

            cloud_description = describe_clouds(cloud)

            print(
                f"The current weather in {location} is a "
                f"temperature of {temperature:.1f} degrees (C), "
                f"a humidity of {humidity:.0f}%, "
                f"{cloud_description} and "
                f"a wind of {wind:.1f}km/h."
            )

        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break

        except Exception as error:
            print(f"Error: {error}")


if __name__ == "__main__":
    main()