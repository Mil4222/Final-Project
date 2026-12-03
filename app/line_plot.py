# do we want to install watchdog?
# streamlit run app/page_skeleton.py
# page explanation: x-axis is a year slider.
# y-axis will be variables users can choose from. historical tren per country
# ========================================================================================================================

# -----------------
# import
# -----------------
import pandas as pd
from pathlib import Path
import plotly.express as px
import streamlit as st

# !test line: shows whether this file is executed at all
# st.write("line_plot.py is running")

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

# -----------------
# settings for page
# -----------------

DATA_PATH = Path(__file__).parent.parent / "data" / \
    "data_clean_final" / "final_clean.csv"

# not absolute path for compatibiliy reason
# path built from where code file is not dependent on terminal or computer

# ----------------------------------------------------------------------
# variables settings y-axis
# Key = column names, value = readable name
# left out variables if no variance in time (area, distance, coordinates)
# variables looked up from notebook
# ----------------------------------------------------------------------

VARIABLES = {
    "life_expectancy": "Life expectancy at birth (years)",
    # not adjusted for inflation
    "current_gdp_capita": "GDP per capita (current US$)",
    # inflation adjusted income per person in us dollars
    "constant_gdp_capita": "GDP per capita (constant 2015 US$)",
    # official length of secondary school
    "secondary_edu_years": "Secondary education duration (years)",
    "mean_edu_year": "Average years of schooling (adults 25+)",
    "hdi": "Human Development Index (0–1)",  # UNDP HDI
    # share of the labour force without a job
    "unemployment_rate": "Unemployment rate (% of labor force)",
    # share of people living in cities
    "urban_pop_perc": "Urban population (% of total)",
    # yearly growth of the urban population
    "urban_pop_growth": "Urban population growth (% per year)",
    # fine-particle air pollution
    "pm2.5_pollution": "PM2.5 air pollution (µg/m³)",
    # share of land covered by forest
    "forest_ratio": "Forest area (% of land area)",
    # half the population is older, half is younger
    "median_age": "Median age (years)",
    # people per square kilometre
    "pop_density": "Population density (people per km²)",
    "population": "Population (people)",  # total number of people
    "urban_pop_total": "Urban population (people)",  # number of people living in cities
    # number of people living in rural areas
    "rural_population": "Rural population (people)",
}
# World Average weights
WEIGHTS = {
    "life_expectancy": "population",
    "constant_gdp_capita": "population",
    "current_gdp_capita": "population",
    "secondary_edu_years": "population",
    # ! population as approx to adults, young countries too much weight ^...
    "mean_edu_year": "population",
    "hdi": "population",
    "unemployment_rate": "population",
    "median_age": "population",
    "forest_ratio": "area_sq_km",
    "pop_density": "area_sq_km",
    "pm2.5_pollution": "population",
    # ----------------------------------
    "urban_pop_perc": "population",
    "urban_pop_growth": "population"



}
# ----------------------------------------------
# define full names for continent abbreviations
# ----------------------------------------------

CONTINENTS = {
    "AF": "Africa",
    "AS": "Asia",
    "EU": "Europe",
    # code NA (careful: pandas would read "NA" as missing, see load_data)
    "NA": "North America",
    "SA": "South America",
    "OC": "Oceania",
}

# ---------------------------------
# default settings when page opens
# ---------------------------------

DEFAULT_COUNTRIES = ["Switzerland", "Italy",
                     "Croatia", "India", "Brazil", "Nigeria"]

# -------------------
# load the data
# -------------------


@st.cache_data
def load_data(path):
    """Read the dataset and return it as a DataFrame."""

    df = pd.read_csv(path, keep_default_na=False, na_values=[""])
    # NA remains text, so North America and Namibia don't evaluate to false, empty values remain NA
    df["continent_name"] = df["continent"].map(CONTINENTS)
    # added column with full continent names
    return df


df = load_data(DATA_PATH)

# ----------------
# page title
# ----------------

with st.container(border=False):  # NO framed box for title
    st.title("Trends over time")
    st.caption(  # subtitle
        "Choose a variable, a country and a time span to see how they developed.")

# ----------------------
# container for settings
# ----------------------

# all years in the data, ascending (1960 ... 2025)
years = sorted(df["year"].unique())
countries = sorted(df["country"].unique())  # all country names, A to Z

