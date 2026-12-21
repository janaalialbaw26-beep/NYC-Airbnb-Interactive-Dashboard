
import streamlit as st
import pandas as pd
import plotly.express as px

# --------------------------------------------------
# 1. Configure the Streamlit page
# --------------------------------------------------
# Set the page title, icon, and wide layout.
st.set_page_config(
    page_title="NYC Airbnb Interactive Dashboard",
    page_icon="🏙️",
    layout="wide"
)

# --------------------------------------------------
# 2. Load the cleaned Airbnb dataset
# --------------------------------------------------
# Cache the dataset to avoid reloading it every time
# the user interacts with a filter.
@st.cache_data
def load_data():
    return pd.read_csv("AB_NYC_2019_Stage1_Cleaned.csv")

# Load the dataset into a DataFrame.
df = load_data()

# --------------------------------------------------
# 3. Display the dashboard title and description
# --------------------------------------------------
st.title("NYC Airbnb Interactive Dashboard – 2019")
st.write(
    "Explore Airbnb listings, prices, and reviews "
    "across New York City."
)

# --------------------------------------------------
# 4. Create interactive sidebar filters
# --------------------------------------------------
# Allow users to filter the data by neighbourhood group.
st.sidebar.header("Dashboard Filters")

neighbourhoods = sorted(
    df["neighbourhood_group"].dropna().unique()
)

selected_neighbourhoods = st.sidebar.multiselect(
    "Select Neighbourhood Group",
    neighbourhoods,
    default=neighbourhoods
)

# Allow users to select one or more room types.
room_types = sorted(df["room_type"].dropna().unique())

selected_room_types = st.sidebar.multiselect(
    "Select Room Type",
    room_types,
    default=room_types
)

# Allow users to filter listings by price range.
selected_price_range = st.sidebar.slider(
    "Select Price Range ($)",
    min_value=int(df["price"].min()),
    max_value=int(df["price"].max()),
    value=(
        int(df["price"].min()),
        int(df["price"].max())
    ),
    step=10
)

# --------------------------------------------------
# 5. Apply all selected filters
# --------------------------------------------------
# Apply neighbourhood, room type, and price filters together.
filtered_df = df[
    (df["neighbourhood_group"].isin(selected_neighbourhoods)) &
    (df["room_type"].isin(selected_room_types)) &
    (df["price"].between(
        selected_price_range[0],
        selected_price_range[1]
    ))
]

# --------------------------------------------------
# 6. Display Key Performance Indicators (KPIs)
# --------------------------------------------------
# Create three columns to display summary statistics.
col1, col2, col3 = st.columns(3)

# Calculate the total number of listings after filtering.
col1.metric(
    "Total Listings",
    f"{len(filtered_df):,}"
)

# Calculate the average listing price.
# Display N/A if the filtered dataset is empty.
col2.metric(
    "Average Price",
    f"${filtered_df['price'].mean():.2f}"
    if not filtered_df.empty else "N/A"
)

# Calculate the total number of reviews.
col3.metric(
    "Total Reviews",
    f"{filtered_df['number_of_reviews'].sum():,}"
)

# Add a visual divider between the KPIs and charts.
st.divider()

# --------------------------------------------------
# 7. Interactive Chart 1:
# Number of Airbnb Listings by Neighbourhood
# --------------------------------------------------
# Group listings by neighbourhood group and count
# the number of records in each group.
listings = (
    filtered_df.groupby("neighbourhood_group")
    .size()
    .reset_index(name="Number of Listings")
)

# Create an interactive bar chart using Plotly.
fig1 = px.bar(
    listings,
    x="neighbourhood_group",
    y="Number of Listings",
    color="neighbourhood_group",
    title="Listings Distribution Across NYC Boroughs",
    labels={
        "neighbourhood_group": "Neighbourhood Group",
        "Number of Listings": "Number of Listings"
    }
)

# Display the first interactive chart in Streamlit.
st.subheader("Number of Airbnb Listings by Neighbourhood")
st.plotly_chart(fig1, width="stretch")

# --------------------------------------------------
# 8. Interactive Chart 2:
# Average Airbnb Price by Room Type
# --------------------------------------------------
# Group the filtered data by room type and calculate
# the average price for each room type.
prices = (
    filtered_df.groupby("room_type")["price"]
    .mean()
    .reset_index()
)

# Create an interactive bar chart showing average prices.
fig2 = px.bar(
    prices,
    x="room_type",
    y="price",
    color="room_type",
    title="Average Price by Room Type",
    labels={
        "room_type": "Room Type",
        "price": "Average Price ($)"
    }
)

# Display the second interactive chart in Streamlit.
st.subheader("Average Airbnb Price by Room Type")
st.plotly_chart(fig2, width="stretch")

# --------------------------------------------------
# 9. Interactive Chart 3:
# Number of Reviews by Neighbourhood Group
# --------------------------------------------------
# Group the filtered data by neighbourhood group
# and calculate the total number of reviews.
reviews = (
    filtered_df.groupby("neighbourhood_group")["number_of_reviews"]
    .sum()
    .reset_index()
)

# Create an interactive bar chart for total reviews.
fig3 = px.bar(
    reviews,
    x="neighbourhood_group",
    y="number_of_reviews",
    color="neighbourhood_group",
    title="Total Reviews Across NYC Boroughs",
    labels={
        "neighbourhood_group": "Neighbourhood Group",
        "number_of_reviews": "Total Reviews"
    }
)

# Display the third interactive chart.
st.subheader("Number of Reviews by Neighbourhood Group")
st.plotly_chart(fig3, width="stretch")

# --------------------------------------------------
# 10. Interactive Chart 4:
# Average Price by Neighbourhood Group
# --------------------------------------------------
# Group the filtered data by neighbourhood group
# and calculate the average listing price.
avg_prices = (
    filtered_df.groupby("neighbourhood_group")["price"]
    .mean()
    .reset_index()
)

# Create an interactive bar chart for average prices.
fig4 = px.bar(
    avg_prices,
    x="neighbourhood_group",
    y="price",
    color="neighbourhood_group",
    title="Average Airbnb Price Across NYC Boroughs",
    labels={
        "neighbourhood_group": "Neighbourhood Group",
        "price": "Average Price ($)"
    }
)

# Display the fourth interactive chart.
st.subheader("Average Price by Neighbourhood Group")
st.plotly_chart(fig4, width="stretch")

# --------------------------------------------------
# 11. Interactive Chart 5:
# Room Type Distribution by Neighbourhood Group
# --------------------------------------------------
# Count the number of listings for each room type
# within every neighbourhood group.
room_distribution = (
    filtered_df.groupby(
        ["neighbourhood_group", "room_type"]
    )
    .size()
    .reset_index(name="Number of Listings")
)

# Create a stacked bar chart to compare room types
# across different neighbourhood groups.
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
        "room_type": "Room Type"
    }
)

# Display the fifth interactive chart.
st.subheader("Room Type Distribution by Neighbourhood Group")
st.plotly_chart(fig5, width="stretch")

# --------------------------------------------------
# 12. Interactive Chart 6:
# Price vs. Number of Reviews
# --------------------------------------------------
# Explore the relationship between listing prices
# and the number of reviews.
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
        "neighbourhood_group": "Neighbourhood Group"
    }
)

# Display the sixth interactive chart.
st.subheader("Price vs. Number of Reviews")
st.plotly_chart(fig6, width="stretch")
