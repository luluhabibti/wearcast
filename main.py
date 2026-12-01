
import streamlit as st
import requests
import pandas as pd

from datetime import datetime, time
from zoneinfo import ZoneInfo
from pathlib import Path
from science import show_science 

# =====================================
# 1. PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="WearCast",
    page_icon="👕",
    layout="centered"
)
page = st.sidebar.radio(
    "Explore WearCast",
    ["Outfit Planner", "Behind the Science"]
)

# =====================================
# 1A. LIVE WEATHER API
# =====================================

@st.cache_data(ttl=600)
def get_weather():

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": 41.8781,
        "longitude": -87.6298,

        "current": [
            "temperature_2m",
            "apparent_temperature",
            "relative_humidity_2m",
            "wind_speed_10m",
            "weather_code",
            "precipitation",
            "is_day"
        ],
        "hourly": [
    "temperature_2m",
    "apparent_temperature",
    "relative_humidity_2m",
    "wind_speed_10m",
    "precipitation_probability",
    "precipitation",
    "weather_code"
],
        
       
           


        "daily": [
            "temperature_2m_max",
            "temperature_2m_min",
            "precipitation_probability_max"
        ],

        "temperature_unit": "fahrenheit",
        "wind_speed_unit": "mph",
        "precipitation_unit": "inch",
        "timezone": "America/Chicago",
        "forecast_days": 2
    }

    response = requests.get(
        url,
        params=params,
        timeout=15
    )

    response.raise_for_status()

    data = response.json()

    return data

# =====================================
# 1B. WEATHER CODE INTERPRETATION
# =====================================

def weather_description(code, is_day):

    clear_icon = "☀️" if is_day else "🌙"

    weather_codes = {
        0: ("Clear sky", clear_icon),
        1: ("Mainly clear", clear_icon),
        2: ("Partly cloudy", "🌤️" if is_day else "☁️"),
        3: ("Overcast", "☁️"),
        45: ("Foggy", "🌫️"),
        48: ("Rime fog", "🌫️"),
        51: ("Light drizzle", "🌦️"),
        53: ("Moderate drizzle", "🌦️"),
        55: ("Heavy drizzle", "🌧️"),
        56: ("Freezing drizzle", "🌧️"),
        57: ("Heavy freezing drizzle", "🌧️"),
        61: ("Light rain", "🌧️"),
        63: ("Moderate rain", "🌧️"),
        65: ("Heavy rain", "🌧️"),
        66: ("Freezing rain", "🌧️"),
        67: ("Heavy freezing rain", "🌧️"),
        71: ("Light snow", "🌨️"),
        73: ("Moderate snow", "🌨️"),
        75: ("Heavy snow", "❄️"),
        77: ("Snow grains", "❄️"),
        80: ("Light rain showers", "🌦️"),
        81: ("Rain showers", "🌧️"),
        82: ("Heavy rain showers", "🌧️"),
        85: ("Snow showers", "🌨️"),
        86: ("Heavy snow showers", "❄️"),
        95: ("Thunderstorm", "⛈️"),
        96: ("Thunderstorm with hail", "⛈️"),
        99: ("Severe thunderstorm with hail", "⛈️")
    }

    return weather_codes.get(
        code,
        ("Unknown conditions", "🌡️")
    )

# =====================================
# 1C. PERSONALIZED THERMAL COMFORT
# =====================================

def adjust_temperature(feels_like, sensitivity):

    adjustments = {
        "I get cold easily": -5,
        "Neutral": 0,
        "I get hot easily": 5
    }

    adjusted_temperature = (
        feels_like + adjustments.get(sensitivity, 0)
    )

    return adjusted_temperature


def get_temperature_category(temperature):

    if temperature < 20:
        return "Extreme cold"

    elif temperature < 35:
        return "Very cold"

    elif temperature < 50:
        return "Cold"

    elif temperature < 60:
        return "Cool"

    elif temperature < 70:
        return "Mild"

    elif temperature < 80:
        return "Warm"

    elif temperature < 90:
        return "Hot"

    else:
        return "Extreme heat"

# =====================================
# 1D. CLOTHING DATABASE
# =====================================

