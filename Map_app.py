# Assignment 7 Part 2: Simple map app (Streamlit)

# Import streamlit for the web UI and pandas for the dataframe that st.map needs
import streamlit as st
import pandas as pd

# Basic page setup with centered layout
st.set_page_config(page_title="Quick Map", layout="centered")

# Page title + short explanation
st.title("Quick Map")
st.write("Enter a title and coordinates (latitude/longitude) and I'll plot a point on the map.")

# Title for the map section
title = st.text_input("Map title", value="My Location")

# Put lat/lon inputs side-by-side so it feels cleaner
col1, col2 = st.columns(2)
with col1:
    lat = st.number_input(
        "Latitude",
        value=39.7392,              # default example value (Denver-ish)
        format="%.6f"
    )
with col2:
    lon = st.number_input(
        "Longitude",
        value=-104.9903,            # default example value (Denver-ish)
        format="%.6f"
    )

# Show the title above the map so the user sees their custom label
st.subheader(title)

# Streamlit's st.map expects a dataframe with columns named exactly "lat" and "lon"
df = pd.DataFrame({"lat": [lat], "lon": [lon]})

# Plot the single point on a map with added zoom to make it easier to see a single point
st.map(df, zoom=9)