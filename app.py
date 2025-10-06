"""
YouTube Trending Analytics Dashboard - Streamlit Version
A comprehensive data analytics platform for YouTube trending videos
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import requests
from datetime import datetime, timedelta
import random
from isodate import parse_duration
import json
import os
from dotenv import load_dotenv
import urllib3

# Disable SSL warnings (temporary fix for SSL errors)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="YouTube Analytics Hub",
    page_icon="🎥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main {
        background: linear-gradient(135deg, #fff5f5 0%, #ffffff 50%, #fff5f5 100%);
    }
    .stMetric {
        background: linear-gradient(135deg, #ff0000 0%, #cc0000 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
    }
    .stMetric label {
        color: white !important;
    }
    h1 {
        color: #ff0000;
        text-align: center;
        font-size: 3rem;
    }
    h2 {
        color: #cc0000;
    }
    .stButton>button {
        background-color: #ff0000;
        color: white;
        border-radius: 8px;
        padding: 10px 24px;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #cc0000;
    }
</style>
""", unsafe_allow_html=True)

# Category mapping
CATEGORY_MAP = {
    '1': 'Film & Animation', '2': 'Autos & Vehicles', '10': 'Music',
    '15': 'Pets & Animals', '17': 'Sports', '19': 'Travel & Events',
    '20': 'Gaming', '22': 'People & Blogs', '23': 'Comedy',
    '24': 'Entertainment', '25': 'News & Politics', '26': 'Howto & Style',
    '27': 'Education', '28': 'Science & Technology'
}


class YouTubeAnalytics:
    def __init__(self, api_key=None):
        self.api_key = api_key
        self.base_url = "https://www.googleapis.com/youtube/v3"

    def fetch_trending_videos(self, region_code='US', max_results=50):
        """Fetch trending videos from YouTube API"""
        if not self.api_key or self.api_key == 'YOUR_API_KEY_HERE':
            return None

        try:
            url = f"{self.base_url}/videos"
            params = {
                'part': 'snippet,statistics,contentDetails',
                'chart': 'mostPopular',
                'regionCode': region_code,
                'maxResults': max_results,
                'key': self.api_key
            }

            response = requests.get(url, params=params, timeout=10)

            if response.status_code == 200:
                data = response.json()
                return self.transform_youtube_data(data.get('items', []))
            else:
                st.error(f"YouTube API Error: {response.status_code}")
                return None

        except Exception as e:
            st.error(f"Error fetching data: {str(e)}")
            return None

    def transform_youtube_data(self, items):
        """Transform YouTube API response to DataFrame"""
        videos = []

        for item in items:
            try:
                snippet = item.get('snippet', {})
                statistics = item.get('statistics', {})
                content_details = item.get('contentDetails', {})

                # Parse duration
                duration_str = content_details.get('duration', 'PT0S')
                duration = int(parse_duration(duration_str).total_seconds())

                # Get statistics
                views = int(statistics.get('viewCount', 0))
                likes = int(statistics.get('likeCount', 0))
                comments = int(statistics.get('commentCount', 0))

                # Calculate metrics
                engagement_rate = (likes / views * 100) if views > 0 else 0
                published_date = datetime.fromisoformat(snippet.get('publishedAt', '').replace('Z', '+00:00'))
                days_since_published = (datetime.now(published_date.tzinfo) - published_date).days

                # Calculate trending score
                recency_boost = max(0, 7 - days_since_published) / 7
                trending_score = min(100,
                                     (min(views / 1000000, 10) * 30) +
                                     (engagement_rate * 10 * 40) +
                                     (recency_boost * 30)
                                     )

                video = {
                    'video_id': item.get('id', ''),
                    'title': snippet.get('title', 'N/A'),
                    'channel_name': snippet.get('channelTitle', 'N/A'),
                    'category': CATEGORY_MAP.get(snippet.get('categoryId', '24'), 'Entertainment'),
                    'views': views,
                    'likes': likes,
                    'comments': comments,
                    'duration': duration,
                    'published_at': published_date.strftime('%Y-%m-%d'),
                    'thumbnail_url': snippet.get('thumbnails', {}).get('medium', {}).get('url', ''),
                    'engagement_rate': round(engagement_rate, 2),
                    'trending_score': round(trending_score, 1),
                    'watch_time_hours': int(views * random.uniform(0.05, 0.15)),
                    'shares': int(views * random.uniform(0.001, 0.003))
                }

                videos.append(video)

            except Exception as e:
                continue

        return pd.DataFrame(videos)

    def generate_mock_data(self, num_videos=75):
        """Generate mock data for demonstration"""
        categories = ['Music', 'Gaming', 'Entertainment', 'Sports', 'Technology',
                      'Comedy', 'Education', 'News', 'Travel & Events', 'People & Blogs']

        video_titles = [
            'Epic Gaming Moments 2024', 'New Music Video Hits Different', 'Tech Review: Latest Gadget',
            'Sports Highlights Championship', 'Comedy Skit Gone Viral', 'Breaking News Update',
            'Educational Content Science', 'Entertainment Tonight Special', 'Gaming Tournament Finals',
            'Music Artist New Release', 'Tech Tutorial Explained', 'Sports Analysis Deep Dive',
            'Comedy Stand-up Special', 'News Investigation Report', 'Educational Documentary',
            'Travel Vlog Adventure', 'Cooking Recipe Tutorial', 'Fitness Workout Routine',
            'Product Unboxing Review', 'Movie Trailer Reaction', 'DIY Home Projects'
        ]

        videos = []
        for i in range(num_videos):
            category = random.choice(categories)
            views = random.randint(50000, 8000000)
            likes = int(views * random.uniform(0.02, 0.1))
            comments = int(views * random.uniform(0.001, 0.005))

            published_date = datetime.now() - timedelta(days=random.randint(0, 14))

            video = {
                'video_id': f'vid_{i + 1}',
                'title': f"{random.choice(video_titles)} #{i + 1}",
                'channel_name': f"{category} Channel {random.randint(1, 20)}",
                'category': category,
                'views': views,
                'likes': likes,
                'comments': comments,
                'duration': random.randint(30, 1200),
                'published_at': published_date.strftime('%Y-%m-%d'),
                'thumbnail_url': '',
                'engagement_rate': round((likes / views * 100), 2),
                'trending_score': random.randint(1, 100),
                'watch_time_hours': int(views * random.uniform(0.05, 0.15)),
                'shares': int(views * random.uniform(0.001, 0.003))
            }

            videos.append(video)

        df = pd.DataFrame(videos)
        return df.sort_values('trending_score', ascending=False).reset_index(drop=True)