OUTFITS = {

    "Streetwear": {

        "Extreme cold": [
            "Heavy insulated parka",
            "Thermal base layer and hoodie",
            "Fleece-lined cargo pants",
            "Insulated winter boots"
        ],

        "Very cold": [
            "Insulated puffer jacket",
            "Heavyweight hoodie",
            "Heavy cargo pants",
            "Winter boots"
        ],

        "Cold": [
            "Puffer or lined bomber jacket",
            "Hoodie",
            "Cargo pants",
            "High-top sneakers"
        ],

        "Cool": [
            "Light bomber jacket",
            "Long-sleeve graphic shirt",
            "Baggy jeans",
            "Sneakers"
        ],

        "Mild": [
            "Optional lightweight jacket",
            "Graphic T-shirt",
            "Relaxed-fit jeans",
            "Sneakers"
        ],

        "Warm": [
            "No outerwear needed",
            "Oversized T-shirt",
            "Lightweight cargos",
            "Sneakers"
        ],

        "Hot": [
            "No outerwear needed",
            "Breathable oversized T-shirt",
            "Loose shorts",
            "Breathable sneakers"
        ],

        "Extreme heat": [
            "No outerwear needed",
            "Lightweight loose T-shirt",
            "Breathable shorts",
            "Breathable footwear"
        ]
    },

    "Casual": {

        "Extreme cold": [
            "Heavy winter coat",
            "Thermal layer and wool sweater",
            "Insulated pants",
            "Winter boots"
        ],

        "Very cold": [
            "Winter coat",
            "Thick knit sweater",
            "Warm trousers",
            "Winter boots"
        ],

        "Cold": [
            "Warm jacket",
            "Knit sweater",
            "Jeans",
            "Closed-toe shoes"
        ],

        "Cool": [
            "Light jacket",
            "Long-sleeve shirt",
            "Jeans",
            "Sneakers"
        ],

        "Mild": [
            "Optional cardigan",
            "Cotton T-shirt",
            "Jeans",
            "Sneakers"
        ],

        "Warm": [
            "No outerwear needed",
            "Cotton T-shirt",
            "Lightweight trousers",
            "Sneakers"
        ],

        "Hot": [
            "No outerwear needed",
            "Linen shirt",
            "Lightweight shorts",
            "Sandals"
        ],

        "Extreme heat": [
            "No outerwear needed",
            "Loose breathable shirt",
            "Linen shorts",
            "Breathable footwear"
        ]
    },

    "Sporty": {

        "Extreme cold": [
            "Insulated technical parka",
            "Thermal base layer and fleece",
            "Thermal athletic pants",
            "Insulated winter boots"
        ],

        "Very cold": [
            "Insulated athletic jacket",
            "Thermal fleece",
            "Fleece-lined joggers",
            "Winter boots"
        ],

        "Cold": [
            "Insulated softshell jacket",
            "Fleece sweatshirt",
            "Thick joggers",
            "Athletic shoes"
        ],

        "Cool": [
            "Lightweight windbreaker",
            "Long-sleeve athletic top",
            "Joggers",
            "Trainers"
        ],

        "Mild": [
            "Optional track jacket",
            "Athletic T-shirt",
            "Lightweight joggers",
            "Trainers"
        ],

        "Warm": [
            "No outerwear needed",
            "Moisture-wicking T-shirt",
            "Athletic shorts",
            "Trainers"
        ],

        "Hot": [
            "No outerwear needed",
            "Breathable athletic top",
            "Running shorts",
            "Mesh trainers"
        ],

        "Extreme heat": [
            "No outerwear needed",
            "Lightweight athletic tank",
            "Breathable athletic shorts",
            "Mesh trainers"
        ]
    },

    "Minimalist": {

        "Extreme cold": [
            "Heavy insulated winter coat",
            "Thermal layer and wool knit",
            "Insulated tailored trousers",
            "Winter boots"
        ],

        "Very cold": [
            "Insulated long coat",
            "Heavy wool sweater",
            "Warm straight-leg trousers",
            "Leather winter boots"
        ],

        "Cold": [
            "Lined wool coat",
            "Knit sweater",
            "Tailored trousers",
            "Ankle boots"
        ],

        "Cool": [
            "Lightweight structured jacket",
            "Fine-knit sweater",
            "Straight-leg trousers",
            "Closed-toe shoes"
        ],

        "Mild": [
            "Optional lightweight cardigan",
            "Plain cotton T-shirt",
            "Tailored trousers",
            "Minimal sneakers"
        ],

        "Warm": [
            "No outerwear needed",
            "Plain lightweight T-shirt",
            "Linen trousers",
            "Minimal sneakers"
        ],

        "Hot": [
            "No outerwear needed",
            "Linen shirt",
            "Relaxed linen trousers",
            "Sandals"
        ],

        "Extreme heat": [
            "No outerwear needed",
            "Loose linen top",
            "Lightweight linen shorts",
            "Breathable footwear"
        ]
    }
}

