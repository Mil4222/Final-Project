# main file of app, global settings, builds menu, no content

# streamlit run app/page_skeleton.py     # start the app
# https://worldwise.streamlit.app


# import streamlit
from pages import (home, game, main_plot, line_plot, models, world_map)
import streamlit as st

# settings for the page
st.set_page_config(
    page_title="WorldWise",  # text shown in the browser tab
    page_icon="🌍",  # icon shown in the browser tab
    layout="wide",  # full screen width
)


st.markdown(
    """
    <style>
    [data-testid="stSidebar"] {
        background-color: rgba(240, 235, 200, 0.20);  /* last number = opacity */
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border-right: 1px solid rgba(255, 255, 255, 0.3);
    }
    [data-testid="stSidebar"] > div:first-child {
        background-color: transparent;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# background for all pages: ocean blue -> light green -> sand (colours from the map on the home page)
# home and game set their own picture background later, so it overwrites this one there
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(180deg, #D9F4FF 0%, #EEF7D6 55%, #F8F3DA 100%);
        background-attachment: fixed;
    }
    /* top bar of streamlit transparent, otherwise it shows as a grey band */
    [data-testid="stHeader"] {
        background: transparent;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# sidebar menu
navigation = st.navigation(
    {  # dictionary: heading in the menu -> list of pages under that heading
        "Start": [home],  # heading "Start" with the home page
        # both analysis subpages grouped together for now
        "Data analysis": [main_plot, line_plot, models],
        "Explore": [world_map, game],  # the map
    }
)

navigation.run()  # show the page the user clicked (or the default page)
