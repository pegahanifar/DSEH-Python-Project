"""Data input/output: download daily weather from Open-Meteo and cache it as CSV."""

from pathlib import Path

import pandas as pd
import requests

API_URL = "https://archive-api.open-meteo.com/v1/archive"

# Daily variables requested from the API
DAILY_VARIABLES = [
    "temperature_2m_max",
    "temperature_2m_min",
    "temperature_2m_mean",
    "precipitation_sum",
]

# City name -> (latitude, longitude)
CITIES = {
    "Milan": (45.46, 9.19),
    "Rome": (41.89, 12.48),
    "London": (51.51, -0.13),
    "Madrid": (40.42, -3.70),
    "Berlin": (52.52, 13.41),
}

DEFAULT_START = "1950-01-01"
DEFAULT_END = "2024-12-31"

# data/ folder at the root of the project
DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def fetch_city(city, start=DEFAULT_START, end=DEFAULT_END, timeout=60):
    """Download daily weather data for one city from the Open-Meteo Archive API.

    Parameters
    ----------
    city : str
        Name of the city (must be a key of ``CITIES``).
    start, end : str
        First and last day, in ``YYYY-MM-DD`` format.
    timeout : int
        Seconds to wait for the server before giving up.

    Returns
    -------
    pandas.DataFrame
        One row per day with columns ``date``, ``city`` and the weather variables.

    Raises
    ------
    ValueError
        If the city is unknown.
    RuntimeError
        If the request fails or the response has an unexpected format.
    """
    if city not in CITIES:
        raise ValueError(f"Unknown city '{city}'. Choose one of: {list(CITIES)}")

    lat, lon = CITIES[city]
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": start,
        "end_date": end,
        "daily": ",".join(DAILY_VARIABLES),
        "timezone": "Europe/Berlin",
    }

    try:
        response = requests.get(API_URL, params=params, timeout=timeout)
        response.raise_for_status()
        payload = response.json()
    except requests.exceptions.RequestException as err:
        raise RuntimeError(f"Could not download data for {city}: {err}") from err
    except ValueError as err:
        raise RuntimeError(f"Invalid JSON received for {city}") from err

    if "daily" not in payload:
        reason = payload.get("reason", "missing 'daily' field")
        raise RuntimeError(f"Unexpected API response for {city}: {reason}")

    df = pd.DataFrame(payload["daily"])
    df = df.rename(columns={"time": "date"})
    df.insert(1, "city", city)
    return df


def cache_path(city, data_dir=DATA_DIR):
    """Return the path of the local CSV file used to cache a city's data."""
    return Path(data_dir) / f"{city.lower()}.csv"


def load_city(city, start=DEFAULT_START, end=DEFAULT_END, data_dir=DATA_DIR,
              refresh=False):
    """Load a city's data from the local CSV cache, downloading it if needed.

    Parameters
    ----------
    city : str
        Name of the city.
    start, end : str
        Date range used when downloading.
    data_dir : str or Path
        Folder where CSV files are stored.
    refresh : bool
        If True, ignore the cache and download again.

    Returns
    -------
    pandas.DataFrame
        Raw daily data for the city.
    """
    path = cache_path(city, data_dir)

    if path.exists() and not refresh:
        try:
            return pd.read_csv(path)
        except (pd.errors.ParserError, pd.errors.EmptyDataError):
            print(f"Cache file {path} is corrupted, downloading again.")

    df = fetch_city(city, start, end)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return df


def load_all_cities(cities=None, start=DEFAULT_START, end=DEFAULT_END,
                    data_dir=DATA_DIR, refresh=False):
    """Load several cities and stack them in a single DataFrame.

    Cities that fail to download are skipped with a warning message,
    so one network error does not stop the whole analysis.

    Parameters
    ----------
    cities : list of str, optional
        Cities to load. Defaults to all cities in ``CITIES``.
    start, end, data_dir, refresh
        Passed to :func:`load_city`.

    Returns
    -------
    pandas.DataFrame
        Raw daily data for all cities (long format).
    """
    if cities is None:
        cities = list(CITIES)

    frames = []
    for city in cities:
        try:
            frames.append(load_city(city, start, end, data_dir, refresh))
        except RuntimeError as err:
            print(f"Warning: {err}")

    if not frames:
        raise RuntimeError("No data could be loaded for any city.")
    return pd.concat(frames, ignore_index=True)