# Weather protection by fashion aesthetic

PROTECTIVE_CLOTHING = {

    "Streetwear": {
        "cold_rain":
            "Water-resistant insulated puffer",
        "warm_rain":
            "Oversized technical rain shell",
        "wind":
            "Technical streetwear windbreaker",
        "shoes":
            "Weather-resistant high-tops or boots"
    },

    "Casual": {
        "cold_rain":
            "Insulated waterproof hooded coat",
        "warm_rain":
            "Everyday lightweight rain jacket",
        "wind":
            "Casual wind-resistant jacket",
        "shoes":
            "Water-resistant everyday boots"
    },

    "Sporty": {
        "cold_rain":
            "Insulated waterproof athletic jacket",
        "warm_rain":
            "Breathable technical rain shell",
        "wind":
            "Performance windbreaker",
        "shoes":
            "Weather-resistant trail shoes"
    },

    "Minimalist": {
        "cold_rain":
            "Structured insulated waterproof coat",
        "warm_rain":
            "Minimalist waterproof trench coat",
        "wind":
            "Clean-cut wind-resistant jacket",
        "shoes":
            "Water-resistant minimalist boots"
    }
}

# =====================================
# 1E. OUTFIT RECOMMENDATION ENGINE
# =====================================

def recommend_outfit(
    feels_like,
    sensitivity,
    style,
    layering_needed,
    wind_protection,
    precipitation_protection
):

    adjusted_temp = adjust_temperature(
        feels_like, sensitivity
    )

    category = get_temperature_category(
        adjusted_temp
    )

    outfit = OUTFITS[style][category].copy()

    accessories = []
    reasons = []

    reasons.append(
        f"The current feels-like temperature is "
        f"{feels_like:.1f}°F."
    )

    # Individual thermal sensitivity

    if sensitivity == "I get cold easily":

        reasons.append(
            "Your preference for additional warmth "
            "was considered."
        )

    elif sensitivity == "I get hot easily":

        reasons.append(
            "Your preference for lighter clothing "
            "was considered."
        )

    # Research finding: daily temperature changes

    if layering_needed:

        if outfit[0] == "No outerwear needed":

            accessories.append(
                "Packable lightweight layer"
            )

        else:

            accessories.append(
                "Removable layers"
            )

        reasons.append(
            "Today's temperature range is at least "
            "20°F, so adaptable layers are recommended."
        )

    # Research finding: wind and precipitation

  
    # Weather protection that preserves style

    protection = PROTECTIVE_CLOTHING[style]

    if precipitation_protection:

        if adjusted_temp < 50:

            outfit[0] = protection["cold_rain"]

        else:

            outfit[0] = protection["warm_rain"]

        outfit[3] = protection["shoes"]

        reasons.append(
            f"Precipitation protection was selected "
            f"to complement your {style.lower()} aesthetic."
        )

        if wind_protection:

            outfit[0] += " with wind protection"

            reasons.append(
                "Wind protection is also recommended "
                "during your outing."
            )

    elif wind_protection:

        if adjusted_temp < 50:

            outfit[0] += " (wind-resistant)"

        else:

            accessories.append(
                protection["wind"]
            )

        reasons.append(
            "Wind speeds during your outing "
            "reach at least 10 mph."
        )


    # Additional temperature-based accessories

    if category in ["Extreme cold", "Very cold"]:

        accessories.extend([
            "Gloves",
            "Warm hat",
            "Scarf",
            "Warm socks"
        ])

    elif category in ["Hot", "Extreme heat"]:

        accessories.extend([
            "Sunglasses",
            "Sun hat",
            "Water bottle"
        ])

    return {
        "category": category,
        "adjusted_temperature": adjusted_temp,
        "outfit": outfit,
        "accessories": accessories,
        "reasons": reasons
    }

