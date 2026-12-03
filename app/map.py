import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
from pathlib import Path

# run page: streamlit run "app/map.py"

# idea for the map:
# user can select a year and a variable
# the map shows a color cradient (darker -> highest value)
# you can also click a country and see the specific value and a card with the worlds/continent ranking

# set path
project_root = Path(__file__).resolve().parents[1]
data_path = project_root / "data" / "data_clean_final" / "final_clean.csv"

#! flags (scraped once from wikipedia, see scrape_flags.ipynb)
flags_path = project_root / "data" / "webscrape" / "flags.csv"

if flags_path.exists():
    flags = pd.read_csv(flags_path, keep_default_na=False)
    flag_by_iso = dict(zip(flags["iso3"], flags["flag_url"]))
else:
    flag_by_iso = {}  # no flags file -> cards are shown without flags

# import data


@st.cache_data
def load_data(path):
    df = pd.read_csv(path, keep_default_na=False, na_values=[""])
    return df


df = load_data(data_path)

# style for settings container
st.markdown(
    """
    <style>
    .st-key-setting_card {
        background-color: #FFFDF7;
        border-radius: 18px;
        padding: 20px;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.06);
    }
    </style>
    """,
    unsafe_allow_html=True
)

# set variables
map_vars = {
    "constant_gdp_capita": "GDP per capita (constant 2015 US$)",
    "hdi": "Human Development Index (0–1)",
    "life_expectancy": "Life expectancy at birth (years)",
    "urban_pop_perc": "Urban population (% of total)",
    "pm2.5_pollution": "PM2.5 air pollution (µg/m³)",
    "forest_ratio": "Forest area (% of land area)",
    "pop_density": "Population density (people per km²)",
    "mean_edu_year": "Average years of schooling (adults 25+)",
    "population": "Population (millions)",
    "unemployment_rate": "Unemployment rate (% of labor force)",
    "median_age": "Median age (years)"
}

# unit for each variable (shown in hover and cards)

units = {
    "constant_gdp_capita": "US$",
    "hdi": "",  # 0-1
    "life_expectancy": "years",
    "urban_pop_perc": "%",
    "forest_ratio": "%",
    "pm2.5_pollution": "µg/m³",
    "pop_density": "people per km²",
    "mean_edu_year": "years",
    "population": "M people",
    "unemployment_rate": "%",
    "median_age": "years",
}

# rank 1 = lowest value
lower_is_better = ["pm2.5_pollution", "unemployment_rate"]

#!variables -log scale for the color, when big differenes
log_vars = ["population", "pop_density", "constant_gdp_capita"]

# indicators that describe a country's development profile for twin search
twin_vars = ["life_expectancy", "constant_gdp_capita",
             "hdi", "urban_pop_perc", "median_age", "mean_edu_year"]


def find_twins(pool, target, n):
    # only countries that have all indicators
    # country only comparable if no missing values
    pool = pool.dropna(subset=twin_vars).copy()

    # gdp in log, otherwise rich countries dominate the distance
    pool_values = pool[twin_vars].copy()
    pool_values["constant_gdp_capita"] = np.log10(
        pool_values["constant_gdp_capita"])
    target_values = target[twin_vars].astype(float).copy()
    target_values["constant_gdp_capita"] = np.log10(
        target_values["constant_gdp_capita"])

    # standardize: every indicator on the same scale (mean 0, std 1)
    mean = pool_values.mean()
    std = pool_values.std()
    pool_z = (pool_values - mean) / std
    target_z = (target_values - mean) / std

    # distance = how different two countries are over all indicators together
    pool["distance"] = np.sqrt(((pool_z - target_z) ** 2).sum(axis=1))

    # the n most similar ones
    return pool.nsmallest(n, "distance")


# for cards full continent games
continent_names = {"AF": "Africa", "AS": "Asia", "EU": "Europe",
                   "NA": "North America", "SA": "South America", "OC": "Oceania"}