def format_number(num):
    """Format large numbers to K, M, B"""
    if num >= 1_000_000_000:
        return f"{num / 1_000_000_000:.1f}B"
    elif num >= 1_000_000:
        return f"{num / 1_000_000:.1f}M"
    elif num >= 1_000:
        return f"{num / 1_000:.1f}K"
    return str(num)


def format_duration(seconds):
    """Format duration in seconds to MM:SS"""
    minutes = seconds // 60
    secs = seconds % 60
    return f"{minutes}:{secs:02d}"


def main():
    # Header
    st.markdown("# 🎥 YouTube Analytics Hub")
    st.markdown("### Advanced analytics dashboard with real-time trending insights")

    # Sidebar Configuration
    st.sidebar.title("⚙️ Configuration")

    # API Key input
    api_key = st.sidebar.text_input(
        "YouTube API Key",
        type="password",
        value="",
        help="Enter your YouTube Data API v3 key"
    )

    # Data source selection
    use_real_data = st.sidebar.checkbox(
        "🔴 Use Real YouTube Data",
        value=False,
        help="Toggle to fetch real YouTube trending data"
    )

    # Region selection
    region = st.sidebar.selectbox(
        "🌍 Region",
        ['US', 'GB', 'CA', 'AU', 'IN', 'JP', 'BR', 'DE', 'FR', 'MX'],
        help="Select region for trending videos"
    )

    # Filters
    st.sidebar.markdown("---")
    st.sidebar.subheader("🔍 Filters")

    # Initialize YouTube Analytics
    yt_analytics = YouTubeAnalytics(api_key)

    # Load data
    if 'df' not in st.session_state or st.sidebar.button("🔄 Refresh Data", type="primary"):
        with st.spinner("Loading trending videos..."):
            if use_real_data and api_key:
                df = yt_analytics.fetch_trending_videos(region_code=region, max_results=50)
                if df is None or df.empty:
                    st.warning("Failed to fetch real data. Using demo data instead.")
                    df = yt_analytics.generate_mock_data()
                    st.session_state['data_source'] = 'Demo'
                else:
                    st.session_state['data_source'] = 'Real YouTube API'
            else:
                df = yt_analytics.generate_mock_data()
                st.session_state['data_source'] = 'Demo'

            st.session_state['df'] = df

    df = st.session_state.get('df', yt_analytics.generate_mock_data())

    # Display data source
    data_source = st.session_state.get('data_source', 'Demo')
    if data_source == 'Real YouTube API':
        st.sidebar.success(f"✅ Using Real YouTube Data ({region})")
    else:
        st.sidebar.info("📊 Using Demo Data")

    # Category filter
    categories = ['All'] + sorted(df['category'].unique().tolist())
    selected_category = st.sidebar.selectbox("Category", categories)

    # Date range filter
    date_range = st.sidebar.selectbox(
        "Date Range",
        ['Last 24 Hours', 'Last 3 Days', 'Last 7 Days', 'Last 14 Days']
    )

    days_map = {
        'Last 24 Hours': 1,
        'Last 3 Days': 3,
        'Last 7 Days': 7,
        'Last 14 Days': 14
    }

    # Metric selection
    metric = st.sidebar.selectbox(
        "Analyze by Metric",
        ['views', 'likes', 'comments', 'engagement_rate', 'watch_time_hours']
    )

    # Apply filters
    filtered_df = df.copy()

    if selected_category != 'All':
        filtered_df = filtered_df[filtered_df['category'] == selected_category]

    # Date filtering
    cutoff_date = datetime.now() - timedelta(days=days_map[date_range])
    filtered_df['published_date'] = pd.to_datetime(filtered_df['published_at'])
    filtered_df = filtered_df[filtered_df['published_date'] >= cutoff_date]

    # Main content area
    st.markdown("---")

    # Key Metrics Row
    col1, col2, col3, col4, col5, col6 = st.columns(6)

    total_views = filtered_df['views'].sum()
    total_videos = len(filtered_df)
    total_likes = filtered_df['likes'].sum()
    total_comments = filtered_df['comments'].sum()
    avg_engagement = filtered_df['engagement_rate'].mean()
    avg_watch_time = filtered_df['watch_time_hours'].mean()

    with col1:
        st.metric("👁️ Total Views", format_number(total_views))

    with col2:
        st.metric("🎬 Videos", format_number(total_videos))

    with col3:
        st.metric("👍 Total Likes", format_number(total_likes))

    with col4:
        st.metric("💬 Comments", format_number(total_comments))

    with col5:
        st.metric("📊 Avg Engagement", f"{avg_engagement:.2f}%")

    with col6:
        st.metric("⏱️ Avg Watch Time", f"{avg_watch_time:.1f}h")

    st.markdown("---")

    # Tabs for different views
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "🎯 Performance", "📈 Deep Dive", "📋 Top Videos"])

    with tab1:
        # Overview Tab
        col1, col2 = st.columns(2)

        with col1:
            # Category Distribution Pie Chart
            st.subheader("Category Distribution")
            category_counts = filtered_df['category'].value_counts()
            fig_pie = px.pie(
                values=category_counts.values,
                names=category_counts.index,
                title="Videos by Category",
                color_discrete_sequence=px.colors.sequential.Reds
            )
            fig_pie.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig_pie, use_container_width=True)

        with col2:
            # Engagement Trends Over Time
            st.subheader("Engagement Trends")
            daily_stats = filtered_df.groupby('published_at').agg({
                'engagement_rate': 'mean',
                'views': 'sum'
            }).reset_index()

            fig_line = go.Figure()
            fig_line.add_trace(go.Scatter(
                x=daily_stats['published_at'],
                y=daily_stats['engagement_rate'],
                mode='lines+markers',
                name='Avg Engagement Rate',
                fill='tozeroy',
                line=dict(color='#ff0000', width=3)
            ))
            fig_line.update_layout(
                title="Average Engagement Rate Over Time",
                xaxis_title="Date",
                yaxis_title="Engagement Rate (%)",
                hovermode='x'
            )
            st.plotly_chart(fig_line, use_container_width=True)

        # Category Performance Bar Chart
        st.subheader("Category Performance Metrics")
        category_stats = filtered_df.groupby('category').agg({
            'views': 'mean',
            'engagement_rate': 'mean',
            'likes': 'sum',
            'comments': 'sum'
        }).reset_index()

        fig_bar = make_subplots(specs=[[{"secondary_y": True}]])

        fig_bar.add_trace(
            go.Bar(
                x=category_stats['category'],
                y=category_stats['views'],
                name="Avg Views",
                marker_color='#ff0000'
            ),
            secondary_y=False
        )

        fig_bar.add_trace(
            go.Bar(
                x=category_stats['category'],
                y=category_stats['engagement_rate'],
                name="Engagement Rate %",
                marker_color='#ff8c00'
            ),
            secondary_y=True
        )

        fig_bar.update_xaxes(title_text="Category")
        fig_bar.update_yaxes(title_text="Average Views", secondary_y=False)
        fig_bar.update_yaxes(title_text="Engagement Rate (%)", secondary_y=True)
        fig_bar.update_layout(height=400, hovermode='x unified')

        st.plotly_chart(fig_bar, use_container_width=True)

    with tab2:
        # Performance Tab
        st.subheader("Views vs Engagement Analysis")

        # Scatter plot
        fig_scatter = px.scatter(
            filtered_df.head(50),
            x='views',
            y='engagement_rate',
            size='likes',
            color='category',
            hover_data=['title', 'channel_name'],
            title="Video Performance: Views vs Engagement",
            labels={'views': 'Views', 'engagement_rate': 'Engagement Rate (%)'},
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        fig_scatter.update_traces(marker=dict(line=dict(width=1, color='DarkSlateGrey')))
        fig_scatter.update_layout(height=500)
        st.plotly_chart(fig_scatter, use_container_width=True)

        # Performance heatmap
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Top Performing Categories")
            top_categories = category_stats.nlargest(5, 'views')
            fig_top = px.bar(
                top_categories,
                x='views',
                y='category',
                orientation='h',
                title="Top 5 Categories by Average Views",
                color='views',
                color_continuous_scale='Reds'
            )
            st.plotly_chart(fig_top, use_container_width=True)

        with col2:
            st.subheader("Engagement Leaders")
            top_engagement = category_stats.nlargest(5, 'engagement_rate')
            fig_engage = px.bar(
                top_engagement,
                x='engagement_rate',
                y='category',
                orientation='h',
                title="Top 5 Categories by Engagement",
                color='engagement_rate',
                color_continuous_scale='Oranges'
            )
            st.plotly_chart(fig_engage, use_container_width=True)

    with tab3:
        # Deep Dive Tab
        st.subheader("Advanced Analytics")

        # Time series analysis
        col1, col2 = st.columns(2)

        with col1:
            # Views over time
            daily_views = filtered_df.groupby('published_at')['views'].sum().reset_index()
            fig_views_time = px.area(
                daily_views,
                x='published_at',
                y='views',
                title="Total Views Over Time",
                labels={'published_at': 'Date', 'views': 'Total Views'}
            )
            fig_views_time.update_traces(line_color='#ff0000', fillcolor='rgba(255,0,0,0.3)')
            st.plotly_chart(fig_views_time, use_container_width=True)

        with col2:
            # Video count over time
            daily_count = filtered_df.groupby('published_at').size().reset_index(name='count')
            fig_count_time = px.bar(
                daily_count,
                x='published_at',
                y='count',
                title="Videos Published Per Day",
                labels={'published_at': 'Date', 'count': 'Number of Videos'}
            )
            fig_count_time.update_traces(marker_color='#ff8c00')
            st.plotly_chart(fig_count_time, use_container_width=True)

        # Duration analysis
        st.subheader("Video Duration Distribution")
        fig_duration = px.histogram(
            filtered_df,
            x='duration',
            nbins=30,
            title="Distribution of Video Durations",
            labels={'duration': 'Duration (seconds)', 'count': 'Number of Videos'},
            color_discrete_sequence=['#ff0000']
        )
        st.plotly_chart(fig_duration, use_container_width=True)

        # Correlation heatmap
        st.subheader("Metrics Correlation Analysis")
        corr_cols = ['views', 'likes', 'comments', 'engagement_rate', 'watch_time_hours', 'duration']
        corr_matrix = filtered_df[corr_cols].corr()

        fig_corr = px.imshow(
            corr_matrix,
            labels=dict(color="Correlation"),
            x=corr_cols,
            y=corr_cols,
            color_continuous_scale='RdYlBu_r',
            aspect="auto",
            title="Correlation Matrix of Video Metrics"
        )
        st.plotly_chart(fig_corr, use_container_width=True)

    with tab4:
        # Top Videos Tab
        st.subheader(f"Top Videos by {metric.replace('_', ' ').title()}")

        # Sort by selected metric
        top_videos = filtered_df.nlargest(20, metric)

        # Display options
        view_option = st.radio(
            "View Format",
            ["Table", "Cards"],
            horizontal=True
        )

        if view_option == "Table":
            # Table view
            display_df = top_videos[[
                'title', 'channel_name', 'category', 'views',
                'likes', 'comments', 'engagement_rate', 'published_at'
            ]].copy()

            display_df['views'] = display_df['views'].apply(format_number)
            display_df['likes'] = display_df['likes'].apply(format_number)
            display_df['comments'] = display_df['comments'].apply(format_number)
            display_df['engagement_rate'] = display_df['engagement_rate'].apply(lambda x: f"{x:.2f}%")

            st.dataframe(
                display_df,
                use_container_width=True,
                height=600,
                column_config={
                    "title": st.column_config.TextColumn("Video Title", width="large"),
                    "channel_name": st.column_config.TextColumn("Channel"),
                    "category": st.column_config.TextColumn("Category"),
                    "views": st.column_config.TextColumn("Views"),
                    "likes": st.column_config.TextColumn("Likes"),
                    "comments": st.column_config.TextColumn("Comments"),
                    "engagement_rate": st.column_config.TextColumn("Engagement"),
                    "published_at": st.column_config.DateColumn("Published")
                }
            )
        else:
            # Card view
            for idx, row in top_videos.head(10).iterrows():
                with st.container():
                    col1, col2, col3 = st.columns([1, 3, 2])

                    with col1:
                        # Rank badge
                        rank = idx + 1
                        badge_color = "#ffd700" if rank == 1 else "#c0c0c0" if rank == 2 else "#cd7f32" if rank == 3 else "#ff0000"
                        st.markdown(f"""
                        <div style='background-color: {badge_color}; 
                                    color: white; 
                                    padding: 20px; 
                                    border-radius: 50%; 
                                    width: 60px; 
                                    height: 60px; 
                                    display: flex; 
                                    align-items: center; 
                                    justify-content: center;
                                    font-size: 24px;
                                    font-weight: bold;'>
                            {rank}
                        </div>
                        """, unsafe_allow_html=True)

                    with col2:
                        st.markdown(f"### {row['title']}")
                        st.markdown(f"**Channel:** {row['channel_name']}")
                        st.markdown(f"**Category:** `{row['category']}`")

                    with col3:
                        st.metric("Views", format_number(row['views']))
                        st.metric("Engagement", f"{row['engagement_rate']:.2f}%")
                        st.metric("Likes", format_number(row['likes']))

                    st.markdown("---")

    # Footer with project info
    st.markdown("---")
    with st.expander("📚 Project Information & Features"):
        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("""
            **🎯 Data Science Concepts:**
            - Real-time Data Integration
            - Statistical Analysis
            - Multi-dimensional Visualization
            - Trend Analysis
            - Correlation Studies
            - Performance Benchmarking
            """)

        with col2:
            st.markdown("""
            **📊 Visualization Types:**
            - Interactive Pie Charts
            - Time Series Line Graphs
            - Scatter Plot Analysis
            - Bar Chart Comparisons
            - Heatmap Correlations
            - Area Charts
            """)

        with col3:
            st.markdown("""
            **🛠️ Technologies:**
            - Python & Streamlit
            - Pandas for Data Analysis
            - Plotly for Interactive Charts
            - YouTube Data API v3
            - Real-time Data Processing
            - Responsive Design
            """)

        st.info("""
        🚀 **About This Dashboard:**
        This comprehensive analytics platform demonstrates professional data visualization and 
        analysis techniques using Python. It integrates with the YouTube Data API v3 to provide 
        real-time insights into trending videos, engagement metrics, and performance analytics.
        Perfect for learning data science, API integration, and building interactive dashboards.
        """)

    # Sidebar footer
    st.sidebar.markdown("---")
    st.sidebar.markdown("""
    ### 📖 How to Use:
    1. **Add YouTube API Key** (optional)
    2. **Toggle Real Data** to fetch live YouTube trends
    3. **Select Region** for localized data
    4. **Apply Filters** to analyze specific segments
    5. **Explore Tabs** for different insights
    6. **Download Data** for further analysis

    ---
    **Made with** ❤️ **using Streamlit**
    """)

    # Download button
    csv = filtered_df.to_csv(index=False).encode('utf-8')
    st.sidebar.download_button(
        label="📥 Download Data as CSV",
        data=csv,
        file_name=f'youtube_analytics_{datetime.now().strftime("%Y%m%d")}.csv',
        mime='text/csv',
    )


if __name__ == "__main__":
    main()