"""Data cleaning and reshaping with pandas."""

import pandas as pd

NUMERIC_COLUMNS = [
    "temperature_2m_max",
    "temperature_2m_min",
    "temperature_2m_mean",
    "precipitation_sum",
]

# Short, readable column names
RENAME = {
    "temperature_2m_max": "tmax",
    "temperature_2m_min": "tmin",
    "temperature_2m_mean": "tmean",
    "precipitation_sum": "precip",
}

SEASONS = {
    12: "Winter", 1: "Winter", 2: "Winter",
    3: "Spring", 4: "Spring", 5: "Spring",
    6: "Summer", 7: "Summer", 8: "Summer",
    9: "Autumn", 10: "Autumn", 11: "Autumn",
}


def clean_data(df):
    """Clean the raw daily data.

    Steps: convert dates, convert numbers, rename columns, remove duplicate
    days, fill short gaps in temperature by interpolation and missing
    precipitation with 0, and drop rows that are still incomplete.

    Parameters
    ----------
    df : pandas.DataFrame
        Raw data as returned by :func:`weather.data_io.load_all_cities`.

    Returns
    -------
    pandas.DataFrame
        Clean data sorted by city and date.
    """
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.rename(columns=RENAME)
    df = df.dropna(subset=["date"])
    df = df.drop_duplicates(subset=["city", "date"])
    df = df.sort_values(["city", "date"]).reset_index(drop=True)

    # Fill small gaps (max 3 days) inside each city's temperature series
    for col in ["tmax", "tmin", "tmean"]:
        df[col] = df.groupby("city")[col].transform(
            lambda s: s.interpolate(limit=3)
        )
    df["precip"] = df["precip"].fillna(0.0)

    return df.dropna(subset=["tmax", "tmin", "tmean"]).reset_index(drop=True)


def add_time_columns(df):
    """Add ``year``, ``month`` and ``season`` columns derived from ``date``."""
    df = df.copy()
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["season"] = df["month"].map(SEASONS)
    return df


def yearly_summary(df, min_days=360):
    """Aggregate daily data to one row per city and year.

    Incomplete years (fewer than ``min_days`` days, e.g. the current year)
    are removed so they do not bias the averages.

    Returns
    -------
    pandas.DataFrame
        Columns: city, year, tmean, tmax, tmin, precip (yearly total), n_days.
    """
    summary = (
        df.groupby(["city", "year"])
        .agg(
            tmean=("tmean", "mean"),
            tmax=("tmax", "mean"),
            tmin=("tmin", "mean"),
            precip=("precip", "sum"),
            n_days=("date", "count"),
        )
        .reset_index()
    )
    return summary[summary["n_days"] >= min_days].reset_index(drop=True)


def monthly_climatology(df, city):
    """Build a year x month table of mean temperature for one city.

    This wide table (pivot) is used for the heatmap.

    Returns
    -------
    pandas.DataFrame
        Index: year, columns: month (1-12), values: mean temperature.
    """
    city_df = df[df["city"] == city]
    return city_df.pivot_table(
        index="year", columns="month", values="tmean", aggfunc="mean"
    )
