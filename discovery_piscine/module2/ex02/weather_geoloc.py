import math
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


def main():
    try:
        location = input("Location?: ").strip()

        if not location:
            print("Error: Please enter a location name.")
            return

        coordinates = get_coordinates(location)

        if coordinates is None:
            print("Error: Location not found.")
            return

        latitude, longitude = coordinates

        temperature, humidity, cloud, wind = get_weather(
            latitude, longitude
        )

        print(f"The current weather in {location} is:")
        print(f"- temperature(C): {temperature:g}")
        print(f"- humidity: {humidity:g}%")
        print(f"- cloud: {cloud:g}%")
        print(f"- wind: {wind:g}km/h")

    except (KeyboardInterrupt, EOFError):
        print("\nProgram terminated.")

    except Exception as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()