# text for info button
LIMITATIONS = """
- **Data:** World Bank and UNDP. Some values are estimates and can change later.
- **Grey countries:** no data for this indicator in this year (or not in the dataset).
- **Years:** HDI and median age are only available until 2023.
- **Ranks:** rank 1 = highest value, except PM2.5 and unemployment (rank 1 = lowest).
- **Similar countries:** based on 6 indicators, so they only work in years where all 6 exist (until 2023).
- **Similar countries** describe a similar profile in numbers, they do not mean the countries are alike in every way.
"""

# title
with st.container(border=False):
    st.title("Explore the world")
    st.caption("Click on a country to see the data for that country")

# info icon w limitations
with st.popover("Limitations", icon=":material/info:"):
    st.markdown(LIMITATIONS)


# settings (select variable and year)
with st.container(border=True, key="setting_card"):

    cols = st.columns(2)
    with cols[0]:
        # choose variable (display the values in the selectbox)
        select_label = st.selectbox(
            "Choose a variable", options=list(map_vars.values()))

        for key, label in map_vars.items():  # changed
            if label == select_label:
                selected_var = key

    with cols[1]:
        # choose year
        year = st.slider("Choose a year", min_value=int(df["year"].min()), max_value=int(
            df["year"].max()), value=2023, help="Many indicators only cover 1990-2023")

    # data for each selected year
    year_data = df[df["year"] == year].copy()

    # population in millions
    year_data["population_m"] = year_data["population"] / 1_000_000

    #! global rank
    # year_data["world_rank"] = year_data[selected_var].rank(ascending=False, method="min")

    # direction of ranking - ture so lowes value = 1
    rank_ascending = selected_var in lower_is_better

    # global rank
    year_data["world_rank"] = year_data[selected_var].rank(
        ascending=rank_ascending, method="min")

    #! continent rank
    # year_data["continent_rank"] = (year_data.groupby("continent")[selected_var].rank(ascending=False, method="min"))

    # continent rank
    year_data["continent_rank"] = (year_data.groupby(
        "continent")[selected_var].rank(ascending=rank_ascending, method="min"))

    # number of countries in the ranking
    world_tot = year_data[selected_var].notna().sum()
    year_data["continent_tot"] = (year_data.groupby(
        "continent")[selected_var].transform(lambda x: x.notna().sum()))

# countries w/o data stay grey
map_data = year_data.dropna(subset=[selected_var]).copy()
# message for no data
if map_data.empty:
    st.info(
        f"no data for {select_label} in {year}. try another year (many indicators cover 1990-2023).")
    st.stop()

# population and density , gdp per capita= log scale, tje rest normal scale
if selected_var in log_vars:
    map_data["color_value"] = np.log10(map_data[selected_var])
else:
    map_data["color_value"] = map_data[selected_var]

# value shown to users pop in mio etc.
if selected_var == "population":
    display_var = "population_m"
else:
    display_var = selected_var

# first version of the map (use px.choropleth -> match directly with the iso3 code)
# now I just chose random colors for the gradient -> can change later)
fig = px.choropleth(
    map_data,  # ! used to be year_data
    locations="iso3",
    locationmode="ISO-3",
    hover_name="country",
    color="color_value",  # ! used to be selected_var
    custom_data=[display_var, "world_rank"],  # !added
    color_continuous_scale=["#e2f2af", "#c0d186", "#97b17b",
                            "#76a273", "#5c825f", "#597A57", "#405C3E"],
)

#!better hover, value with unit and world rank
fig.update_traces(
    hovertemplate=(
        "<b>%{hovertext}</b><br>"
        + select_label +
        ": %{customdata[0]:,.2f} " + units[selected_var] + "<br>"
        + "world rank: %{customdata[1]} of " + str(world_tot)
        + "<extra></extra>"
    )
)

# color bar: real nr inestad of log values
if selected_var in log_vars:
    low = int(np.floor(map_data["color_value"].min()))
    high = int(np.ceil(map_data["color_value"].max()))
    tick_values = list(range(low, high + 1))
    # tick_labels = [f"{10 ** t:,.0f}" for t in tick_values]
    if selected_var == "population":
        tick_labels = [f"{10 ** t / 1_000_000:,g}" for t in tick_values]
    else:
        tick_labels = [f"{10 ** t:,.0f}" for t in tick_values]
    fig.update_coloraxes(colorbar=dict(
        title=units[selected_var], tickvals=tick_values, ticktext=tick_labels))