# =====================================
# 1F. HOURLY WEATHER PROCESSING
# =====================================

def get_hourly_forecast(weather):

    hourly = pd.DataFrame(weather["hourly"])

    hourly["time"] = pd.to_datetime(
        hourly["time"]
    )

    return hourly

# =====================================
# 1G. PERSONALIZED FORECAST ANALYSIS
# =====================================

def analyze_outing(hourly, departure, returning):

    start_hour = pd.Timestamp(departure).floor("h")
    end_hour = pd.Timestamp(returning).floor("h")

    outing = hourly[
        (hourly["time"] >= start_hour)
        &
        (hourly["time"] <= end_hour)
    ].copy()

    if outing.empty:
        return None

    coldest = outing["apparent_temperature"].min()
    warmest = outing["apparent_temperature"].max()

    actual_low = outing["temperature_2m"].min()
    actual_high = outing["temperature_2m"].max()

    maximum_wind = outing["wind_speed_10m"].max()

    maximum_rain = outing[
        "precipitation_probability"
    ].max()

    temperature_range = actual_high - actual_low

    differences = (
        outing["apparent_temperature"]
        - outing["temperature_2m"]
    )

    significant_hours = (
        differences.abs() >= 10
    ).sum()

    windy_hours = (
        outing["wind_speed_10m"] >= 10
    )

    wet_hours = (
        (outing["precipitation_probability"] >= 50)
        |
        (outing["precipitation"] > 0)
    )

    return {
        "forecast": outing,

        "departure_temp":
            outing["apparent_temperature"].iloc[0],

        "return_temp":
            outing["apparent_temperature"].iloc[-1],

        "coldest": coldest,
        "warmest": warmest,

        "temperature_range": temperature_range,

        "maximum_wind": maximum_wind,
        "maximum_rain": maximum_rain,

        "significant_hours": significant_hours,

        "layering_needed":
            temperature_range >= 20,

        "wind_protection":
            bool(windy_hours.any()),

        "precipitation_protection":
            bool(wet_hours.any()),

        "combined_conditions":
            bool((windy_hours & wet_hours).any())
    }


# ==================================================
# 1H. CLOTHING IMAGE LIBRARY
# ==================================================

IMAGE_DIR = Path(__file__).parent / "images"

def get_clothing_image(item):

    item = item.lower()
    item = item.replace("-", " ")

    image_map = {

        # OUTERWEAR
        "rain jacket": "rain_jacket.jpg",
        "rain shell": "rain_jacket.jpg",
        "technical shell": "rain_jacket.jpg",
        "waterproof shell": "rain_jacket.jpg",
        "denim jacket": "denim_jacket.jpg",
        "track jacket": "track_jacket.jpg",
        "wool coat": "wool_coat.jpg",
        "puffer": "puffer.jpg",

        # TOPS
        "zip up hoodie": "zip_hoodie.jpg",
        "zip hoodie": "zip_hoodie.jpg",
        "graphic t shirt": "graphic_tee.jpg",
        "graphic tee": "graphic_tee.jpg",
        "athletic tee": "athletic_tee.jpg",
        "athletic shirt": "athletic_tee.jpg",
        "performance tee": "athletic_tee.jpg",
        "moisture wicking shirt": "athletic_tee.jpg",
        "button down": "button_down.jpg",
        "button up": "button_down.jpg",
        "turtleneck": "turtleneck.jpg",
        "cardigan": "cardigan.jpg",
        "sweatshirt": "sweatshirt.jpg",
        "flannel": "flannel.jpg",
        "fleece": "fleece.jpg",
        "hoodie": "hoodie.jpg",
        "sweater": "sweater.jpg",
        "t shirt": "tee.jpg",
        "tee": "tee.jpg",

        # BOTTOMS
        "cargo": "cargo.jpg",
        "sweatpants": "sweatpants.jpg",
        "joggers": "joggers.jpg",
        "trousers": "trousers.jpg",
        "chinos": "chinos.jpg",
        "jeans": "jeans.jpg",
        "shorts": "shorts.jpg",

        # FOOTWEAR
        "high top": "high_top.jpg",
        "running shoes": "runners.jpg",
        "athletic shoes": "runners.jpg",
        "trainers": "runners.jpg",
        "loafers": "loafers.jpg",
        "boots": "boots.jpg",
        "sneakers": "sneakers.jpg",

        # ACCESSORIES
        "beanie": "beanie.jpg",
        "knit hat": "beanie.jpg",
        "scarf": "scarf.jpg",
        "baseball cap": "cap.jpg",
        "cap": "cap.jpg",
        "belt": "belt.jpg",
    }

    for keyword, filename in image_map.items():

        if keyword in item:

            image_path = IMAGE_DIR / filename

            if image_path.exists():
                return str(image_path)

    return None


