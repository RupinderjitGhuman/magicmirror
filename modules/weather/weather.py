import requests
from core.module_base import Module

# WMO weather codes mapped to an emoji and description
WMO_CODES = {
    0:  ("☀️",  "Clear Sky"),
    1:  ("🌤️", "Mainly Clear"),
    2:  ("⛅",  "Partly Cloudy"),
    3:  ("☁️",  "Overcast"),
    45: ("🌫️", "Fog"),
    48: ("🌫️", "Icy Fog"),
    51: ("🌦️", "Light Drizzle"),
    53: ("🌦️", "Drizzle"),
    55: ("🌧️", "Heavy Drizzle"),
    61: ("🌧️", "Light Rain"),
    63: ("🌧️", "Rain"),
    65: ("🌧️", "Heavy Rain"),
    71: ("🌨️", "Light Snow"),
    73: ("🌨️", "Snow"),
    75: ("❄️",  "Heavy Snow"),
    77: ("🌨️", "Snow Grains"),
    80: ("🌦️", "Light Showers"),
    81: ("🌧️", "Showers"),
    82: ("🌧️", "Heavy Showers"),
    85: ("🌨️", "Snow Showers"),
    86: ("❄️",  "Heavy Snow Showers"),
    95: ("⛈️",  "Thunderstorm"),
    96: ("⛈️",  "Thunderstorm w/ Hail"),
    99: ("⛈️",  "Thunderstorm w/ Heavy Hail"),
}

IP_GEO_URL    = "http://ip-api.com/json"
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL   = "https://api.open-meteo.com/v1/forecast"


def get_location_by_ip():
    resp = requests.get(IP_GEO_URL, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    if data.get("status") != "success":
        raise ValueError("IP geolocation failed")
    return data["lat"], data["lon"], data["city"]


def geocode_city(city):
    resp = requests.get(
        GEOCODING_URL,
        params={"name": city, "count": 1, "language": "en", "format": "json"},
        timeout=10,
    )
    resp.raise_for_status()
    results = resp.json().get("results")
    if not results:
        raise ValueError(f"Location not found: {city}")
    r = results[0]
    return r["latitude"], r["longitude"], r.get("name", city)


class Weather(Module):
    def __init__(self, config):
        super().__init__(config)
        self._geo_cache = None

    @property
    def update_interval(self):
        return self.config.get("update_interval", 600)

    def _resolve_location(self, location):
        if self._geo_cache and self._geo_cache.get("key") == location:
            return self._geo_cache["lat"], self._geo_cache["lon"], self._geo_cache["name"]

        if location == "auto":
            lat, lon, name = get_location_by_ip()
        else:
            lat, lon, name = geocode_city(location)

        self._geo_cache = {"key": location, "lat": lat, "lon": lon, "name": name}
        return lat, lon, name

    def fetch_data(self):
        location = self.config.get("location", "auto")
        units    = self.config.get("units", "metric")

        lat, lon, name = self._resolve_location(location)

        temp_unit   = "celsius" if units == "metric" else "fahrenheit"
        unit_sym    = "°C"      if units == "metric" else "°F"
        speed_unit  = "ms"      if units == "metric" else "mph"
        speed_label = "m/s"     if units == "metric" else "mph"

        resp = requests.get(
            WEATHER_URL,
            params={
                "latitude":         lat,
                "longitude":        lon,
                "current":          "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
                "temperature_unit": temp_unit,
                "wind_speed_unit":  speed_unit,
                "timezone":         "auto",
            },
            timeout=10,
        )
        resp.raise_for_status()
        current = resp.json()["current"]

        code = current.get("weather_code", 0)
        icon, description = WMO_CODES.get(code, ("🌡️", "Unknown"))

        return {
            "location":    name,
            "temperature": round(current["temperature_2m"]),
            "feels_like":  round(current["apparent_temperature"]),
            "description": description,
            "icon":        icon,
            "humidity":    current["relative_humidity_2m"],
            "wind_speed":  round(current["wind_speed_10m"]),
            "unit_symbol": unit_sym,
            "speed_unit":  speed_label,
        }