else:
    fig.update_coloraxes(colorbar=dict(title=units[selected_var]))

# update the layout (random colors also here)
fig.update_geos(
    bgcolor="rgba(0,0,0,0)",
    showocean=True,
    oceancolor="#a7bde9",
    showland=True,
    landcolor="#d0d0d0",
    showcountries=True,
    countrycolor="#777777",
    coastlinecolor="#777777",
    showframe=False,
    projection_type="natural earth"
)

# transparent background (not white) and remove margins
fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
fig.update_layout(margin=dict(l=0, r=0, t=0, b=0))

# display map and get selected country (hide toolbar)
with st.container(border=False):
    event = st.plotly_chart(fig, width="stretch", on_select="rerun",
                            selection_mode="points", key="world_map", config={"displayModeBar": False})

# country card with value and rankings
points = event.selection["points"]

if not points:
    st.info("click on a country to see its value and ranking")
else:
    selected_iso = points[0]["location"]
    country = year_data[year_data["iso3"] == selected_iso].iloc[0]

    with st.container(border=True):
        # st.subheader(f"{country['country']} ({year})") # previously

        # flag next to the country name
        flag_col, name_col = st.columns([1, 8])
        with flag_col:
            if selected_iso in flag_by_iso:
                st.image(flag_by_iso[selected_iso], width=60)
        with name_col:
            st.subheader(f"{country['country']} ({year})")

        if pd.isna(country[selected_var]):
            st.write(f"no data for {select_label} in {year}")
        else:
            # compare with the world median
            world_median = map_data[display_var].median()
            difference = country[display_var] - world_median

            # green delta for "good" changes, red for "bad" ones
            if selected_var in lower_is_better:
                delta_color = "inverse"
            else:
                delta_color = "normal"

            card_cols = st.columns(3)
            with card_cols[0]:
                st.metric(
                    select_label,
                    f"{country[display_var]:,.2f} {units[selected_var]}",
                    delta=f"{difference:,.2f} vs. world median",
                    delta_color=delta_color,
                )
            with card_cols[1]:
                st.metric("world rank",
                          f"{int(country['world_rank'])} of {world_tot}")
            with card_cols[2]:
                continent = continent_names[country["continent"]]
                st.metric(
                    f"rank in {continent}", f"{int(country['continent_rank'])} of {int(country['continent_tot'])}")

            if selected_var in lower_is_better:
                st.caption(
                    "for this indicator a lower value is better, so rank 1 = lowest value")

            if country[twin_vars].isna().any():
                st.caption(
                    "not enough data in this year to find similar countries")
            else:
                # most similar countries in the same year
                same_year = year_data[year_data["iso3"] != selected_iso]
                twins_today = find_twins(
                    same_year, country, 3)  # 3 most similars
                twin_names = ", ".join(twins_today["country"])
                st.markdown(
                    f"**most similar countries in {year}:** {twin_names}",
                    help="similarity based on life expectancy, GDP per capita, HDI, urban population, "
                         "median age and years of schooling. only works until 2023, "
                         "because HDI and median age end there.",
                )

                # twin in time, what country looked like selected country at least 10 yrs ago
                past = df[(df["iso3"] != selected_iso) & (
                    df["year"] <= year - 10)]  # neighbour countries out,
                time_twin = find_twins(past, country, 1)  # most similar
                if not time_twin.empty:
                    twin = time_twin.iloc[0]
                    st.markdown(
                        f"**time twin:** {country['country']} today looks most like "
                        f"**{twin['country']} in {int(twin['year'])}**")
                # st.caption(
                #     "similarity based on life expectancy, GDP per capita, HDI, urban population, "
                #     "median age and years of schooling"
                # )

# DONE
# what can we improve:
# - message for no data
# - Better hover information (like value with unit of measure) -> still figuring out how
# - add country comparisons/rankings in the cards
# - invert ranking for "bad" value like pollution
# - log the color for population and density