# =====================================
# 2. WEBSITE STYLING (CSS)
# =====================================

st.markdown("""
<style>

    /* Main website background */
    .stApp {
        background-color: #F4F1EB;
        color: #333D35;
    }

    /* Main content area */
    .block-container {
        max-width: 850px;
        padding-top: 3rem;
        padding-bottom: 3rem;
    }

    /* Headings */
    h1, h2, h3 {
        color: #333D35 !important;
        font-family: Georgia, serif;
    }

    /* Regular text */
    p, label {
        color: #536052 !important;
    }

    /* Header background */
    [data-testid="stHeader"] {
        background-color: #F4F1EB;
    }

    /* WearCast logo */
    .logo {
        font-family: Georgia, serif;
        font-size: 38px;
        font-weight: bold;
        letter-spacing: -2px;
        color: #333D35;
    }

    /* Small text */
    .eyebrow {
        font-size: 11px;
        letter-spacing: 3px;
        color: #6C736A;
        text-transform: uppercase;
    }

    /* Main tagline */
    .tagline {
        font-family: Georgia, serif;
        font-size: 38px;
        color: #333D35;
        margin-top: 8px;
        margin-bottom: 8px;
    }

    /* Weather dashboard */
    .weather-card {
        background-color: #DCE5DC;
        border-radius: 22px;
        padding: 28px;
        margin-top: 24px;
        margin-bottom: 30px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 20px;
    }

    .temperature {
        font-size: 64px;
        font-weight: 400;
        color: #263E30;
        line-height: 1.2;
    }

    .weather-details {
        text-align: right;
        font-size: 15px;
        color: #435A49;
        line-height: 1.9;
    }

    /* Dropdown menus */
    div[data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        color: #333D35 !important;
        border: 1px solid #D6D9CE;
        border-radius: 10px;
    }

    /* Main button */
    .stButton > button {
        background-color: #3D5846;
        color: white !important;
        border: none;
        border-radius: 10px;
        width: 100%;
        padding: 14px;
        font-size: 16px;
        font-weight: 500;
    }

    /* Button text */
    .stButton > button p {
        color: white !important;
    }

    /* Button hover effect */
    .stButton > button:hover {
        background-color: #2C4234;
        color: white !important;
    }

    /* Footer */
    .footer {
        text-align: center;
        color: #747B70;
        font-size: 11px;
        letter-spacing: 1px;
        margin-top: 50px;
        padding: 20px;
        border-top: 1px solid #D6D9CE;
    }

/* Outfit recommendation cards */

.outfit-card {
    background-color: #E5E0D7;
    border-radius: 18px;
    padding: 24px;
    min-height: 155px;
    margin-bottom: 15px;
}

.outfit-number {
    font-size: 11px;
    letter-spacing: 2px;
    color: #6C736A;
    text-transform: uppercase;
}

.outfit-item {
    font-family: Georgia, serif;
    font-size: 23px;
    color: #333D35;
    margin-top: 12px;
}

.outfit-icon {
    font-size: 30px;
    margin-top: 8px;
}

.outfit-tag {
    display: inline-block;
    background-color: #DCE5DC;
    color: #3D5846;
    border-radius: 20px;
    padding: 7px 14px;
    font-size: 12px;
    margin-right: 6px;
    margin-bottom: 8px;
}

</style>
""", unsafe_allow_html=True)
if page == "Behind the Science":
    show_science()
    st.stop()