# framed box that holds all controls
with st.container(border=True, key="box_style_1"):
    st.subheader("Settings")  # heading inside the box

    # two columns; the right one is twice as wide
    col1, col2 = st.columns([1, 2])

    with col1:  # left column
        variable = st.selectbox(  # dropdown for the y-axis variable
            "Variable (y-axis)",  # label above the dropdown
            # the column names are the options...
            options=list(VARIABLES.keys()),
            # ...but the readable names are shown
            format_func=lambda col: VARIABLES[col],
            key="line_variable",  # unique ID of this widget
        )
        mode = st.radio(  # choose between single countries and continent averages (EU e.g.)
            "Show",  # label
            ["Countries", "Continent averages"],  # the two options
            horizontal=True,  # options next to each other
            key="line_mode",  # unique ID
        )
        show_world = st.checkbox(    # tick box for world average
            "World Average",
            value=True,
            key="line_world",
        )

    with col2:  # right column
        # ≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠
        # by adding this code, user has a toggle to reverse the sorting Z-A instead A-Z
        # reverse_order = st.toggle(  # on/off switch for the sorting direction
        #     "Sort countries Z → A",  # label next to the switch
        #     value=False,  # off at the start, so the list is A → Z
        #     key="line_sort_desc",  # unique ID (starts with "line_" like all widgets on this page)
        # )
        # countries = sorted(df["country"].unique(), reverse=reverse_order)  # A-Z when off, Z-A when on
        # can be added to any sorting ( legend, dataframe, ...)
       # ≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠≠

        selected_countries = st.multiselect(  # dropdown where several countries can be picked
            "Countries",  # label
            options=countries,  # all countries
            # pre-select those that exist
            default=[c for c in DEFAULT_COUNTRIES if c in countries],
            # greyed out when continents are shown
            disabled=(mode == "Continent averages"),
            key="line_countries",  # unique ID
        )
        year_range = st.slider(  # slider with two both ends moveable
            "Years (x-axis)",  # label
            min_value=int(years[0]),  # earliest year in the data
            max_value=int(years[-1]),  # latest year in the data
            # start range: 1990 until the latest year
            value=(1990, int(years[-1])),
            step=1,  # move in steps of one year
            key="line_years",  # unique ID
        )

# ---------------
# data for chart
# ---------------

start, end = year_range  # unpack the two slider values into start year and end year
# keep only the years in the chosen span
in_range = df[(df["year"] >= start) & (df["year"] <= end)]

if mode == "Countries":  # one line per country
    plot_data = in_range[in_range["country"].isin(
        selected_countries)]  # keep the selected countries
    line_col = "country"  # draw one line per country
else:  # one line per continent
    plot_data = (  # compute the average of each continent in each year
        in_range.groupby(["continent_name", "year"], as_index=False)[
            variable]  # group by continent and year
        .mean()  # simple mean, every country counts the same
    )
    line_col = "continent_name"  # draw one line per continent

# ---------
# create world average
# --------------
if show_world:
    weight = WEIGHTS.get(variable)  # pop, area or nothing

    if weight is None:
        world = in_range.groupby("year", as_index=False)[
            variable].mean()  # all countries count equal

    else:
        # dropped what not weight AND value
        rows = in_range.dropna(subset=[variable, weight]).copy()
        rows["value_x_weight"] = rows[variable] * \
            rows[weight]  # e.g. edu x population
        world = rows.groupby("year", as_index=False)[
            ["value_x_weight", weight]].sum()

        world[variable] = world["value_x_weight"]/world[weight]
        world = world[["year", variable]]

    every_year = pd.DataFrame({"year": range(start, end + 1)})
    world = every_year.merge(world, on="year", how="left")
    world[line_col] = "World Average"
    plot_data = pd.concat([plot_data, world], ignore_index=True)


# pandas converts auto

# do NOT drop missing values: Plotly breaks the line where a value is missing,
# so gaps in the data become visible jumps in the chart
# True if at least one value exists in the selection
has_data = plot_data[variable].notna().any()

# -------------------------------
# container for the chart
# -------------------------------


clicked_year = None
clicked_names = []

