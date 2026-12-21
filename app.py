from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# --------------------------------------------------
# 1. Configure the Streamlit page
# --------------------------------------------------
st.set_page_config(
    page_title="NYC Airbnb Interactive Dashboard",
    page_icon="🏙️",
    layout="wide",
)

# --------------------------------------------------
# 2. Load and validate the cleaned Airbnb dataset
# --------------------------------------------------
DATA_FILE = Path(__file__).resolve().parent / "AB_NYC_2019_Stage1_Cleaned.csv"

REQUIRED_COLUMNS = {
    "neighbourhood_group",
    "room_type",
    "price",
    "number_of_reviews",
    "neighbourhood",
}


@st.cache_data(show_spinner="Loading the Airbnb dataset...")
def load_data(file_path: str) -> pd.DataFrame:
    data = pd.read_csv(file_path)

    missing_columns = REQUIRED_COLUMNS.difference(data.columns)
    if missing_columns:
        raise ValueError(
            "The dataset is missing required columns: "
            + ", ".join(sorted(missing_columns))
        )

    # Ensure numeric fields are handled consistently.
    data["price"] = pd.to_numeric(data["price"], errors="coerce")
    data["number_of_reviews"] = pd.to_numeric(
        data["number_of_reviews"], errors="coerce"
    ).fillna(0)

    # Remove rows that cannot be used by the dashboard's filters/charts.
    data = data.dropna(
        subset=["neighbourhood_group", "room_type", "price"]
    ).copy()
    return data


if not DATA_FILE.exists():
    st.error(
        "Dataset file not found. Make sure "
        "AB_NYC_2019_Stage1_Cleaned.csv is in the same folder as app.py."
    )
    st.stop()

try:
    df = load_data(str(DATA_FILE))
except Exception as error:
    st.error(f"Could not load the dataset: {error}")
    st.stop()

if df.empty:
    st.error("The dataset does not contain any usable records.")
    st.stop()

# --------------------------------------------------
# 3. Dashboard title and description
# --------------------------------------------------
st.title("NYC Airbnb Interactive Dashboard – 2019")
st.write(
    "Explore Airbnb listings, prices, and reviews across New York City. "
    "Use the filters in the sidebar to interact with all dashboard visuals."
)

# --------------------------------------------------
# 4. Project team
# --------------------------------------------------
st.markdown("---")
st.subheader("Project Team")

team_col1, team_col2 = st.columns(2)
with team_col1:
    st.markdown("**Jana Albaw**")
with team_col2:
    st.markdown("**Abdallah Alturk**")

st.markdown("---")

# --------------------------------------------------
# 5. Dataset description and overview
# --------------------------------------------------
st.subheader("About the Dataset")
st.write(
    "This dashboard uses the NYC Airbnb Open Data (2019) dataset. "
    "It contains Airbnb listings across New York City and provides "
    "information about prices, locations, room types, availability, "
    "hosts, and customer reviews."
)

info_col1, info_col2, info_col3 = st.columns(3)
info_col1.metric("Total Records", f"{len(df):,}")
info_col2.metric("Total Columns", f"{len(df.columns):,}")
info_col3.metric(
    "Neighbourhood Groups",
    f"{df['neighbourhood_group'].nunique():,}",
)

st.markdown("---")

# --------------------------------------------------
# 6. Interactive sidebar filters
# --------------------------------------------------
st.sidebar.header("Dashboard Filters")

neighbourhoods = sorted(df["neighbourhood_group"].dropna().unique().tolist())
room_types = sorted(df["room_type"].dropna().unique().tolist())

selected_neighbourhoods = st.sidebar.multiselect(
    "Select Neighbourhood Group",
    options=neighbourhoods,
    default=neighbourhoods,
)

selected_room_types = st.sidebar.multiselect(
    "Select Room Type",
    options=room_types,
    default=room_types,
)

price_min = int(df["price"].min())
price_max = int(df["price"].max())

# Streamlit sliders require the minimum and maximum to differ.
if price_min == price_max:
    selected_price_range = (price_min, price_max)
    st.sidebar.caption(f"All available listings have a price of ${price_min}.")