# =====================================
# 3. WEBSITE HEADER
# =====================================

st.markdown(
    '<div class="logo">wearcast.</div>',
    unsafe_allow_html=True
)

st.divider()

st.markdown(
    '<div class="eyebrow">Chicago, Illinois</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="tagline">Dress for your day.</div>',
    unsafe_allow_html=True
)

st.write("Thoughtfully dressed. Whatever the weather.")



# =====================================
# 4. LIVE WEATHER DASHBOARD
# =====================================

try:

    weather = get_weather()

    current = weather["current"]
    daily = weather["daily"]

    temperature = current["temperature_2m"]
    feels_like = current["apparent_temperature"]
    wind_speed = current["wind_speed_10m"]
    humidity = current["relative_humidity_2m"]
    precipitation = current["precipitation"]
    weather_code = current["weather_code"]
    is_day = current["is_day"]

    high = daily["temperature_2m_max"][0]
    low = daily["temperature_2m_min"][0]

    rain_chance = daily[
        "precipitation_probability_max"
    ][0]

    description, icon = weather_description(
        weather_code, is_day
    )

    st.markdown(f"""
<div class="weather-card">
<div>
<div class="eyebrow">Today's weather</div>
<div class="temperature">{temperature:.0f}°F</div>
<div>Feels like {feels_like:.0f}°F</div>
</div>
<div class="weather-details">
<div style="font-size: 36px;">{icon}</div>
{description}<br>
Wind: {wind_speed:.0f} mph<br>
High: {high:.0f}°F · Low: {low:.0f}°F<br>
Humidity: {humidity:.0f}%<br>
Peak precipitation chance: {rain_chance:.0f}%
</div>
</div>
""", unsafe_allow_html=True)

    weather_time = current["time"].replace("T", " ")

    st.caption(
        f"Weather data valid at {weather_time} "
        f"Chicago time · Source: Open-Meteo"
    )

except (requests.RequestException, KeyError,
        TypeError, ValueError, IndexError):

    st.error(
        "Unable to retrieve weather data. "
        "Please check your internet connection "
        "and try again."
    )
    st.stop()

# =====================================
# 4A. DATA-DRIVEN WEATHER INSIGHTS
# =====================================

# Thresholds used in our historical analysis
TEMPERATURE_DIFFERENCE_THRESHOLD = 10
DAILY_RANGE_THRESHOLD = 20
WIND_THRESHOLD = 10

# Preliminary design threshold
PRECIPITATION_CHANCE_THRESHOLD = 50

# Calculate today's weather characteristics
temperature_difference = feels_like - temperature
daily_range = high - low

# Evaluate weather conditions
significant_difference = (
    abs(temperature_difference)
    >= TEMPERATURE_DIFFERENCE_THRESHOLD
)

layering_needed = (
    daily_range >= DAILY_RANGE_THRESHOLD
)

wind_protection = (
    wind_speed >= WIND_THRESHOLD
)

precipitation_protection = (
    rain_chance >= PRECIPITATION_CHANCE_THRESHOLD
    or precipitation > 0
)

# Display weather insights
st.header("What this means for your outfit.")

st.write(
    "Personalized weather insights informed by "
    "our historical Chicago weather analysis."
)

if significant_difference:

    if temperature_difference < 0:
        direction = "colder"
    else:
        direction = "hotter"

    st.info(
        f"🌡️ It feels {abs(temperature_difference):.1f}°F "
        f"{direction} than the actual temperature. "
        "Dress according to the feels-like temperature."
    )

    st.caption(
        "Our research found that actual and apparent "
        "temperatures differed by at least 10°F "
        "during 7.5% of recorded hours."
    )

if layering_needed:

    st.info(
        f"🧥 Today's temperature range is "
        f"{daily_range:.1f}°F. "
        "Consider removable layers to stay comfortable "
        "throughout the day."
    )

    st.caption(
        "Our research found that 16.78% of days "
        "had a temperature range of at least 20°F."
    )

if wind_protection and precipitation_protection:

    st.info(
        "🌧️ Wind and precipitation protection "
        "are recommended. Consider a wind-resistant, "
        "water-resistant outer layer and suitable footwear."
    )

    st.caption(
        "Wind of at least 10 mph and precipitation "
        "occurred together during 5.87% of recorded hours."
    )

