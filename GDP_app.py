# Assignment 7 Part 3 Webscrape GDP and make a stacked bar plot in Streamlit

# Import the main libraries we need
import streamlit as st
import pandas as pd
import numpy as np
import requests as rq
from io import StringIO
import plotly.express as px

# GDP link from the assignment
gdp_url = "https://en.wikipedia.org/wiki/List_of_countries_by_GDP_(nominal)"

# Older Wikipedia revision that includes the UN region table we need for the merge
region_url = "https://en.wikipedia.org/w/index.php?title=List_of_countries_by_GDP_(nominal)&oldid=1187446467"

# Wikipedia can block requests sometimes so I am using a simple user agent
headers = {"User-Agent": "Mozilla/5.0"}

# Streamlit page setup
st.set_page_config(page_title="GDP by Region", layout="wide")
st.title("Country GDPs Stacked Within Regions")

# Clean country names so the merge works and remove bracket footnotes
def clean_country(s):
    return (
        s.astype(str)
         .str.replace(r"\[.*?\]", "", regex=True)
         .str.strip()
    )

# Convert GDP columns to numeric and handle commas and dash symbols
def to_num(s):
    s = (
        s.astype(str)
         .str.replace(",", "", regex=False)
         .replace({"—": np.nan, "–": np.nan, "N/A": np.nan, "NA": np.nan, "nan": np.nan})
    )
    return pd.to_numeric(s, errors="coerce")

# Cache the scraping so streamlit does not re-download Wikipedia every time you touch a widget
@st.cache_data(show_spinner=False)
def load_data():
    # Request the GDP page and make sure it worked
    resp = rq.get(gdp_url, headers=headers, timeout=30)
    resp.raise_for_status()

    # Read all tables on the GDP page
    tables = pd.read_html(StringIO(resp.text))

    # Find the GDP ranking table by checking for the country column and an IMF column
    gdp_raw = None
    for t in tables:
        cols = [str(c) for c in t.columns]
        if "Country/Territory" in cols and any("IMF" in c for c in cols):
            gdp_raw = t.copy()
            break

    if gdp_raw is None:
        raise ValueError("Could not find the GDP table on the page")

    # Rename columns to simple names so the rest of the code is easier to read
    rename_map = {"Country/Territory": "country"}
    for c in gdp_raw.columns:
        c_str = str(c)
        if "IMF" in c_str:
            rename_map[c] = "imf"
        elif "World Bank" in c_str:
            rename_map[c] = "world_bank"
        elif "United Nations" in c_str:
            rename_map[c] = "un"

    gdp = gdp_raw.rename(columns=rename_map)[["country", "imf", "world_bank", "un"]].copy()

    # Clean the country names and convert GDP columns to numeric
    gdp["country"] = clean_country(gdp["country"])
    for col in ["imf", "world_bank", "un"]:
        gdp[col] = to_num(gdp[col])

    # Request the older revision page to get the UN region mapping
    resp2 = rq.get(region_url, headers=headers, timeout=30)
    resp2.raise_for_status()

    # Read all tables on the older revision page
    region_tables = pd.read_html(StringIO(resp2.text))

    # Find the table that includes UN region
    region_raw = None
    for t in region_tables:
        tmp = t.copy()

        # Some tables come in with multi level headers so I flatten them first
        if isinstance(tmp.columns, pd.MultiIndex):
            tmp.columns = [c[0] if isinstance(c, tuple) else str(c) for c in tmp.columns]

        cols = [str(c) for c in tmp.columns]
        if "Country/Territory" in cols and "UN region" in cols:
            region_raw = tmp.copy()
            break

    if region_raw is None:
        raise ValueError("Could not find the UN region table on the older revision page")

    # Keep only what we need for the merge and rename columns
    region_map = region_raw[["Country/Territory", "UN region"]].rename(
        columns={"Country/Territory": "country", "UN region": "region"}
    )

    # Clean country names here too so the merge matches
    region_map["country"] = clean_country(region_map["country"])
    region_map["region"] = region_map["region"].astype(str).str.strip()

    # Merge GDP values with regions
    df = pd.merge(gdp, region_map, on="country", how="left")
    return df

# Sidebar controls for the user
with st.sidebar:
    st.header("Controls")
    gdp_source = st.selectbox("GDP source", ["imf", "world_bank", "un"], index=0)
    top_n = st.slider("Top N countries per region", min_value=3, max_value=25, value=12, step=1)

# Load the dataset
with st.spinner("Loading Wikipedia tables"):
    df = load_data()

# Keep only rows that have a region and the chosen GDP source
plot_df = df.dropna(subset=["region", gdp_source]).copy()

# Remove World if it shows up in the table
plot_df = plot_df[plot_df["country"].str.lower() != "world"]

# Within each region keep the top N countries by GDP
plot_df = (
    plot_df.sort_values(["region", gdp_source], ascending=[True, False])
           .groupby("region", as_index=False)
           .head(top_n)
)

# Create the stacked interactive bar plot
fig = px.bar(
    plot_df,
    x="region",
    y=gdp_source,
    color="country",
    title=f"Nominal GDP by Region Top {top_n} Countries per Region using {gdp_source.upper()}",
    labels={gdp_source: "GDP million US dollars", "region": "UN Region", "country": "Country"},
)

# Make sure bars stack
fig.update_layout(barmode="stack")

# Show the plot in streamlit
st.plotly_chart(fig, use_container_width=True)