else:
    selected_price_range = st.sidebar.slider(
        "Select Price Range ($)",
        min_value=price_min,
        max_value=price_max,
        value=(price_min, price_max),
        step=max(1, (price_max - price_min) // 100),
    )

# --------------------------------------------------
# 7. Apply all selected filters
# --------------------------------------------------
filtered_df = df[
    df["neighbourhood_group"].isin(selected_neighbourhoods)
    & df["room_type"].isin(selected_room_types)
    & df["price"].between(selected_price_range[0], selected_price_range[1])
].copy()

st.caption(f"Showing {len(filtered_df):,} of {len(df):,} listings")

# --------------------------------------------------
# 8. Key Performance Indicators (KPIs)
# --------------------------------------------------
kpi1, kpi2, kpi3 = st.columns(3)
kpi1.metric("Total Listings", f"{len(filtered_df):,}")

average_price = filtered_df["price"].mean() if not filtered_df.empty else None
kpi2.metric(
    "Average Price",
    f"${average_price:,.2f}" if average_price is not None else "N/A",
)

kpi3.metric(
    "Total Reviews",
    f"{int(filtered_df['number_of_reviews'].sum()):,}",
)

st.divider()

# --------------------------------------------------
# 9–14. Six interactive charts
# --------------------------------------------------
st.subheader("Interactive Data Visualizations")

if filtered_df.empty:
    st.warning(
        "No listings match the selected filters. "
        "Please change one or more filters in the sidebar."
    )
else:
    # Chart 1: Number of listings by neighbourhood group.
    listings = (
        filtered_df.groupby("neighbourhood_group", observed=False)
        .size()
        .reset_index(name="Number of Listings")
    )
    fig1 = px.bar(
        listings,
        x="neighbourhood_group",
        y="Number of Listings",
        color="neighbourhood_group",
        title="Listings Distribution Across NYC Boroughs",
        labels={
            "neighbourhood_group": "Neighbourhood Group",
            "Number of Listings": "Number of Listings",
        },
    )
    st.plotly_chart(fig1, width="stretch")

    # Chart 2: Average price by room type.
    prices = (
        filtered_df.groupby("room_type", observed=False)["price"]
        .mean()
        .reset_index(name="Average Price")
    )
    fig2 = px.bar(
        prices,
        x="room_type",
        y="Average Price",
        color="room_type",
        title="Average Price by Room Type",
        labels={
            "room_type": "Room Type",
            "Average Price": "Average Price ($)",
        },
    )
    st.plotly_chart(fig2, width="stretch")

    # Chart 3: Total reviews by neighbourhood group.
    reviews = (
        filtered_df.groupby("neighbourhood_group", observed=False)[
            "number_of_reviews"
        ]
        .sum()
        .reset_index(name="Total Reviews")
    )
    fig3 = px.bar(
        reviews,
        x="neighbourhood_group",
        y="Total Reviews",
        color="neighbourhood_group",
        title="Total Reviews Across NYC Boroughs",
        labels={
            "neighbourhood_group": "Neighbourhood Group",
            "Total Reviews": "Total Reviews",
        },
    )
    st.plotly_chart(fig3, width="stretch")

    # Chart 4: Average price by neighbourhood group.
    avg_prices = (
        filtered_df.groupby("neighbourhood_group", observed=False)["price"]
        .mean()
        .reset_index(name="Average Price")
    )
    fig4 = px.bar(
        avg_prices,
        x="neighbourhood_group",
        y="Average Price",
        color="neighbourhood_group",
        title="Average Airbnb Price Across NYC Boroughs",
        labels={
            "neighbourhood_group": "Neighbourhood Group",
            "Average Price": "Average Price ($)",
        },
    )
    st.plotly_chart(fig4, width="stretch")

    # Chart 5: Room type distribution by neighbourhood group.
    room_distribution = (
        filtered_df.groupby(
            ["neighbourhood_group", "room_type"], observed=False
        )
        .size()
        .reset_index(name="Number of Listings")
    )
    fig5 = px.bar(
        room_distribution,
        x="neighbourhood_group",
        y="Number of Listings",
        color="room_type",
        barmode="stack",
        title="Room Type Distribution Across NYC Boroughs",
        labels={
            "neighbourhood_group": "Neighbourhood Group",
            "Number of Listings": "Number of Listings",
            "room_type": "Room Type",
        },
    )
    st.plotly_chart(fig5, width="stretch")

    # Chart 6: Relationship between price and number of reviews.
    fig6 = px.scatter(
        filtered_df,
        x="price",
        y="number_of_reviews",
        color="neighbourhood_group",
        hover_data=["room_type", "neighbourhood"],
        title="Relationship Between Price and Number of Reviews",
        labels={
            "price": "Price ($)",
            "number_of_reviews": "Number of Reviews",
            "neighbourhood_group": "Neighbourhood Group",
        },
    )
    st.plotly_chart(fig6, width="stretch")

# --------------------------------------------------
# 15. Project footer
# --------------------------------------------------
st.divider()
st.caption(
    "NYC Airbnb Interactive Dashboard – 2019 | "
    "Developed by Jana Albaw and Abdallah Alturk"
)
