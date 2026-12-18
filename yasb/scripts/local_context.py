"""Refresh the weather location at startup and after Windows resume."""

from datetime import datetime, timezone
import json
import logging
import math
import os
from pathlib import Path
import re
import subprocess
import threading
import time
import urllib.parse
import urllib.request
import winreg

from PyQt6.QtCore import QObject, QTimer, pyqtSignal
import yaml

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
LOCATION_FIELDS = ("latitude", "longitude", "name", "country", "admin1", "timezone")
# Windows can also use IP or unspecified sources. Only accept identifiable
# physical providers or the location explicitly configured by the Windows user.
ALLOWED_SOURCES = {"Cellular", "Satellite", "WiFi", "Default"}
CURRENT = "temperature_2m,relative_humidity_2m,apparent_temperature,is_day,precipitation,rain,showers,snowfall,weather_code,cloud_cover,pressure_msl,surface_pressure,wind_speed_10m,wind_direction_10m"
HOURLY = "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m,precipitation_probability,rain,snowfall"
DAILY = "weather_code,temperature_2m_max,temperature_2m_min,sunrise,sunset,uv_index_max,precipitation_probability_max"


def request_json(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Win11Rice/1.0"})
    # Keep certificate and hostname verification enabled.
    with urllib.request.urlopen(request, timeout=15) as response:
        return json.load(response)


def coordinates(data):
    latitude, longitude = float(data["latitude"]), float(data["longitude"])
    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
        raise ValueError("Invalid location coordinates")
    return round(latitude, 5), round(longitude, 5)


def validate_windows_location(data):
    if not data.get("available"):
        raise RuntimeError(data.get("error") or "Windows location is unavailable")
    if data.get("source") not in ALLOWED_SOURCES:
        raise ValueError("Rejected Windows location source: " + str(data.get("source")))
    latitude, longitude = coordinates(data)
    accuracy = float(data["accuracy"])
    if not math.isfinite(accuracy) or not 0 <= accuracy <= 50000:
        raise ValueError("Windows location accuracy is too low")
    timestamp = datetime.fromisoformat(data["timestamp"])
    if timestamp.tzinfo is None or not -60 <= (datetime.now(timezone.utc) - timestamp).total_seconds() <= 600:
        raise ValueError("Windows location fix is stale")
    return {
        "latitude": latitude, "longitude": longitude,
        "name": data.get("city") or "Current location",
        "country": data.get("country") or "", "admin1": data.get("region") or "",
        "source": "Windows " + data["source"], "accuracy_m": accuracy,
        "location_updated_at": timestamp.isoformat(), "location_status": "detected",
    }


def detect_location():
    result = subprocess.run(
        [str(Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"),
         "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File",
         str(Path(__file__).with_name("get_windows_location.ps1"))],
        capture_output=True, text=True, encoding="utf-8", creationflags=subprocess.CREATE_NO_WINDOW,
        timeout=20, check=True,
    )
    return validate_windows_location(json.loads(result.stdout.lstrip("\ufeff")))


def choose_location(previous, cached):
    try:
        location = detect_location()
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError, RuntimeError) as error:
        # Keep the saved city even when a VPN supplies a different public IP.
        latitude, longitude = coordinates(previous)
        same_cache = (cached.get("latitude"), cached.get("longitude")) == (latitude, longitude)
        location = {key: previous[key] for key in LOCATION_FIELDS if key in previous}
        location.update({
            "latitude": latitude, "longitude": longitude, "source": "cached location",
            "previous_source": cached.get("previous_source", cached.get("source", "YASB saved location"))
                if same_cache else "YASB saved location",
            "location_updated_at": cached.get("location_updated_at", cached.get("updated_at"))
                if same_cache else None,
            "location_status": "cached", "location_error": str(error),
        })
        return location
    # CivicAddress can be empty; keep a saved city label for a nearby fix only.
    try:
        old_latitude, old_longitude = coordinates(previous)
        nearby = abs(location["latitude"] - old_latitude) < 0.1 and abs(location["longitude"] - old_longitude) < 0.1
    except (ValueError, KeyError, TypeError):
        nearby = False
    if nearby and location["name"] == "Current location":
        for key in ("name", "country", "admin1"):
            location[key] = previous.get(key) or location[key]
    return location


def fetch_forecast(location, options):
    query = urllib.parse.urlencode({
        "latitude": location["latitude"], "longitude": location["longitude"],
        "current": CURRENT, "hourly": HOURLY, "daily": DAILY,
        # Resolve the timezone from coordinates, never from the request's IP.
        "timezone": "auto", "forecast_days": options.get("forecast_days", 7),
        "temperature_unit": "fahrenheit" if options.get("units") == "imperial" else "celsius",
        "wind_speed_unit": "mph" if options.get("units") == "imperial" else "kmh",
    })
    data = request_json(FORECAST_URL + "?" + query)
    if data.get("error") or not all(data.get(key) for key in ("current", "daily", "hourly")):
        raise ValueError("Weather service returned an incomplete forecast")
    if not isinstance(data.get("timezone"), str) or not re.fullmatch(r"[A-Za-z0-9_+\-/]+", data["timezone"]):
        raise ValueError("Weather service returned an invalid timezone")
    return data


def write_atomic(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(text, encoding="utf-8")
    os.replace(temporary, path)
    os.utime(path, None)


def clock_settings():
    # Read Windows directly. A running Python process can cache its old UTC offset.
    path = r"SYSTEM\CurrentControlSet\Control\TimeZoneInformation"
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
            return (winreg.QueryValueEx(key, "TimeZoneKeyName")[0],
                    winreg.QueryValueEx(key, "ActiveTimeBias")[0])
    except OSError:
        logging.exception("Cannot read Windows time zone settings")
        return None


def reload_yasb():
    subprocess.run(
        [str(Path(os.environ["ProgramFiles"]) / "YASB" / "yasbc.exe"), "reload"],
        capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW, timeout=15, check=True,
    )


def update_context(config_dir):
    config_path = config_dir / "config.yaml"
    config_text = config_path.read_text(encoding="utf-8")
    config = yaml.safe_load(config_text)
    options = config["widgets"]["open_meteo"]["options"]
    weather_path = Path(os.environ["LOCALAPPDATA"]) / "YASB" / "weather.json"
    weather = json.loads(weather_path.read_text(encoding="utf-8")) if weather_path.exists() else {}
    previous = weather.get("open_meteo", {})
    context_path = config_dir / "local-context.json"
    cached = json.loads(context_path.read_text(encoding="utf-8")) if context_path.exists() else {}
    location = choose_location(previous, cached)
    forecast = fetch_forecast(location, options)
    location["timezone"] = forecast["timezone"]
    weather["open_meteo"] = {
        **previous, **{key: location[key] for key in LOCATION_FIELDS if key in location},
        "cached_data": forecast, "last_updated_ms": int(time.time() * 1000),
    }
    write_atomic(weather_path, json.dumps(weather, indent=2, ensure_ascii=False))

    # The forecast's time zone belongs to the weather cache. Windows drives the clock.
    reload_yasb()
    # Private runtime cache stays in the live config, not in the dotfiles repo.
    write_atomic(context_path, json.dumps({
        **location,
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "refresh_policy": "startup and resume only",
    }, indent=2))
    return location


class LocalContext(QObject):
    finished = pyqtSignal(object)

    def __init__(self, config_dir, parent=None):
        super().__init__(parent)
        self.config_dir = config_dir
        self.running = False
        self.last_started = -float("inf")
        self.resume_timer = QTimer(self)
        self.resume_timer.setSingleShot(True)
        self.resume_timer.timeout.connect(self.refresh)
        self.finished.connect(self._finished)
        self.clock = clock_settings()
        self.clock_timer = QTimer(self)
        self.clock_timer.setSingleShot(True)
        self.clock_timer.timeout.connect(self.check_clock)

    def on_time_change(self):
        # Debounce Windows broadcasts and allow the time zone update to finish.
        self.clock_timer.start(1500)

    def check_clock(self):
        try:
            current = clock_settings()
            if current is not None and current != self.clock:
                reload_yasb()
                self.clock = current
        except (OSError, subprocess.SubprocessError):
            logging.exception("Could not refresh YASB after a Windows time zone change")

    def on_resume(self):
        self.on_time_change()
        # Windows can send both automatic-resume and user-resume notifications.
        # Coalesce them and allow the network adapter time to reconnect.
        if not self.resume_timer.isActive() and time.monotonic() - self.last_started >= 60:
            self.resume_timer.start(8000)

    def refresh(self):
        if self.running or time.monotonic() - self.last_started < 60:
            return
        self.running = True
        self.last_started = time.monotonic()

        def run():
            try:
                result = update_context(self.config_dir)
            except Exception:
                logging.exception("Location/weather refresh failed; keeping the last known settings")
                result = None
            self.finished.emit(result)
        threading.Thread(target=run, daemon=True).start()

    def _finished(self, location):
        self.running = False
