import streamlit as st
import pandas as pd
import math
from pathlib import Path

# -----------------------------------------------------------------------------
# Page config
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title='GDP Dashboard',
    page_icon=':earth_americas:',
    layout="wide"
)

# -----------------------------------------------------------------------------
# Load Data
# -----------------------------------------------------------------------------
@st.cache_data
def get_gdp_data():
    """Load and reshape GDP data from CSV."""
    DATA_FILENAME = Path(__file__).parent / 'data/gdp_data.csv'
    raw_gdp_df = pd.read_csv(DATA_FILENAME)

    MIN_YEAR = 1960
    MAX_YEAR = 2022

    gdp_df = raw_gdp_df.melt(
        ['Country Code', 'Country Name'],
        [str(x) for x in range(MIN_YEAR, MAX_YEAR + 1)],
        'Year',
        'GDP',
    )
    gdp_df['Year'] = pd.to_numeric(gdp_df['Year'])
    return gdp_df


gdp_df = get_gdp_data()

# -----------------------------------------------------------------------------
# Sidebar Navigation
# -----------------------------------------------------------------------------
st.sidebar.title("🌍 GDP Dashboard")
page = st.sidebar.radio("Go to", ["Overview", "Trends", "Comparisons", "About"])

# Common filters
min_value, max_value = gdp_df['Year'].min(), gdp_df['Year'].max()

from_year, to_year = st.sidebar.slider(
    "Select Years",
    min_value=min_value,
    max_value=max_value,
    value=[2000, 2020]
)

countries = gdp_df['Country Code'].unique()
selected_countries = st.sidebar.multiselect(
    "Select Countries",
    countries,
    ['DEU', 'FRA', 'GBR', 'BRA', 'MEX', 'JPN']
)

filtered_gdp_df = gdp_df[
    (gdp_df['Country Code'].isin(selected_countries))
    & (gdp_df['Year'] >= from_year)
    & (gdp_df['Year'] <= to_year)
]

# -----------------------------------------------------------------------------
# Overview Section
# -----------------------------------------------------------------------------
if page == "Overview":
    st.title("🌍 Global GDP Dashboard")

    st.markdown("""
    This dashboard explores GDP data from the [World Bank Open Data](https://data.worldbank.org/).
    You can filter by year range and countries to analyze economic trends.
    """)

    # KPI Metrics
    st.subheader("📊 Key Indicators")
    col1, col2, col3 = st.columns(3)

    total_gdp = filtered_gdp_df.groupby("Year")["GDP"].sum().iloc[-1] / 1e12
    avg_gdp = filtered_gdp_df.groupby("Year")["GDP"].mean().iloc[-1] / 1e9
    num_countries = len(selected_countries)

    col1.metric("🌐 Total GDP (latest)", f"${total_gdp:,.2f} Trillion")
    col2.metric("📈 Avg GDP per Country", f"${avg_gdp:,.2f} B")
    col3.metric("🏳️ Selected Countries", f"{num_countries}")

    st.divider()
    st.subheader("📅 GDP Over Time (All Selected Countries)")
    st.line_chart(filtered_gdp_df, x="Year", y="GDP", color="Country Code")

# -----------------------------------------------------------------------------
# Trends Section
# -----------------------------------------------------------------------------
elif page == "Trends":
    st.title("📈 GDP Trends")

    st.subheader("GDP Growth Comparison")
    first_year = gdp_df[gdp_df['Year'] == from_year]
    last_year = gdp_df[gdp_df['Year'] == to_year]

    cols = st.columns(4)
    for i, country in enumerate(selected_countries):
        col = cols[i % 4]
        with col:
            try:
                first_gdp = first_year[first_year['Country Code'] == country]['GDP'].iat[0] / 1e9
                last_gdp = last_year[last_year['Country Code'] == country]['GDP'].iat[0] / 1e9
                growth = f"{last_gdp / first_gdp:,.2f}x" if first_gdp > 0 else "n/a"
                delta_color = "normal" if first_gdp > 0 else "off"
            except:
                first_gdp, last_gdp, growth, delta_color = 0, 0, "n/a", "off"

            st.metric(
                label=f"{country} GDP",
                value=f"{last_gdp:,.0f} B",
                delta=growth,
                delta_color=delta_color
            )

# -----------------------------------------------------------------------------
# Comparisons Section
# -----------------------------------------------------------------------------
elif page == "Comparisons":
    st.title("⚖️ Country Comparisons")

    st.subheader(f"GDP Ranking in {to_year}")
    ranking = (
        gdp_df[gdp_df["Year"] == to_year]
        .groupby(["Country Code", "Country Name"])["GDP"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    st.bar_chart(ranking)

    st.subheader("GDP Distribution (Pie Chart)")
    dist = filtered_gdp_df.groupby("Country Code")["GDP"].sum()
    st.write(dist)

    st.pyplot(dist.plot.pie(autopct="%1.1f%%").get_figure())

# -----------------------------------------------------------------------------
# About Section
# -----------------------------------------------------------------------------
elif page == "About":
    st.title("ℹ️ About this Dashboard")
    st.markdown("""
    - **Data Source:** [World Bank Open Data](https://data.worldbank.org/)  
    - **Technologies:** Streamlit, Pandas, Python  
    - **Features:**  
        - Interactive filters  
        - Line & bar charts  
        - GDP growth metrics  
        - Top 10 countries ranking  
    """)

