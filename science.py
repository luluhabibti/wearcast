
import streamlit as st
import pandas as pd
from pathlib import Path


# ==================================================
# 1. LOAD HISTORICAL WEATHER DATA
# ==================================================

DATA_PATH = Path(__file__).parent / "data" / "chicago_weather.csv"


@st.cache_data
def load_historical_data():

    df = pd.read_csv(DATA_PATH)

    df["time"] = pd.to_datetime(df["time"])

    df = df.sort_values("time")

    df["date"] = df["time"].dt.date

    df["temperature_difference"] = (
        df["apparent_temperature"] - df["temperature_2m"]
    )

    return df


# ==================================================
# 2. RESEARCH DASHBOARD
# ==================================================

def show_science():

    st.title("The science of getting dressed.")

    st.write(
        "Exploring the relationship between weather, "
        "human thermal comfort, and everyday clothing decisions."
    )

    st.caption(
        "Historical weather analysis | Chicago, Illinois"
    )

    # Load dataset

    try:
        df = load_historical_data()

    except Exception as error:

        st.error(
            "The historical weather dataset could not be loaded."
        )

        st.write(error)

        return

    st.divider()

    # ==================================================
    # 3. RESEARCH OVERVIEW
    # ==================================================

    st.subheader("01. Our research at a glance.")

    total_hours = len(df)

    total_days = df["date"].nunique()

    significant_hours = (
        df["temperature_difference"].abs() >= 10
    ).sum()

    significant_percentage = (
        significant_hours / total_hours * 100
    )

    daily = df.groupby("date")["temperature_2m"].agg(
        ["min", "max"]
    )

    daily["range"] = daily["max"] - daily["min"]

    large_range_days = (daily["range"] >= 20).sum()

    large_range_percentage = (
        large_range_days / total_days * 100
    )

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Hourly observations",
            f"{total_hours:,}"
        )

        st.metric(
            "Hours with ≥10°F feels-like difference",
            f"{significant_percentage:.1f}%"
        )

    with col2:

        st.metric(
            "Days analyzed",
            total_days
        )

        st.metric(
            "Days with ≥20°F temperature range",
            f"{large_range_percentage:.1f}%"
        )

    st.caption(
        f"Dataset period: "
        f"{df['time'].min():%B %d, %Y} – "
        f"{df['time'].max():%B %d, %Y}"
    )

    # ==================================================
    # 4. RESEARCH METHODOLOGY
    # ==================================================

    st.divider()

    st.subheader("02. Research methodology.")

    st.write(
        "WearCast uses historical hourly weather data "
        "obtained from Open-Meteo for Chicago, Illinois. "
        "The dataset was analyzed using Python and pandas "
        "to identify weather patterns relevant to "
        "everyday clothing decisions."
    )

    with st.expander("Explore the dataset"):

        st.dataframe(df.head(20))

        st.write("Variables included:")

        st.markdown("""
- Actual temperature (°F)
- Apparent temperature (°F)
- Relative humidity (%)
- Wind speed (mph)
- Precipitation (inches)
- Date and time
""")

        st.write(
            "Missing values:",
            int(df.isna().sum().sum())
        )

        st.write(
            "Duplicate timestamps:",
            int(df["time"].duplicated().sum())
        )

        st.write(
            "Invalid humidity observations:",
            int(
                (
                    (df["relative_humidity_2m"] < 0) |
                    (df["relative_humidity_2m"] > 100)
                ).sum()
            )
        )

        st.write(
            "Negative wind speed observations:",
            int((df["wind_speed_10m"] < 0).sum())
        )

        st.write(
            "Negative precipitation observations:",
            int((df["precipitation"] < 0).sum())
        )

        st.write(
            "Data source: https://open-meteo.com/"
        )

    # ==================================================
    # 5. RESEARCH QUESTION ONE
    # ==================================================

    st.divider()

    st.subheader("03. When temperature isn't enough.")

    st.write(
        "Research question: How frequently does the "
        "apparent temperature differ from the actual "
        "temperature by at least 10°F?"
    )

    difference = df["temperature_difference"]

    colder_hours = int((difference <= -10).sum())

    hotter_hours = int((difference >= 10).sum())

    similar_hours = int((difference.abs() < 10).sum())

    col1, col2 = st.columns(2)

    col1.metric("Felt at least 10°F colder", colder_hours)

    col2.metric("Felt at least 10°F hotter", hotter_hours)

    temperature_counts = pd.DataFrame({

        "Condition": [
            "Felt colder by 10°F or more",
            "Felt hotter by 10°F or more",
            "Difference below 10°F"
        ],

        "Hours": [
            colder_hours,
            hotter_hours,
            similar_hours
        ]

    }).set_index("Condition")

    st.bar_chart(temperature_counts)

    st.write(
        f"Approximately {significant_percentage:.1f}% "
        "of hourly observations had a difference of "
        "at least 10°F between actual and apparent "
        "temperature."
    )

    st.markdown("**Explore actual vs. apparent temperature.**")

    selected_date = st.date_input(

        "Select a historical date",

        value=df["date"].min(),

        min_value=df["date"].min(),

        max_value=df["date"].max(),

        key="science_date"

    )

    selected_data = df[
        df["date"] == selected_date
    ].copy()

    temperature_chart = selected_data.set_index("time")[
        ["temperature_2m", "apparent_temperature"]
    ]

    temperature_chart = temperature_chart.rename(

        columns={
            "temperature_2m": "Actual temperature",
            "apparent_temperature": "Feels-like temperature"
        }

    )

    st.line_chart(temperature_chart)

    st.info(
        "How this informs WearCast: The recommendation "
        "algorithm prioritizes apparent temperature "
        "because actual temperature alone may not "
        "adequately describe outdoor thermal conditions."
    )

    # ==================================================
    # 6. RESEARCH QUESTION TWO
    # ==================================================

    st.divider()

    st.subheader("04. Dressing for a changing day.")

    st.write(
        "Research question: How frequently does the "
        "temperature change substantially throughout "
        "a single day?"
    )

    average_range = daily["range"].mean()

    col1, col2 = st.columns(2)

    col1.metric(
        "Average daily temperature range",
        f"{average_range:.2f}°F"
    )

    col2.metric(
        "Days with ≥20°F variation",
        int(large_range_days)
    )

    daily_chart = daily[["range"]].copy()

    daily_chart.index = pd.to_datetime(
        daily_chart.index
    )

    daily_chart = daily_chart.rename(

        columns={"range": "Daily temperature range"}

    )

    daily_chart["20°F threshold"] = 20

    st.line_chart(daily_chart)

    st.write(
        f"{large_range_percentage:.2f}% of observed "
        "days experienced a temperature range of "
        "at least 20°F."
    )

    st.info(
        "How this informs WearCast: When the forecast "
        "indicates a temperature range of at least "
        "20°F during the user's outing, the algorithm "
        "recommends removable clothing layers."
    )

    # ==================================================
    # 7. RESEARCH QUESTION THREE
    # ==================================================

    st.divider()

    st.subheader("05. Beyond temperature.")

    st.write(
        "Research question: How frequently do wind "
        "and precipitation occur independently "
        "or simultaneously?"
    )

    windy = df["wind_speed_10m"] >= 10

    wet = df["precipitation"] > 0

    wind_only = int((windy & ~wet).sum())

    precipitation_only = int((wet & ~windy).sum())

    both = int((windy & wet).sum())

    neither = int((~windy & ~wet).sum())

    conditions = pd.DataFrame({

        "Weather condition": [
            "Wind only",
            "Precipitation only",
            "Both",
            "Neither"
        ],

        "Hours": [
            wind_only,
            precipitation_only,
            both,
            neither
        ]

    }).set_index("Weather condition")

    st.bar_chart(conditions)

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Windy hours",
        f"{windy.mean() * 100:.1f}%"
    )

    col2.metric(
        "Precipitation hours",
        f"{wet.mean() * 100:.1f}%"
    )

    col3.metric(
        "Combined conditions",
        f"{both / total_hours * 100:.1f}%"
    )

    st.info(
        "How this informs WearCast: The algorithm "
        "incorporates wind-resistant and water-resistant "
        "clothing when relevant weather conditions "
        "are forecasted."
    )

    # ==================================================
    # 8. INTERACTIVE THRESHOLD EXPLORER
    # ==================================================

    st.divider()

    st.subheader("06. Explore the data yourself.")

    st.write(
        "Adjust the thresholds below to investigate "
        "how different definitions of weather conditions "
        "change the historical results."
    )

    temperature_threshold = st.slider(

        "Feels-like temperature difference (°F)",

        min_value=1,

        max_value=20,

        value=10

    )

    custom_difference = (
        difference.abs() >= temperature_threshold
    )

    st.metric(

        "Hours meeting your selected threshold",

        f"{custom_difference.sum():,}",

        f"{custom_difference.mean() * 100:.2f}% of hours",

        delta_color="off"

    )

    wind_threshold = st.slider(

        "Wind speed threshold (mph)",

        min_value=1,

        max_value=30,

        value=10

    )

    custom_wind = (
        df["wind_speed_10m"] >= wind_threshold
    )

    st.metric(

        "Hours meeting your wind threshold",

        f"{custom_wind.sum():,}",

        f"{custom_wind.mean() * 100:.2f}% of hours",

        delta_color="off"

    )

    daily_threshold = st.slider(

        "Daily temperature range threshold (°F)",

        min_value=5,

        max_value=35,

        value=20

    )

    custom_range = daily["range"] >= daily_threshold

    st.metric(

        "Days meeting your selected threshold",

        int(custom_range.sum()),

        f"{custom_range.mean() * 100:.2f}% of days",

        delta_color="off"

    )

    st.caption(
        "These sliders are for historical data exploration "
        "only. They do not modify the outfit recommendation "
        "algorithm."
    )

    # ==================================================
    # 9. SCIENTIFIC FOUNDATION
    # ==================================================

    st.divider()

    st.subheader("07. The science of thermal comfort.")

    st.write(
        "Thermal comfort is influenced by multiple "
        "environmental and individual factors, including "
        "air temperature, wind, humidity, clothing "
        "insulation, physical activity, and individual "
        "temperature sensitivity."
    )

    st.write(
        "Research examining clothing insulation and "
        "outdoor thermal comfort provides a scientific "
        "motivation for considering clothing choices "
        "alongside environmental conditions."
    )

    st.markdown(
        "[Effects of clothing's thermal insulation on "
        "outdoor thermal comfort and thermal sensation: "
        "A case study in Tehran, Iran]"
        "(https://doi.org/10.1016/j.scs.2023.104988)"
    )

    st.write(
        "WearCast applies these general principles "
        "through a rule-based recommendation system "
        "that combines weather conditions with personal "
        "temperature sensitivity and fashion preferences."
    )

    # ==================================================
    # 10. LIMITATIONS AND FUTURE DIRECTIONS
    # ==================================================

    st.divider()

    st.subheader("08. Limitations and future directions.")

    st.markdown("""
- Historical analysis is limited to Chicago and the
  selected observation period.

- Historical weather data may contain modeled estimates
  rather than direct measurements at every location.

- Thermal comfort differs between individuals.

- Clothing insulation is not directly measured.

- The recommendation thresholds are preliminary
  design choices, not clinically or experimentally
  validated cutoffs.

- Weather forecasts contain uncertainty.

- User feedback is collected but does not currently
  retrain the recommendation algorithm.

- Future versions could incorporate physical activity,
  sun exposure, measured clothing insulation, and
  systematic user feedback.
""")

    st.write(
        "WearCast is an exploratory, evidence-informed "
        "decision-support tool rather than a scientifically "
        "validated predictor of individual thermal comfort."
    )

    # ==================================================
    # 11. DATA DOWNLOAD
    # ==================================================

    st.divider()

    st.subheader("09. Research transparency.")

    st.write(
        "Download the original historical dataset "
        "to independently explore the weather patterns "
        "behind WearCast."
    )

    st.download_button(

        label="Download historical weather dataset",

        data=DATA_PATH.read_bytes(),

        file_name="chicago_weather.csv",

        mime="text/csv"

    )

    st.caption(
        "WearCast | Where data meets everyday decisions."
    )
