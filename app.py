import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from ast import literal_eval

# -----------------------------
# Page configuration
# -----------------------------
st.set_page_config(
    page_title="Music Streaming Dashboard",
    layout="wide"
)

sns.set_theme(style="whitegrid")

# -----------------------------
# Load data (robust & safe)
# -----------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("data_final.csv")

    # Clean column names
    df.columns = df.columns.str.strip()

    # Artist
    if "Artist" in df.columns:
        df["Artist"] = df["Artist"].fillna("Unknown Artist").astype(str)
    else:
        st.error("❌ 'Artist' column not found in dataset")
        st.stop()

    # Streams
    if "Streams" in df.columns:
        df["Streams"] = pd.to_numeric(df["Streams"], errors="coerce").fillna(0)
    else:
        st.error("❌ 'Streams' column not found in dataset")
        st.stop()

    # Position
    if "Position" in df.columns:
        df["Position"] = pd.to_numeric(df["Position"], errors="coerce")

    # Date
    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

    # Genre
    if "Genre" in df.columns:
        df["Genre"] = df["Genre"].fillna("[]")
        df["Genre"] = df["Genre"].apply(
            lambda x: literal_eval(x) if isinstance(x, str) else []
        )
    else:
        df["Genre"] = [[] for _ in range(len(df))]

    return df


# Load dataset
df = load_data()

# -----------------------------
# Sidebar filters
# -----------------------------
st.sidebar.title("Filters")

artist_options = sorted(df["Artist"].unique())

selected_artists = st.sidebar.multiselect(
    "Select Artist(s)",
    options=artist_options,
    default=artist_options[:5]
)

filtered_df = df[df["Artist"].isin(selected_artists)]

# -----------------------------
# Main title
# -----------------------------
st.title("🎵 Music Streaming Dashboard")
st.markdown(
    "Interactive dashboard analyzing song popularity, artists, and genres "
    "using a reduced dataset for web deployment."
)

# -----------------------------
# KPIs
# -----------------------------
col1, col2, col3 = st.columns(3)

col1.metric("Total Songs", len(filtered_df))
col2.metric("Unique Artists", filtered_df["Artist"].nunique())
col3.metric("Total Streams", f"{int(filtered_df['Streams'].sum()):,}")

# -----------------------------
# Visualization 1: Streams distribution
# -----------------------------
st.subheader("Distribution of Streams")
fig, ax = plt.subplots()
sns.histplot(filtered_df["Streams"], bins=30, kde=True, ax=ax)
st.pyplot(fig)

# -----------------------------
# Visualization 2: Position vs Streams
# -----------------------------
if "Position" in filtered_df.columns:
    st.subheader("Chart Position vs Streams")
    fig, ax = plt.subplots()
    sns.scatterplot(data=filtered_df, x="Position", y="Streams", ax=ax)
    st.pyplot(fig)

# -----------------------------
# Visualization 3: Top 10 Songs
# -----------------------------
st.subheader("Top 10 Most Streamed Songs")
top_songs = filtered_df.sort_values("Streams", ascending=False).head(10)

fig, ax = plt.subplots(figsize=(10, 5))
sns.barplot(data=top_songs, x="Streams", y="Track Name", ax=ax)
st.pyplot(fig)

# -----------------------------
# Visualization 4: Top Artists
# -----------------------------
st.subheader("Top 10 Artists by Total Streams")
top_artists = (
    filtered_df.groupby("Artist")["Streams"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

fig, ax = plt.subplots()
top_artists.plot(kind="barh", ax=ax)
st.pyplot(fig)

# -----------------------------
# Visualization 5: Streams over time
# -----------------------------
if "Date" in filtered_df.columns:
    st.subheader("Streams Over Time")
    fig, ax = plt.subplots()
    sns.lineplot(data=filtered_df, x="Date", y="Streams", ax=ax)
    st.pyplot(fig)

# -----------------------------
# Visualization 6: Genre distribution
# -----------------------------
st.subheader("Most Common Genres")
genre_df = filtered_df.explode("Genre")
top_genres = genre_df["Genre"].value_counts().head(10)

fig, ax = plt.subplots()
top_genres.plot(kind="bar", ax=ax)
st.pyplot(fig)

# -----------------------------
# Dataset preview
# -----------------------------
st.subheader("Dataset Preview")
st.dataframe(filtered_df.head(20))
