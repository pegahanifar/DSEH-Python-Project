"""Weather Report package: download, clean, analyse and plot historical weather data."""

from weather.data_io import CITIES, load_city, load_all_cities
from weather.processing import clean_data, add_time_columns, yearly_summary, monthly_climatology
from weather.analysis import (
    temperature_trend,
    trends_by_city,
    yearly_anomalies,
    count_extreme_days,
    compare_cities,
)

__all__ = [
    "CITIES",
    "load_city",
    "load_all_cities",
    "clean_data",
    "add_time_columns",
    "yearly_summary",
    "monthly_climatology",
    "temperature_trend",
    "trends_by_city",
    "yearly_anomalies",
    "count_extreme_days",
    "compare_cities",
]
