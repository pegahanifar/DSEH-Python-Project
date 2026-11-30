"""Statistical analysis with numpy and scipy."""

import numpy as np
import pandas as pd
from scipy import stats


def temperature_trend(yearly, city, column="tmean"):
    """Fit a linear trend to the yearly values of one city.

    Uses ``scipy.stats.linregress`` (ordinary least squares).

    Parameters
    ----------
    yearly : pandas.DataFrame
        Output of :func:`weather.processing.yearly_summary`.
    city : str
        City to analyse.
    column : str
        Variable to analyse (default: mean temperature).

    Returns
    -------
    dict
        slope per year, slope per decade, intercept, r squared and p-value.
    """
    data = yearly[yearly["city"] == city]
    result = stats.linregress(data["year"], data[column])
    return {
        "city": city,
        "slope_per_year": result.slope,
        "slope_per_decade": result.slope * 10,
        "intercept": result.intercept,
        "r_squared": result.rvalue ** 2,
        "p_value": result.pvalue,
    }


def trends_by_city(yearly, column="tmean"):
    """Compute the linear trend for every city and return a table."""
    rows = [temperature_trend(yearly, c, column) for c in yearly["city"].unique()]
    return pd.DataFrame(rows).set_index("city").round(4)


def yearly_anomalies(yearly, base_start=1961, base_end=1990):
    """Compute yearly temperature anomalies against a reference period.

    The anomaly is the difference between a year's mean temperature and the
    average of the reference period (1961-1990 is the standard WMO period).

    Returns
    -------
    pandas.DataFrame
        ``yearly`` with an extra column ``anomaly``.
    """
    yearly = yearly.copy()
    base = yearly[(yearly["year"] >= base_start) & (yearly["year"] <= base_end)]
    baseline = base.groupby("city")["tmean"].mean()
    yearly["anomaly"] = yearly["tmean"] - yearly["city"].map(baseline)
    return yearly


def count_extreme_days(df, heat_quantile=0.95, rain_quantile=0.99,
                       base_start=1961, base_end=1990):
    """Count hot days and heavy-rain days per city and year.

    Thresholds are city specific: a hot day is a day whose maximum
    temperature is above the 95th percentile of that city in the reference
    period; a heavy-rain day is above the 99th percentile of rainy days.

    Returns
    -------
    pandas.DataFrame
        Columns: city, year, hot_days, heavy_rain_days.
    """
    base = df[(df["year"] >= base_start) & (df["year"] <= base_end)]

    heat_thr = base.groupby("city")["tmax"].quantile(heat_quantile)
    rainy = base[base["precip"] >= 1.0]
    rain_thr = rainy.groupby("city")["precip"].quantile(rain_quantile)

    out = df[["city", "year"]].copy()
    out["hot_days"] = (df["tmax"] > df["city"].map(heat_thr)).astype(int)
    out["heavy_rain_days"] = (df["precip"] > df["city"].map(rain_thr)).astype(int)

    return out.groupby(["city", "year"]).sum().reset_index()


def compare_cities(df):
    """Return summary statistics of each city for a quick comparison.

    Returns
    -------
    pandas.DataFrame
        Mean temperature, standard deviation, record max/min and mean yearly
        precipitation for each city.
    """
    yearly_precip = df.groupby(["city", "year"])["precip"].sum()
    table = df.groupby("city").agg(
        mean_temp=("tmean", "mean"),
        std_temp=("tmean", "std"),
        record_max=("tmax", "max"),
        record_min=("tmin", "min"),
    )
    table["mean_yearly_precip"] = yearly_precip.groupby("city").mean()
    return table.round(2)


def moving_average(values, window=10):
    """Return the centred moving average of a 1-D array using numpy.

    Values at the edges, where the window is incomplete, are NaN.
    """
    values = np.asarray(values, dtype=float)
    result = np.full(values.shape, np.nan)
    if len(values) < window:
        return result
    kernel = np.ones(window) / window
    smooth = np.convolve(values, kernel, mode="valid")
    start = (window - 1) // 2
    result[start:start + len(smooth)] = smooth
    return result
