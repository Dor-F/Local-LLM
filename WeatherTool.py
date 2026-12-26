"""
title: Open-Meteo Weather
description: Weather forecasts using the free Open-Meteo API.
version: 1.0.0
"""

import json
import urllib.request
import urllib.parse
import urllib.error

from pydantic import BaseModel


class Tools:

    def __init__(self):
        pass

    def get_weather(
        self,
        city: str,
        country_code: str = "",
        forecast_days: int = 3
    ) -> str:
        """
        Get current weather, hourly forecast and daily
        forecast for any city using Open-Meteo.

        Use this tool whenever the user asks about weather.

        Args:
            city: City name, for example Netanya or London.
            country_code: Optional ISO country code, for example IL.
            forecast_days: Number of forecast days (1-7).
        """

        try:
            forecast_days = max(1, min(int(forecast_days), 7))

            # --------------------------------
            # 1. Geocoding: Find city
            # --------------------------------

            geo_params = {
                "name": city,
                "count": 5,
                "language": "en",
                "format": "json"
            }

            if country_code:
                geo_params["countryCode"] = country_code.upper()

            geo_url = (
                "https://geocoding-api.open-meteo.com/v1/search?"
                + urllib.parse.urlencode(geo_params)
            )

            geo_request = urllib.request.Request(
                geo_url,
                headers={"User-Agent": "LocalWeatherAgent/1.0"}
            )

            with urllib.request.urlopen(
                geo_request, timeout=15
            ) as response:
                geo_data = json.loads(response.read())

            results = geo_data.get("results", [])

            if not results:
                return json.dumps({
                    "error": "City not found",
                    "city": city
                })

            # Prefer exact country match if provided
            location = results[0]

            if country_code:
                for result in results:
                    if result.get("country_code", "").upper() == country_code.upper():
                        location = result
                        break

            latitude = location["latitude"]
            longitude = location["longitude"]

            # --------------------------------
            # 2. Weather forecast
            # --------------------------------

            weather_params = {
                "latitude": latitude,
                "longitude": longitude,

                "current": ",".join([
                    "temperature_2m",
                    "relative_humidity_2m",
                    "apparent_temperature",
                    "is_day",
                    "precipitation",
                    "rain",
                    "weather_code",
                    "cloud_cover",
                    "wind_speed_10m",
                    "wind_direction_10m",
                    "wind_gusts_10m"
                ]),

                "hourly": ",".join([
                    "temperature_2m",
                    "precipitation_probability",
                    "precipitation",
                    "weather_code",
                    "wind_speed_10m"
                ]),

                "daily": ",".join([
                    "weather_code",
                    "temperature_2m_max",
                    "temperature_2m_min",
                    "precipitation_probability_max",
                    "precipitation_sum",
                    "sunrise",
                    "sunset",
                    "wind_speed_10m_max"
                ]),

                "timezone": "auto",
                "forecast_days": forecast_days
            }

            weather_url = (
                "https://api.open-meteo.com/v1/forecast?"
                + urllib.parse.urlencode(weather_params)
            )

            weather_request = urllib.request.Request(
                weather_url,
                headers={"User-Agent": "LocalWeatherAgent/1.0"}
            )

            with urllib.request.urlopen(
                weather_request, timeout=20
            ) as response:
                weather = json.loads(response.read())

            # --------------------------------
            # 3. WMO weather descriptions
            # --------------------------------

            descriptions = {
                0: "Clear sky",
                1: "Mainly clear",
                2: "Partly cloudy",
                3: "Overcast",
                45: "Fog",
                48: "Depositing rime fog",
                51: "Light drizzle",
                53: "Moderate drizzle",
                55: "Dense drizzle",
                56: "Freezing drizzle",
                57: "Dense freezing drizzle",
                61: "Slight rain",
                63: "Moderate rain",
                65: "Heavy rain",
                66: "Freezing rain",
                67: "Heavy freezing rain",
                71: "Slight snow",
                73: "Moderate snow",
                75: "Heavy snow",
                77: "Snow grains",
                80: "Slight rain showers",
                81: "Moderate rain showers",
                82: "Violent rain showers",
                85: "Slight snow showers",
                86: "Heavy snow showers",
                95: "Thunderstorm",
                96: "Thunderstorm with slight hail",
                99: "Thunderstorm with heavy hail"
            }

            current = weather["current"]
            hourly = weather["hourly"]
            daily = weather["daily"]

            # Find the next hourly forecast from current time
            current_time = current["time"]
            start_index = next(
                (
                    i for i, t in enumerate(hourly["time"])
                    if t >= current_time
                ),
                0
            )

            next_hours = []

            for i in range(
                start_index,
                min(start_index + 12, len(hourly["time"]))
            ):
                code = hourly["weather_code"][i]

                next_hours.append({
                    "time": hourly["time"][i],
                    "temperature_c": hourly["temperature_2m"][i],
                    "precipitation_probability_percent":
                        hourly["precipitation_probability"][i],
                    "precipitation_mm": hourly["precipitation"][i],
                    "weather": descriptions.get(code, "Unknown"),
                    "wind_speed_kmh": hourly["wind_speed_10m"][i]
                })

            # --------------------------------
            # 4. Daily forecast
            # --------------------------------

            daily_forecast = []

            for i, date in enumerate(daily["time"]):
                code = daily["weather_code"][i]

                daily_forecast.append({
                    "date": date,
                    "weather": descriptions.get(code, "Unknown"),
                    "max_temperature_c": daily["temperature_2m_max"][i],
                    "min_temperature_c": daily["temperature_2m_min"][i],
                    "precipitation_probability_percent":
                        daily["precipitation_probability_max"][i],
                    "precipitation_sum_mm": daily["precipitation_sum"][i],
                    "sunrise": daily["sunrise"][i],
                    "sunset": daily["sunset"][i],
                    "max_wind_speed_kmh":
                        daily["wind_speed_10m_max"][i]
                })

            # --------------------------------
            # 5. Structured result
            # --------------------------------

            result = {
                "source": "Open-Meteo",
                "attribution": "Weather data by Open-Meteo.com",
                "location": {
                    "city": location["name"],
                    "country": location.get("country"),
                    "latitude": latitude,
                    "longitude": longitude,
                    "timezone": weather.get("timezone")
                },
                "current": {
                    "time": current["time"],
                    "temperature_c": current["temperature_2m"],
                    "feels_like_c": current["apparent_temperature"],
                    "humidity_percent": current["relative_humidity_2m"],
                    "is_day": current["is_day"],
                    "precipitation_mm": current["precipitation"],
                    "rain_mm": current["rain"],
                    "weather": descriptions.get(
                        current["weather_code"], "Unknown"
                    ),
                    "cloud_cover_percent": current["cloud_cover"],
                    "wind_speed_kmh": current["wind_speed_10m"],
                    "wind_direction_degrees":
                        current["wind_direction_10m"],
                    "wind_gusts_kmh": current["wind_gusts_10m"]
                },
                "next_12_hours": next_hours,
                "daily_forecast": daily_forecast
            }

            return json.dumps(
                result,
                ensure_ascii=False,
                indent=2
            )

        except urllib.error.HTTPError as e:
            return json.dumps({
                "error": "Open-Meteo HTTP error",
                "status": e.code
            })

        except urllib.error.URLError as e:
            return json.dumps({
                "error": "Could not connect to Open-Meteo",
                "details": str(e.reason)
            })

        except Exception as e:
            return json.dumps({
                "error": "Weather tool error",
                "details": str(e)
            })