elif wind_protection:

    st.info(
        f"💨 Wind speeds are currently "
        f"{wind_speed:.1f} mph. "
        "Consider wind-resistant outerwear."
    )

    st.caption(
        "Wind speeds reached at least 10 mph "
        "during 22.29% of recorded hours."
    )

elif precipitation_protection:

    st.info(
        "☔ Prepare for possible or ongoing precipitation. "
        "Consider water-resistant clothing "
        "and appropriate footwear."
    )

    st.caption(
        "Precipitation occurred during 16.8% "
        "of recorded hours."
    )

if not any([
    significant_difference,
    layering_needed,
    wind_protection,
    precipitation_protection
]):

    st.success(
        "None of our additional weather advisory "
        "thresholds have been reached."
    )

st.divider()

# =====================================
# 5A. PLAN YOUR DAY
# =====================================

st.header("Let's plan your day.")

st.write(
    "When will you be away from home? "
    "We'll recommend an outfit for those hours."
)

now = datetime.now(ZoneInfo("America/Chicago"))

outing_date = st.date_input(
    "What day are you planning for?",
    value=now.date(),
    min_value=now.date(),
    max_value=(
        pd.Timestamp(now.date())
        + pd.Timedelta(days=1)
    ).date()
)

col1, col2 = st.columns(2)

with col1:

    departure_time = st.time_input(
        "Leaving home",
        value=time(8, 0)
    )

with col2:

    return_time = st.time_input(
        "Returning home",
        value=time(18, 0)
    )

departure = datetime.combine(
    outing_date, departure_time
)

returning = datetime.combine(
    outing_date, return_time
)

if returning <= departure:

    st.warning(
        "Your return time must be after "
        "your departure time."
    )

    st.stop()

hourly = get_hourly_forecast(weather)

outing = analyze_outing(
    hourly,
    departure,
    returning
)

if outing is None:

    st.error("Forecast unavailable for these hours.")

    st.stop()

# =====================================
# 5B. YOUR PERSONALIZED FORECAST
# =====================================

st.subheader("Your day at a glance.")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Leaving home",
    f"{outing['departure_temp']:.0f}°F"
)

col2.metric(
    "Warmest feels-like",
    f"{outing['warmest']:.0f}°F"
)

col3.metric(
    "Returning home",
    f"{outing['return_temp']:.0f}°F"
)

st.caption(
    "All three temperatures above are "
    "forecasted feels-like temperatures."
)

forecast_chart = outing["forecast"].set_index(
    "time"
)

st.line_chart(
    forecast_chart[
        [
            "temperature_2m",
            "apparent_temperature"
        ]
    ]
)

st.write(
    f"Temperature range: "
    f"{outing['temperature_range']:.1f}°F"
)

st.write(
    f"Maximum wind speed: "
    f"{outing['maximum_wind']:.1f} mph"
)

st.write(
    f"Peak precipitation probability: "
    f"{outing['maximum_rain']:.0f}%"
)

if outing["layering_needed"]:

    st.info(
        "Your outing includes a temperature "
        "range of at least 20°F. "
        "Removable layers are recommended."
    )

if outing["significant_hours"] > 0:

    st.info(
        f"During {outing['significant_hours']} "
        "hourly forecast entries, the actual and "
        "feels-like temperatures differ "
        "by at least 10°F."
    )

if outing["combined_conditions"]:

    st.info(
        "Wind and possible precipitation overlap "
        "during your outing. Consider combined "
        "wind and moisture protection."
    )

# =====================================
# 5. PERSONALIZATION
# =====================================

st.header("Personalize your outfit.")

st.write("Because comfort looks different on everyone.")

col1, col2 = st.columns(2)

with col1:
    style = st.selectbox(
        "Your aesthetic",
        ["Streetwear", "Casual", "Sporty", "Minimalist"]
    )

with col2:
    sensitivity = st.selectbox(
        "Temperature sensitivity",
        ["I get cold easily", "Neutral", "I get hot easily"]
    )