with st.container(border=True, key="box_style_2"):  # framed box for the chart

    # ! chart title: variable and time span, do we want to keep it like this
    st.subheader(f"{VARIABLES[variable]}, {start}–{end}")

    if not has_data:  # no value at all in this selection?
        # tell the user
        st.info(
            "No data for this selection. Pick other countries or a later time span.")
    else:  # there is data: draw the chart
        # sort by line and year so each line runs left to right
        plot_data = plot_data.sort_values([line_col, "year"])
        fig = px.line(  # create a line chart
            plot_data,  # the prepared data, missing values included
            x="year",  # years on the x-axis
            y=variable,  # chosen variable on the y-axis
            color=line_col,  # one coloured line per country or continent
            markers=True,  # a dot on every data point
            labels={  # readable names for axes and legend
                "year": "Year",  # x-axis title
                # !y-axis title, therefore kind of interactive
                variable: VARIABLES[variable],
                "country": "Country",  # legend title (countries)
                "continent_name": "Continent",  # legend title (continents)
            },
        )
        # make sure missing years stay as gaps (no bridging line)
        fig.update_traces(connectgaps=False)
        fig.update_traces(selector=dict(name="World Average"), line=dict(
            color="black", dash="dash"))  # specification how world average line should look

        # hover ad click pick the point closest, 100 pixels away
        fig.update_layout(hovermode="closest", hoverdistance=100)

        # show the chart on the page, with built in features
        # st.plotly_chart(fig, key="line_chart")
        event = st.plotly_chart(fig, key="line_chart",
                                on_select="rerun", selection_mode="points")

        # what was clicked(year and country, continent. world)
        points = event.selection["points"]
        if points:
            # clicked_name = points[0]["legendgroup"]
            # clicked_year = int(points[0]["x"])
            clicked_year = int(points[0]["x"])

            for point in points:
                name = point["legendgroup"]
                if name not in clicked_names:
                    clicked_names.append(name)

            #! rows with a real value (only used for caption)
        # valid = plot_data.dropna(subset=[variable])
        # # first year w data in selection
        # first_year = int(valid["year"].min())
        # # last year with data in the selction
        # last_year = int(valid["year"].max())

        # years with real data for this variable (the slider goes to the last year in the whole dataset)
        valid = plot_data.dropna(subset=[variable])
        first_year = int(valid["year"].min())
        last_year = int(valid["year"].max())
        st.caption(
            f"data for this selection available {first_year}–{last_year}")

       # TODO: information icon explanation that data shown from year x to y. gaps in line mean missing data. world aerag weighed by populagion or area per suare km. source: world band qwdi, undp human development report


# on_select="rerun": clicking a point reruns the page and tells us which point was clicked


# details for the clicked point

# text for icon button
LIMITATIONS = """
- **Data:** World Bank and UNDP. Some values are estimates and can change later.
- **Gaps:** missing years are shown as gaps in the line.
- **World average:** weighted by population (by area for forest and density). Only countries with data in that year are included.
- **Continent averages:** simple means, every country counts the same.
- **Countries:** 176 countries. Small territories, Israel and Palestine are not included.
- **GDP in current US$** is not adjusted for inflation.
- **"Where the world was"** compares only one number. It describes, it does not explain why.
"""


def world_by_year(data, variable):
    # weighted world av. same calculation as world line
    weight = WEIGHTS.get(variable)

    # no weight for this variable -> normal average
    if weight is None:
        return data.groupby("year")[variable].mean()

    # weighted average, sum(valuexweight)/sum(weightƒ)
    rows = data.dropna(subset=[variable, weight]).copy()
    rows["value_x_weight"] = rows[variable] * rows[weight]
    sums = rows.groupby("year")[["value_x_weight", weight]].sum()
    return sums["value_x_weight"]/sums[weight]


