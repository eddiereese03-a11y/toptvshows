import streamlit as st
import requests
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Top TV Shows", page_icon="📺", layout="wide")

st.title("📺 Top TV Shows from the Past 20 Years")
st.markdown("Discover highly-rated TV shows filtered by your favorite genres")

# Genre filter
genres = ["All", "Comedy", "Drama", "Crime", "Science-Fiction"]
selected_genre = st.selectbox("Select Genre:", genres)

# Caching the API call to avoid repeated requests
@st.cache_data(ttl=3600)
def fetch_tv_shows():
    """Fetch TV shows from TVMaze API"""
    shows = []
    current_year = datetime.now().year
    cutoff_year = current_year - 20
    
    with st.spinner("Fetching TV shows..."):
        # TVMaze API - fetch popular shows
        try:
            # Get shows page by page
            for page in range(0, 20):  # Fetch multiple pages
                response = requests.get(f"https://api.tvmaze.com/shows?page={page}")
                if response.status_code == 200:
                    page_shows = response.json()
                    for show in page_shows:
                        # Filter by premiere year
                        if show.get('premiered'):
                            premiere_year = int(show['premiered'][:4])
                            if premiere_year >= cutoff_year:
                                shows.append(show)
                else:
                    break
        except Exception as e:
            st.error(f"Error fetching data: {e}")
    
    return shows

# Fetch data
all_shows = fetch_tv_shows()

# Filter by genre
def filter_by_genre(shows, genre):
    if genre == "All":
        return shows
    
    filtered = []
    for show in shows:
        show_genres = show.get('genres', [])
        if genre in show_genres:
            filtered.append(show)
    return filtered

filtered_shows = filter_by_genre(all_shows, selected_genre)

# Sort by rating
filtered_shows.sort(key=lambda x: x.get('rating', {}).get('average', 0) or 0, reverse=True)

# Display statistics
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Total Shows", len(all_shows))
with col2:
    st.metric("Filtered Shows", len(filtered_shows))
with col3:
    if filtered_shows:
        avg_rating = sum([s.get('rating', {}).get('average', 0) or 0 for s in filtered_shows]) / len(filtered_shows)
        st.metric("Avg Rating", f"{avg_rating:.1f}")

st.markdown("---")

# Display shows
if filtered_shows:
    # Number of shows to display
    num_shows = st.slider("Number of shows to display:", 10, 100, 30, 10)
    
    for idx, show in enumerate(filtered_shows[:num_shows], 1):
        col1, col2 = st.columns([1, 3])
        
        with col1:
            # Display image if available
            if show.get('image') and show['image'].get('medium'):
                st.image(show['image']['medium'], width=150)
            else:
                st.write("🎬 No image")
        
        with col2:
            # Show details
            st.subheader(f"{idx}. {show.get('name', 'Unknown')}")
            
            # Rating
            rating = show.get('rating', {}).get('average')
            if rating:
                st.markdown(f"⭐ **Rating:** {rating}/10")
            
            # Genres
            genres_list = show.get('genres', [])
            if genres_list:
                st.markdown(f"🎭 **Genres:** {', '.join(genres_list)}")
            
            # Premiered
            premiered = show.get('premiered')
            if premiered:
                st.markdown(f"📅 **Premiered:** {premiered}")
            
            # Summary
            summary = show.get('summary', '')
            if summary:
                # Remove HTML tags
                import re
                clean_summary = re.sub('<[^<]+?>', '', summary)
                st.markdown(f"**Summary:** {clean_summary[:200]}...")
            
            # Link
            if show.get('url'):
                st.markdown(f"[More Info on TVMaze]({show['url']})")
        
        st.markdown("---")
else:
    st.warning(f"No shows found for genre: {selected_genre}")

# Footer
st.markdown("---")
st.markdown("*Data provided by [TVMaze API](https://www.tvmaze.com/api)*")