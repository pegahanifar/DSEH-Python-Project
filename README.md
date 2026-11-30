# Weather Report: Climate Trends in European Cities (1950 - today)

Project for the course **Coding for Data Science and Data Management** (Python part),
University of Milan. Trace 2: *Weather Report*.

## Description

The project downloads historical **daily** weather data for five European cities
(Milan, Rome, London, Madrid, Berlin) from 1950 to 2024 and analyses how the
climate has changed:

- **Temperature trends**: yearly mean temperature and a linear trend
  (°C per decade) computed with `scipy.stats.linregress`.
- **Anomalies**: difference of each year from the 1961-1990 reference period.
- **Extreme events**: number of hot days (above the 95th percentile of max
  temperature) and heavy-rain days (above the 99th percentile of rainy days)
  per year and per decade.
- **Seasonal patterns**: year x month heatmap and seasonal box plots.
- **City comparison**: summary statistics for each city.

Results are shown in a Jupyter notebook and in an interactive **Streamlit** app.

## Data source

[Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api)
(`https://archive-api.open-meteo.com/v1/archive`), based on the ERA5 reanalysis.
It is free and needs no API key. Variables used: `temperature_2m_max`,
`temperature_2m_min`, `temperature_2m_mean`, `precipitation_sum`.

The first run downloads the data and saves one CSV per city in `data/`
(local cache, not committed to Git). Later runs read the CSV files.

## Project structure

```
weather-report/
├── app.py                  # Streamlit app
├── notebooks/
│   └── analysis.ipynb      # Exploratory analysis notebook
├── src/
│   └── weather/
│       ├── __init__.py
│       ├── data_io.py      # API download, error handling, CSV cache
│       ├── processing.py   # Cleaning and reshaping (pandas)
│       ├── analysis.py     # Trends, anomalies, extremes (numpy, scipy)
│       └── visualization.py# Plots (matplotlib, seaborn)
├── data/                   # Cached CSV files (ignored by Git)
├── requirements.txt
├── .gitignore
└── README.md
```

The app and the notebook **import the `weather` package**; the logic is
written only once, in `src/weather/`.

## Libraries

| Library | Used for |
|---|---|
| requests | Calling the Open-Meteo API |
| pandas | Loading, cleaning, grouping and pivoting data |
| numpy | Numerical operations, moving average |
| scipy | Linear regression (`scipy.stats.linregress`) |
| matplotlib, seaborn | Plots |
| streamlit | Interactive web app |
| jupyter | Notebook |

## Setup

Requires Python 3.10 or newer.

```bash
git clone <this-repository-url>
cd weather-report

python -m venv venv
# macOS / Linux
source venv/bin/activate
# Windows
venv\Scripts\activate

pip install -r requirements.txt
```

## How to run

**Streamlit app**

```bash
streamlit run app.py
```

The app opens in the browser. Use the sidebar to choose cities and years.

**Notebook**

```bash
jupyter notebook notebooks/analysis.ipynb
```

Then run all cells (*Kernel > Restart & Run All*).

> The first run needs an internet connection and takes about a minute to
> download the data. To download again, delete the files in `data/`.

## Main findings

- All five cities show a clear warming trend since 1950, stronger after 1980.
- The most recent years have the largest positive anomalies compared with 1961-1990.
- Hot days have become more frequent in recent decades.
- Heavy-rain days show a weaker and less regular change than temperature.

## Author

Peg, University of Milan