with st.container(border=True, key="box_style_3"):

    # info icon w limitations
    with st.popover("Limitations", icon=":material/info:"):
        st.markdown(LIMITATIONS)

    # nothing clicked then show only hint
    # if clicked_name is None:
    #     st.info(
    #         "click on a point of a line to see the details for the country and year")
    # else:
    #     st.subheader(f"{clicked_name}, {clicked_year}")

    # nothing clicked then show only hint
    if clicked_year is None:
        st.info(
            "click on a point of a line to see the details for that country and year")
    else:
        # options = []
        # for name in clicked_names:
        #     if name != "World Average":
        #         options.append(name)
        # if "World Average" in clicked_names:
        #     options.append("World Average")

        # # user chooses which line
        # clicked_name = st.selectbox(
        #     f"show details for {clicked_year}:",
        #     options,
        #     key="line_detail_name",
        # )
        # all lines that have a value in the clicked year
        # year_rows = plot_data[plot_data["year"] == clicked_year]
        # year_rows = year_rows.dropna(subset=[variable])

        # # countries A to Z, world average at the end
        # options = []
        # for name in sorted(year_rows[line_col].unique()):
        #     if name != "World Average":
        #         options.append(name)
        # if "World Average" in year_rows[line_col].values:
        #     options.append("World Average")

        # # the clicked line is pre-selected in the dropdown
        # start_index = 0
        # if clicked_names[0] in options:
        #     start_index = options.index(clicked_names[0])

        # # user can still switch to another line
        # clicked_name = st.selectbox(
        #     f"show details for {clicked_year}:",
        #     options,
        #     index=start_index,
        # )
        clicked_name = clicked_names[0]
        st.subheader(f"{clicked_name}, {clicked_year}")

        # all years of clicked line, only chosen years
        line_data = plot_data[plot_data[line_col] == clicked_name]
        line_data = line_data.dropna(subset=[variable]).sort_values("year")

        # row of clicked year
        clicked_row = line_data[line_data["year"] == clicked_year]

        # the clicked point not in chart or other settings, then stops
        if clicked_row.empty:
            st.write("no data for this point. click on a point in the chart again.")
            st.stop()

        # value in clicked year
        value = clicked_row[variable].iloc[0]

        # two cards next to eachother
        card1, card2 = st.columns(2)

        # card 1 shows summary of chosen time span

        average = line_data[variable].mean()

        lowest_value = line_data[variable].min()
        lowest_year = line_data.loc[line_data[variable].idxmin(), "year"]

        highest_value = line_data[variable].max()
        highest_year = line_data.loc[line_data[variable].idxmax(), "year"]

        with card1.container(border=True):
            st.markdown(f"**Summary {start}–{end}**")
            st.metric(f"value in {clicked_year}", f"{value:,.2f}")
            st.write(f"average: **{average:,.2f}**")
            st.write(f"lowest: **{lowest_value:,.2f}** (in {lowest_year})")
            st.write(f"highest: **{highest_value:,.2f}** (in {highest_year})")

        # card2 shows comparison between clicked country level to world at this level
        world = world_by_year(df, variable).dropna()
        first_world_year = world.index[0]
        last_world_year = world.index[-1]

        with card2.container(border=True):
            st.markdown("**Compared with the world**")

        # when clicked line is world average
            if clicked_name == "World Average":
                st.write("this is the world average itself")

        # value lower than world average ever was
            elif value < world.min():
                st.metric("the world was at this level in",
                          f"before {first_world_year}")
                st.write(
                    f"Lower than the world average in any year since {first_world_year}.")

        # value higher than world average ever was
            elif value > world.max():
                st.metric("the world was at this level in", "never")
                st.write(
                    f"Higher than the world average in any year up to {last_world_year}.")

        # when world average closest to clicked value

            else:
                distance = (world-value).abs()
                closest_year = distance.idxmin()
                years_apart = abs(clicked_year - closest_year)

                st.metric("the world was at this level in", closest_year)

                if closest_year < clicked_year:
                    st.write(
                        f"{clicked_name} was where the world was **{years_apart} years earlier**.")
                elif closest_year > clicked_year:
                    st.write(
                        f"{clicked_name} was where the world was only **{years_apart} years later**.")
                else:
                    st.write(
                        f"{clicked_name} was at about the same level as the world.")

            # world value in the clicked year given there is one
            if clicked_name != "World Average" and clicked_year in world.index:
                world_now = world[clicked_year]
                st.caption(f"world average in {clicked_year}: {world_now:,.2f} "
                           f"(difference {value-world_now:+,.2f})")

        # all values as a table when click
        with st.expander(f"show all values for {clicked_name}"):
            table = line_data[["year", variable]]
            st.dataframe(table, hide_index=True)
            st.download_button(
                "download as CSV",
                data=table.to_csv(index=False),
                file_name=f"{clicked_name}_{variable}.csv",
                key="line_download",
            )
