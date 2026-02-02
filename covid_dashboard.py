import pandas as pd
import streamlit as st
import plotly.express as px

# --- Load Data ---
@st.cache_data
def load_data():
    url = "https://raw.githubusercontent.com/owid/covid-19-data/master/public/data/owid-covid-data.csv"
    df = pd.read_csv(url)
    return df

data = load_data()

# --- Sidebar ---
st.sidebar.title("COVID-19 Dashboard")
st.sidebar.markdown("Select countries to visualize COVID-19 data:")

# Multi-country selection
countries = st.sidebar.multiselect(
    "Select countries",
    options=data['location'].unique(),
    default=["World"]
)

# Date range selection
min_date = pd.to_datetime(data['date']).min()
max_date = pd.to_datetime(data['date']).max()
date_range = st.sidebar.date_input("Select date range", [min_date, max_date])

# Filter data
filtered_data = data[data['location'].isin(countries)].copy()
filtered_data['date'] = pd.to_datetime(filtered_data['date'])
filtered_data = filtered_data[(filtered_data['date'] >= pd.to_datetime(date_range[0])) &
                              (filtered_data['date'] <= pd.to_datetime(date_range[1]))]

# --- Metrics ---
st.title("🌎 COVID-19 Dashboard")
latest_data = filtered_data.groupby('location').last().reset_index()

for i, row in latest_data.iterrows():
    st.subheader(f"{row['location']} (Latest)")
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Cases", int(row['total_cases']) if not pd.isna(row['total_cases']) else 0)
    col2.metric("Total Deaths", int(row['total_deaths']) if not pd.isna(row['total_deaths']) else 0)
    col3.metric("Total Vaccinations", int(row['total_vaccinations']) if not pd.isna(row['total_vaccinations']) else 0)

# --- Charts ---
st.subheader("📈 Daily New Cases")
for country in countries:
    country_data = filtered_data[filtered_data['location'] == country].copy()
    country_data['new_cases_ma7'] = country_data['new_cases'].rolling(7).mean()
    fig_cases = px.line(
        country_data, x='date', y='new_cases',
        labels={'new_cases':'New Cases', 'date':'Date'},
        title=f"Daily New Cases - {country}"
    )
    fig_cases.add_scatter(
        x=country_data['date'], y=country_data['new_cases_ma7'],
        mode='lines', name='7-day MA'
    )
    st.plotly_chart(fig_cases, use_container_width=True)

st.subheader("📈 Daily New Deaths")
for country in countries:
    country_data = filtered_data[filtered_data['location'] == country].copy()
    country_data['new_deaths_ma7'] = country_data['new_deaths'].rolling(7).mean()
    fig_deaths = px.line(
        country_data, x='date', y='new_deaths',
        labels={'new_deaths':'New Deaths', 'date':'Date'},
        title=f"Daily New Deaths - {country}"
    )
    fig_deaths.add_scatter(
        x=country_data['date'], y=country_data['new_deaths_ma7'],
        mode='lines', name='7-day MA'
    )
    st.plotly_chart(fig_deaths, use_container_width=True)

st.subheader("💉 Total Vaccinations")
for country in countries:
    country_data = filtered_data[filtered_data['location'] == country].copy()
    fig_vacc = px.line(
        country_data, x='date', y='total_vaccinations',
        labels={'total_vaccinations':'Total Vaccinations', 'date':'Date'},
        title=f"Total Vaccinations - {country}"
    )
    st.plotly_chart(fig_vacc, use_container_width=True)

# --- Download Data Button ---
st.subheader("📥 Download Filtered Data")
csv = filtered_data.to_csv(index=False)
st.download_button(
    label="Download CSV",
    data=csv,
    file_name="covid_data_filtered.csv",
    mime="text/csv"
)
