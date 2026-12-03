import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

from pathlib import Path


DATA_PATH= DATA_PATH = Path(__file__).parent.parent / "data" / \
    "data_clean_final" / "final_clean.csv"

st.markdown(
    """
    <style>
    [class*="st-key-box_style_"] {
        background-color: #FFFDF7;
        border-radius: 18px;
        padding: 20px;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.06);
    }
    </style>
    """,
    unsafe_allow_html=True
)

# defining GEO and SE variables

# GEO - facts about location
GEO_VARS={
    "distance_equator": "Distance from equator (° latitude)", 
    "area_sq_km": "Land area (km²)",
    "pop_density": "Population density (people per km²)",
    "forest_ratio": "Forest coverage (% of land area)",}

# SE - how people live (population is left out because it will show through size of the dot)
SOCIO_VARS = {
    "constant_gdp_capita": "GDP per capita (constant 2015 US$)",
    "hdi": "Human Development Index (0-1)",
    "life_expectancy": "Life expectancy at birth (years)",
    "unemployment_rate": "Adult unemployment rate (%)",
    "urban_pop_perc": "Urban population (% of total)",
    "median_age": "Median age (years)",
    "mean_edu_year": "Average years of schooling among adults",
    "pm2.5_pollution": "Air pollution, average annual PM2.5 exposure (µg/m³)" }

# removed secondary edu years: the variable described the offical length, not how eduacated people are

# after running the first trial:
# there were some skewed variables: few huge values, most small ones
# solution: show on a log scale so all countries get space

LOG_VARS = ["area_sq_km", "pop_density", "constant_gdp_capita"]

CONTINENTS = {
    "AF": "Africa",
    "AS": "Asia",
    "EU": "Europe",
    "NA": "North America",  
    "SA": "South America",
    "OC": "Oceania",
}

# NEW: premade questions (button text, x variable, y variable)
QUESTIONS = [
    ("Does latitude predict wealth?", "distance_equator", "constant_gdp_capita"),
    ("Does latitude predict age?", "distance_equator", "median_age"),
    ("Do forests mean cleaner air?", "forest_ratio", "pm2.5_pollution"),
]

# NEW: when a question is clicked, put its variables into the dropdowns
def ask(x_var, y_var):
    st.session_state["x_var"] = x_var
    st.session_state["y_var"] = y_var

# cacheing so the page doesn't have to constanly load

@st.cache_data
def load_data(path):
    """Read the dataset and return it as a DataFrame."""

    df = pd.read_csv(path, keep_default_na=False, na_values=[""])
    # NA remains text,so North America is not missing

    df["continent_name"] = df["continent"].map(CONTINENTS)
    return df


df = load_data(DATA_PATH)  # load data (from cache after the first time)

# page tittle

st.title("Does where you live predict how you live?")
st.caption("Start with a question or choose your own variables. "
           "Each dot is a country, sized by population.")

q_cols = st.columns(3)
for i, (text, qx, qy) in enumerate(QUESTIONS):
    with q_cols[i % 3]:
        st.button(text, key=f"q{i}", on_click=ask, args=(qx, qy),
                  use_container_width=True)
# container 1

with st.container(border=True, key="box_style_1"):
    col1, col2, col3 = st.columns(3)

# dropdown 1 - GEO
with col1:
     x = st.selectbox( "Geography (x-axis)",options=list(GEO_VARS.keys()),
                      format_func=GEO_VARS.get,key="x_var")

# dropdown 2 - SOCIOECON
with col2:
        y = st.selectbox("Socioeconomic (y-axis)", options=list(SOCIO_VARS.keys()),
            format_func=SOCIO_VARS.get, key="y_var")
        

# dropdown 3 - YEARS
years = sorted(df["year"].unique())
with col3:
        year = st.select_slider("Choose a year",options=years,
            value=2020 if 2020 in years else years[-1],) 
        # slider starting point



# keep one year, and only countries that have x, y AND population
data = df[df["year"] == year].dropna(subset=[x, y, "population"])

# should x or y use a log scale?
log_x = x in LOG_VARS  
log_y = y in LOG_VARS

