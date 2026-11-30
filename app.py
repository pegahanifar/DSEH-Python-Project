"""Streamlit dashboard for the Weather Report project.

Run with:  streamlit run app.py
"""

import sys
from pathlib import Path

import streamlit as st

# Make the package in src/ importable without installing it
sys.path.insert(0, str(Path(__file__).parent / "src"))

from weather import (  # noqa: E402
    CITIES,
    load_all_cities,
    clean_data,
    add_time_columns,
    yearly_summary,
    monthly_climatology,
    trends_by_city,
    yearly_anomalies,
    count_extreme_days,
    compare_cities,
)
from weather import visualization as viz  # noqa: E402


@st.cache_data(show_spinner="Loading weather data...")
def get_data(cities):
    """Load, clean and enrich the data once; Streamlit caches the result."""
    raw = load_all_cities(list(cities))
    return add_time_columns(clean_data(raw))


st.set_page_config(page_title="Weather Report", layout="wide")
st.title("Weather Report: European cities since 1950")
st.caption("Data: Open-Meteo Historical Weather API (ERA5 reanalysis)")

selected = st.sidebar.multiselect("Cities", list(CITIES), default=list(CITIES))
if not selected:
    st.warning("Please select at least one city.")
    st.stop()

try:
    daily = get_data(tuple(selected))
except RuntimeError as err:
    st.error(f"Could not load data: {err}")
    st.stop()

year_min, year_max = int(daily["year"].min()), int(daily["year"].max())
years = st.sidebar.slider("Years", year_min, year_max, (year_min, year_max))
daily = daily[daily["year"].between(*years)]

yearly = yearly_summary(daily)
trends = trends_by_city(yearly)

tab1, tab2, tab3, tab4 = st.tabs(
    ["Trends", "Anomalies & heatmap", "Extreme events", "City comparison"]
)

with tab1:
    st.subheader("Yearly mean temperature and linear trend")
    st.pyplot(viz.plot_yearly_temperature(yearly, trends))
    st.markdown("**Linear trend (scipy.stats.linregress)**")
    st.dataframe(trends)

with tab2:
    city = st.selectbox("City", selected)
    st.pyplot(viz.plot_anomalies(yearly_anomalies(yearly), city))
    st.pyplot(viz.plot_monthly_heatmap(monthly_climatology(daily, city), city))

with tab3:
    extremes = count_extreme_days(daily)
    st.pyplot(viz.plot_extremes(extremes, "hot_days"))
    st.pyplot(viz.plot_extremes(extremes, "heavy_rain_days"))
    st.caption("Thresholds: 95th percentile of max temperature and 99th "
               "percentile of rainy-day precipitation in 1961-1990, per city.")

with tab4:
    st.dataframe(compare_cities(daily))
    st.pyplot(viz.plot_seasonal_boxplot(daily))
