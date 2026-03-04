import streamlit as st
import pandas as pd
import numpy as np

# Assignment 7 Part 1: BMI calculator using Streamlit

# Import streamlit for the web app UI
import streamlit as st

# Basic page setup with title and centered layout
st.set_page_config(page_title="BMI Calculator", layout="centered")

# Page header / short description
st.title("BMI Calculator")
st.write("Enter your height and weight and I'll compute your BMI and a simple category.")

# Let the user choose what unit system they want to use to make the app usable for both US and metric inputs
unit = st.radio("Units", ["US (ft/in, lb)", "Metric (cm, kg)"], horizontal=True)

# US measurement units used: height in feet and inches and weight in pounds
if unit == "US (ft/in, lb)":
    # Split height into two columns so feet/inches look cleaner on the page
    col1, col2 = st.columns(2)
    with col1:
        feet = st.number_input("Height (feet)", min_value=0, max_value=9, value=5, step=1)
    with col2:
        inches = st.number_input("Height (inches)", min_value=0, max_value=11, value=8, step=1)

    # Weight input
    weight_lb = st.number_input("Weight (lb)", min_value=1.0, value=170.0, step=1.0)

    # Convert ft/in -> total inches for the BMI formula
    total_inches = feet * 12 + inches

    # BMI formula in US units uses the 703 conversion factor
    # (Guard against divide-by-zero if height is 0)
    bmi = 703 * (weight_lb / (total_inches ** 2)) if total_inches > 0 else None

# Metric measurement units: height in cm and weight in kg
else:
    height_cm = st.number_input("Height (cm)", min_value=1.0, value=173.0, step=1.0)
    weight_kg = st.number_input("Weight (kg)", min_value=1.0, value=77.0, step=1.0)

    # Convert cm -> meters for the BMI formula
    height_m = height_cm / 100.0

    # Metric BMI formula is kg / (m^2)
    bmi = weight_kg / (height_m ** 2) if height_m > 0 else None

# Helper function to label BMI in a basic category range
def bmi_category(b):
    if b < 18.5:
        return "Underweight"
    if b < 25:
        return "Normal"
    if b < 30:
        return "Overweight"
    return "Obese"

# Visual separator so results area is clearly separated from inputs
st.divider()

# Show results or error if input height was invalid
if bmi is None:
    st.error("Please enter a valid height.")
else:
    st.metric("Your BMI", f"{bmi:.2f}")
    st.write(f"**Category:** {bmi_category(bmi)}")
