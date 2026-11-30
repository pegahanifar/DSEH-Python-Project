"""Plotting functions with matplotlib and seaborn.

Every function returns a matplotlib Figure, so it can be shown in a
notebook, saved to a file, or displayed in Streamlit with ``st.pyplot``.
"""

import matplotlib.pyplot as plt
import seaborn as sns

from weather.analysis import moving_average

sns.set_theme(style="whitegrid")

MONTH_LABELS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def plot_yearly_temperature(yearly, trends=None):
    """Line plot of yearly mean temperature for each city, with trend lines.

    Parameters
    ----------
    yearly : pandas.DataFrame
        Output of :func:`weather.processing.yearly_summary`.
    trends : pandas.DataFrame, optional
        Output of :func:`weather.analysis.trends_by_city`; if given, the
        fitted linear trend is drawn as a dashed line.
    """
    fig, ax = plt.subplots(figsize=(11, 5))
    palette = sns.color_palette("tab10", yearly["city"].nunique())

    for color, (city, data) in zip(palette, yearly.groupby("city")):
        ax.plot(data["year"], data["tmean"], color=color, alpha=0.8, label=city)
        if trends is not None and city in trends.index:
            t = trends.loc[city]
            ax.plot(data["year"], t["intercept"] + t["slope_per_year"] * data["year"],
                    color=color, linestyle="--", linewidth=1)

    ax.set_title("Yearly mean temperature (dashed = linear trend)")
    ax.set_xlabel("Year")
    ax.set_ylabel("Temperature (°C)")
    ax.legend(ncol=5, loc="upper left")
    fig.tight_layout()
    return fig


def plot_anomalies(anomalies, city):
    """Bar chart of yearly temperature anomalies (red = warmer, blue = colder)."""
    data = anomalies[anomalies["city"] == city]
    colors = ["tab:red" if a > 0 else "tab:blue" for a in data["anomaly"]]

    fig, ax = plt.subplots(figsize=(11, 4))
    ax.bar(data["year"], data["anomaly"], color=colors)
    ax.plot(data["year"], moving_average(data["anomaly"], 10),
            color="black", linewidth=2, label="10-year moving average")
    ax.axhline(0, color="grey", linewidth=0.8)
    ax.set_title(f"{city}: temperature anomaly vs 1961-1990")
    ax.set_xlabel("Year")
    ax.set_ylabel("Anomaly (°C)")
    ax.legend()
    fig.tight_layout()
    return fig


def plot_monthly_heatmap(climatology, city):
    """Heatmap of mean temperature by year (rows) and month (columns)."""
    fig, ax = plt.subplots(figsize=(8, 10))
    sns.heatmap(climatology, cmap="coolwarm", ax=ax,
                cbar_kws={"label": "Mean temperature (°C)"})
    ax.set_xticklabels(MONTH_LABELS, rotation=0)
    ax.set_title(f"{city}: monthly mean temperature")
    ax.set_xlabel("Month")
    ax.set_ylabel("Year")
    fig.tight_layout()
    return fig


def plot_extremes(extremes, column="hot_days"):
    """Plot the number of extreme days per decade for each city.

    Parameters
    ----------
    extremes : pandas.DataFrame
        Output of :func:`weather.analysis.count_extreme_days`.
    column : str
        ``"hot_days"`` or ``"heavy_rain_days"``.
    """
    data = extremes.copy()
    data["decade"] = (data["year"] // 10) * 10
    per_decade = data.groupby(["city", "decade"])[column].mean().reset_index()

    fig, ax = plt.subplots(figsize=(10, 5))
    sns.barplot(data=per_decade, x="decade", y=column, hue="city", ax=ax)
    title = "Hot days" if column == "hot_days" else "Heavy-rain days"
    ax.set_title(f"{title} per year (average by decade)")
    ax.set_xlabel("Decade")
    ax.set_ylabel("Days per year")
    fig.tight_layout()
    return fig


def plot_seasonal_boxplot(df):
    """Box plot of daily mean temperature by season for each city."""
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.boxplot(data=df, x="season", y="tmean", hue="city",
                order=["Winter", "Spring", "Summer", "Autumn"],
                showfliers=False, ax=ax)
    ax.set_title("Daily mean temperature by season")
    ax.set_xlabel("Season")
    ax.set_ylabel("Temperature (°C)")
    fig.tight_layout()
    return fig