# log of 0 or negative numbers is impossible, so drop those rows
if log_x:
    data = data[data[x] > 0]
if log_y:
    data = data[data[y] > 0]

# the values used for trend line and correlation:
# logged if the axis is logged, otherwise the normal values
x_vals = np.log10(data[x]) if log_x else data[x]
y_vals = np.log10(data[y]) if log_y else data[y]

# container 2: scatter plot

with st.container(border=True, key="box_style_2"):
    fig = px.scatter(
        data,
        x=x,
        y=y,
        color="continent_name",  # one colour per continent
        size="population",       # bigger dot = more people
        size_max=40,             # size of the biggest dot
        hover_name="country",    # country name when hovering a dot
        custom_data=["country"], # lets us know which country was clicked
        log_x=log_x,             # log scale on x if needed
        log_y=log_y,             # log scale on y if needed
        labels={x: GEO_VARS[x], y: SOCIO_VARS[y],
                "population": "Population", "continent_name": "Continent"},
    )

    # red trend line (only if there are enough countries)
    if len(data) >= 50:
        # y= ax+b
        slope, intercept = np.polyfit(x_vals, y_vals, 1)
    
        #  how far each country is above (+) or below (-) the line
        data["residual"] = y_vals - (slope * x_vals + intercept)

        # two endpoints are sufficent
        x_line = np.array([x_vals.min(), x_vals.max()])
        y_line = slope * x_line + intercept

        # undo the log so the line sits on the right spot on the axis
        if log_x:
            x_line = 10 ** x_line
        if log_y:
            y_line = 10 ** y_line

        fig.add_scatter(
            x=x_line,
            y=y_line,
            mode="lines",
            line=dict(color="red", dash="dash"),
            name="Trend",
        )

    # clickable
    event = st.plotly_chart(fig, on_select="rerun", selection_mode="points")
    st.caption("Dot size = population, Dashed red line = trend")

# -----------------------------
# container 3: correlation, outliers, info card
# -----------------------------

col_corr, col_out, col_card = st.columns(3)

# card 1: correlation
with col_corr:
    with st.container(border=True, height=300, key="box_style_3"):
        st.caption("WHAT THIS SHOWS")
        if len(data) < 50:  # correlation makes no sense with too few countries
            st.warning("Fewer than 50 countries have data for this year. "
                       "Try another year.")
        else:
            r = x_vals.corr(y_vals)  # Pearson correlation (on logged values if log scale)
            st.metric("Correlation (r)", f"{r:.2f}")
            st.caption(f"n = {len(data)} countries in {year}")

            if log_x or log_y:
                st.caption("Log scale used for skewed variables; "
                           "correlation is calculated on the logged values.")

# which country was clicked? (Switzerland until someone clicks)
country = "Switzerland"
for p in event.selection.points:
    if p.get("customdata"):  
        country = p["customdata"][0]

# NEW card 2: outliers = the 3 countries furthest from the trend line
with col_out:
    with st.container(border=True, height=300, key="box_style_4"):
        st.caption("BIGGEST OUTLIERS")
        if len(data) >= 50:
            outliers = data.loc[data["residual"].abs().nlargest(3).index]
            for _, row in outliers.iterrows():
                side = "above" if row["residual"] > 0 else "below"
                st.write(f"**{row['country']}**: {SOCIO_VARS[y]} = "
                         f"{row[y]:,.1f}, far {side} the trend")

# NEW card 3: the clicked country
with col_card:
    with st.container(border=True, height=300, key="box_style_5"):
        st.caption(country.upper())
        row = data[data["country"] == country]
        if row.empty:
            st.info("No data for this country. Click another dot.")
        else:
            row = row.iloc[0]
            st.write(f"{GEO_VARS[x]}: **{row[x]:,.1f}**")
            st.write(f"{SOCIO_VARS[y]}: **{row[y]:,.1f}**")
            if len(data) >= 50:
                side = "above" if row["residual"] > 0 else "below"
                st.write(f"{country} is **{side}** the trend: "
                         f"{'higher' if side == 'above' else 'lower'} than countries "
                         "with a similar value on the x-axis.")
 