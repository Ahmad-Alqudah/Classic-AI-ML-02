import math
import openmeteo_requests


def main():
    try:
        latitude = float(input("Latitude?: "))
        longitude = float(input("Longitude?: "))

        if not -90 <= latitude <= 90:
            print("Error: Latitude must be between -90 and 90.")
            return

        if not -180 <= longitude <= 180:
            print("Error: Longitude must be between -180 and 180.")
            return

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

        if not all(math.isfinite(value) for value in
                   [temperature, humidity, cloud, wind]):
            print("Error: Weather information is unavailable.")
            return

        print("The current weather for this location is:")
        print(f"- temperature(C): {temperature:g}")
        print(f"- humidity: {humidity:g}%")
        print(f"- cloud: {cloud:g}%")
        print(f"- wind: {wind:g}km/h")

    except ValueError:
        print("Error: Please enter valid numeric coordinates.")

    except (KeyboardInterrupt, EOFError):
        print("\nProgram terminated.")

    except Exception as error:
        print(f"Error: Unable to retrieve weather information. {error}")


if __name__ == "__main__":
    main()