if st.button("Generate my outfit"):

    recommendation = recommend_outfit(
        outing["coldest"],
        sensitivity,
        style,
        outing["layering_needed"],
        outing["wind_protection"],
        outing["precipitation_protection"]
)
    st.session_state["recommendation"] = recommendation

    st.session_state["outfit_context"] = {
        "style": style,
        "sensitivity": sensitivity,
        "coldest": outing["coldest"],
        "warmest": outing["warmest"],
        "wind": outing["maximum_wind"],
        "rain": outing["maximum_rain"],
        "date": str(outing_date)
    }
if "recommendation" in st.session_state:

    recommendation = st.session_state[
        "recommendation"
    ]
    st.divider()

    st.markdown(
        '<div class="eyebrow">'
        'Your personalized edit'
        '</div>',
        unsafe_allow_html=True
    )

    st.header("Today's outfit.")

    st.write(
        "Curated for your style, your comfort, "
        "and today's weather."
    )

    category = recommendation["category"]

    st.markdown(f"""
<span class="outfit-tag">{style}</span>
<span class="outfit-tag">{sensitivity}</span>
<span class="outfit-tag">{category}</span>
""", unsafe_allow_html=True)

    outfit = recommendation["outfit"]

    labels = [
        "Outerwear",
        "Top",
        "Bottoms",
        "Footwear"
    ]

    icons = ["🧥", "👕", "👖", "👟"]

    for row in range(2):

        columns = st.columns(2)

        for column in range(2):

            index = row * 2 + column

            with columns[column]:
                                image = get_clothing_image(
                    outfit[index]
                )

            if image:
                    st.image(
                        image,
                        use_container_width=True
                    )

                    st.markdown(f"""
<div class="outfit-card">
<div class="outfit-number">
0{index + 1} / {labels[index]}
</div>
<div class="outfit-icon">{icons[index]}</div>
<div class="outfit-item">{outfit[index]}</div>
</div>
""", unsafe_allow_html=True)

    if recommendation["accessories"]:

       
 # Display recommended accessories
        if recommendation["accessories"]:

            st.subheader("Complete your look.")
        st.caption("Accessories selected for your day's conditions.")

        accessories = recommendation["accessories"]

        for start in range(0, len(accessories), 3):

            columns = st.columns(3)

            for index, accessory in enumerate(
                accessories[start:start + 3]
            ):

                with columns[index]:

                    image = get_clothing_image(accessory)

                    if image:
                        st.image(
                            image,
                            use_container_width=True
                        )

                    st.markdown(f"""
<div class="outfit-card">
<div class="outfit-item">{accessory}</div>
</div>
""", unsafe_allow_html=True)


    st.subheader("Why this outfit?")

    for reason in recommendation["reasons"]:

        st.write(f"• {reason}")

    st.caption(
        "Recommendations are based on live weather, "
        "historical Chicago weather analysis, and "
        "your individual preferences."
    )


# =====================================
# 6. WEBSITE FOOTER
# =====================================

st.markdown("""
<div class="footer">
    WEARCAST © 2026<br>
    Designed for the way you feel.
</div>
""", unsafe_allow_html=True)

# =====================================
# 7. PERSONAL COMFORT FEEDBACK
# =====================================

if "recommendation" in st.session_state:

    st.divider()

    st.header("How did your outfit feel?")

    st.write(
        "After wearing your recommended outfit, "
        "tell us about your experience."
    )

    with st.form("comfort_feedback"):

        comfort = st.radio(
            "How comfortable were you?",
            [
                "Much too cold",
                "A little cold",
                "Comfortable",
                "A little warm",
                "Much too warm"
            ],
            index=2
        )

        style_rating = st.radio(
            "Did the outfit match your style?",
            ["Yes", "Somewhat", "No"]
        )

        submitted = st.form_submit_button(
            "Submit feedback"
        )

        if submitted:

            context = st.session_state[
                "outfit_context"
            ]

            feedback = {
                "timestamp":
                    datetime.now().isoformat(),

                **context,

                "comfort": comfort,
                "style_rating": style_rating
            }

            feedback_df = pd.DataFrame(
                [feedback]
            )

            feedback_path = (
                Path(__file__).parent
                / "feedback.csv"
            )

            feedback_df.to_csv(
                feedback_path,
                mode="a",
                header=not feedback_path.exists(),
                index=False
            )

            st.success(
                "Thank you for sharing your experience!"
            )
