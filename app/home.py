import streamlit as st
from pathlib import Path
import base64

# ideas for the homepage:
# - use png map as background (maybe not if it's too busy) (use CSS background image maybe)
# - use png logo at the top (use normal streamlit image)
# - under the logo we can add one "slogan"/description of the app (one sentence)
# - quick navigation to other pages (use st.page_link)
# - informations section but hidden (something like "about", "team", "sources",...)

# set path
project_root = Path(__file__).resolve().parents[1]
logo_path = project_root / "images" / "logo_image.png"
map_path = project_root / "images" / "map_image.jpg"

# get links to all pages
from pages import (game, main_plot, line_plot, models, world_map)

# map background -> convert it to base 64
def get_base64_image(path):
    image_bytes = path.read_bytes()
    return base64.b64encode(image_bytes).decode()

map_base64 = get_base64_image(map_path)

# add background with css (add blur so it's not super distracting) and logo box
st.markdown(
    f"""
    <style>
    .stApp {{
        background-image:
            linear-gradient(
                rgba(255, 255, 255, 0.20),
                rgba(255, 255, 255, 0.20)
            ),
            url("data:image/png;base64,{map_base64}");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }}
    </style>
    """,
    unsafe_allow_html=True
)

# logo container style
st.markdown(
    """
    <style>
    .st-key-logo_box {
        border-radius: 12px;
        border: 4px solid #5F8E5E;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.15);
    }
    </style>
    """,
    unsafe_allow_html=True
)

# logo 
with st.container(key="logo_box"):
    st.image(logo_path, width="stretch")

# here goes the subtitle
st.markdown("<p style='text-align:center; font-size:25px;'>Explore the world through data</p>", unsafe_allow_html=True)

# style container (make blurry, so that you can see the map underneath)
st.markdown(
    """
    <style>
    .st-key-setting_card_title {
        background-color: rgba(255, 255, 255, 0.45);
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
        border-radius: 12px;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.06);
        text-align: center;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# style links
st.markdown(
    """
    <style>
    [class*="st-key-setting_links_"] {
        background-color: rgba(255, 250, 190, 0.90);
        border-radius: 16px;
        padding: 12px;
        border: none;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.08);
        text-align: center;
        border: 2px solid #5F8E5E;
    }
    </style>
    """,
    unsafe_allow_html=True
)

with st.container(border=True, key="setting_card_title"):

    # here goes the subtitle
    # st.subheader("**subtitle**")

    # page links 
    # so for the links I think I have to change the links 
    # I have to link to the st.page in skeleton -> create a new page just for the links
    cols = st.columns(5)
    with cols[0].container(border=True, key="setting_links_1"):
        st.page_link(main_plot, label="scatter plot")
    with cols[1].container(border=True, key="setting_links_2"):
        st.page_link(line_plot, label="line plot")
    with cols[2].container(border=True, key="setting_links_3"):
        st.page_link(models, label="regressions")
    with cols[3].container(border=True, key="setting_links_4"):
        st.page_link(world_map, label="interactive map")
    with cols[4].container(border=True, key="setting_links_5"):
        st.page_link(game, label="game")

    # infos (hidden)
    with st.expander("about worldwise"):
        st.write("""
        Welcome to **WorldWise**! An interactive app where you can explore how
        geography, development and economics are connected.

        Compare countries on the **scatter plot**, see how things change in **trends over time**,
        test relationships with **regression models**, browse the **interactive map**,
        or challenge yourself in **Guess the Country**.
        """)
    with st.expander("about the team"):
        st.write(   """
        Hi! We're **Tea, Mila & Ivana**, economics students at the **University of Zurich**.

        WorldWise is our final project for the undergraduate course
        **Data Analytics with Python**. Hope you enjoy exploring it!
        """)
        left, middle, right = st.columns([1, 2, 1])
    with middle:
        st.image(project_root / "images" / "GroupPhoto.jpg", width=350, caption="Tea, Ivana & Mila - First Meeting")
    with st.expander("data and sources"):
        st.write(""" All our data comes from free, public sources, like
        **[World Bank Open Data](https://data.worldbank.org)**, **[UN](https://www.un.org/en/library/page/databases)** and **[GeoNames](https://www.geonames.org/)** platform.
        We combined geographic data with socioeconomic indicators like
        unemployment and urban population, cleaned it up, and matched it by country.

        Some countries or years may be missing where no data was available.
        And remember: correlation ≠ causation! """)


