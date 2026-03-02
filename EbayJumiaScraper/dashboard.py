import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import re
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="iPhone XR Price Comparison",
    page_icon="�",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for elegant design
st.markdown("""
    <style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Global Styles */
    * {
        font-family: 'Inter', sans-serif;
    }
    
    /* Main container */
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 0;
    }
    
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        background: white;
        border-radius: 20px;
        margin: 1rem;
        box-shadow: 0 20px 60px rgba(0,0,0,0.1);
    }
    
    /* Header */
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 0.5rem;
        letter-spacing: -0.5px;
    }
    
    .sub-header {
        text-align: center;
        color: #6b7280;
        font-size: 1.1rem;
        font-weight: 400;
        margin-bottom: 2rem;
    }
    
    /* Metric cards */
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 700;
        color: #1f2937;
    }
    
    [data-testid="stMetricLabel"] {
        font-size: 0.9rem;
        font-weight: 500;
        color: #6b7280;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #f9fafb 0%, #f3f4f6 100%);
        border-right: 1px solid #e5e7eb;
    }
    
    [data-testid="stSidebar"] h1, 
    [data-testid="stSidebar"] h2, 
    [data-testid="stSidebar"] h3 {
        color: #1f2937;
        font-weight: 600;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #f9fafb;
        border-radius: 10px;
        padding: 4px;
    }
    
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        background-color: transparent;
        border-radius: 8px;
        color: #6b7280;
        font-weight: 500;
        font-size: 1rem;
        padding: 0 24px;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 2rem;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
    }
    
    /* Download button */
    .stDownloadButton > button {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 2rem;
        font-weight: 500;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background-color: #f9fafb;
        border-radius: 8px;
        font-weight: 500;
        color: #1f2937;
    }
    
    /* Dataframe */
    [data-testid="stDataFrame"] {
        border-radius: 10px;
        overflow: hidden;
    }
    
    /* Info/Warning boxes */
    .stAlert {
        border-radius: 10px;
        border: none;
        padding: 1rem;
    }
    
    /* Divider */
    hr {
        margin: 2rem 0;
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, #e5e7eb, transparent);
    }
    
    /* Cards */
    .metric-card {
        background: linear-gradient(135deg, #f9fafb 0%, #ffffff 100%);
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid #e5e7eb;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 24px rgba(0,0,0,0.1);
    }
    
    /* Footer */
    .footer {
        text-align: center;
        color: #9ca3af;
        padding: 2rem;
        font-size: 0.9rem;
        border-top: 1px solid #e5e7eb;
        margin-top: 3rem;
    }
    
    /* Plotly charts */
    .js-plotly-plot {
        border-radius: 10px;
        overflow: hidden;
    }
    </style>
""", unsafe_allow_html=True)

# Helper functions


@st.cache_data
def load_data():
    """Load and process data from JSON files"""
    try:
        # Load JiJi data
        with open('JiJi.json', 'r', encoding='utf-8') as f:
            jiji_data = json.load(f)

        # Load eBay data
        with open('ebay.json', 'r', encoding='utf-8') as f:
            ebay_data = json.load(f)

        # Convert to DataFrames
        df_jiji = pd.DataFrame(jiji_data)
        df_ebay = pd.DataFrame(ebay_data)

        # Add source column
        df_jiji['source'] = 'JiJi (Nigeria)'
        df_ebay['source'] = 'eBay (International)'

        return df_jiji, df_ebay
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame(), pd.DataFrame()


def extract_price(price_str):
    """Extract numeric price from string"""
    if pd.isna(price_str):
        return None
    # Remove currency symbols and extract number
    match = re.search(r'[\d,]+\.?\d*', str(price_str))
    if match:
        return float(match.group().replace(',', ''))
    return None


def extract_storage(title):
    """Extract storage capacity from title"""
    if pd.isna(title):
        return None
    # Look for storage patterns like 64GB, 128GB, 256GB
    match = re.search(r'(\d+)\s*GB', str(title), re.IGNORECASE)
    if match:
        return int(match.group(1))
    return None


def extract_color(title):
    """Extract color from title"""
    if pd.isna(title):
        return 'Unknown'
    colors = ['Black', 'White', 'Red', 'Blue', 'Yellow', 'Coral', 'Purple']
    title_lower = str(title).lower()
    for color in colors:
        if color.lower() in title_lower:
            return color
    return 'Unknown'


def process_data(df_jiji, df_ebay):
    """Process and clean the data"""
    # Process JiJi data
    df_jiji['price_usd'] = df_jiji['price'].apply(extract_price)
    df_jiji['storage_gb'] = df_jiji['title'].apply(extract_storage)
    df_jiji['color'] = df_jiji['title'].apply(extract_color)

    # Process eBay data
    df_ebay['price_usd'] = df_ebay['price'].apply(extract_price)
    df_ebay['storage_gb'] = df_ebay['title'].apply(extract_storage)
    df_ebay['color'] = df_ebay['title'].apply(extract_color)

    # Remove rows with missing prices
    df_jiji = df_jiji.dropna(subset=['price_usd'])
    df_ebay = df_ebay.dropna(subset=['price_usd'])

    # Combine datasets
    df_combined = pd.concat([df_jiji, df_ebay], ignore_index=True)

    return df_jiji, df_ebay, df_combined

# Main app


def main():
    # Header
    st.markdown('<h1 class="main-header">iPhone XR Price Comparison</h1>',
                unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Compare prices between JiJi Nigeria and eBay International</p>',
                unsafe_allow_html=True)

    # Load data
    with st.spinner('Loading data...'):
        df_jiji_raw, df_ebay_raw = load_data()

    if df_jiji_raw.empty or df_ebay_raw.empty:
        st.error("Failed to load data. Please check your JSON files.")
        return

    # Process data
    df_jiji, df_ebay, df_combined = process_data(df_jiji_raw, df_ebay_raw)

    # Sidebar filters
    st.sidebar.title("Filters")
    st.sidebar.markdown("---")

    # Storage filter
    storage_options = sorted(df_combined['storage_gb'].dropna().unique())
    if storage_options:
        selected_storage = st.sidebar.multiselect(
            "Storage Capacity (GB)",
            options=storage_options,
            default=storage_options
        )
    else:
        selected_storage = []

    # Price range filter
    min_price = float(df_combined['price_usd'].min())
    max_price = float(df_combined['price_usd'].max())
    price_range = st.sidebar.slider(
        "Price Range (USD)",
        min_value=min_price,
        max_value=max_price,
        value=(min_price, max_price)
    )

    # Color filter
    color_options = df_combined['color'].unique().tolist()
    selected_colors = st.sidebar.multiselect(
        "Colors",
        options=color_options,
        default=color_options
    )

    # Apply filters
    mask = (
        (df_combined['price_usd'] >= price_range[0]) &
        (df_combined['price_usd'] <= price_range[1]) &
        (df_combined['color'].isin(selected_colors))
    )

    if selected_storage:
        mask &= df_combined['storage_gb'].isin(selected_storage)

    df_filtered = df_combined[mask]

    # Key Metrics
    st.markdown("### Overview")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Listings", len(df_filtered))

    with col2:
        avg_jiji = df_filtered[df_filtered['source']
                               == 'JiJi (Nigeria)']['price_usd'].mean()
        st.metric("Avg JiJi Price", f"${avg_jiji:.2f}" if not pd.isna(
            avg_jiji) else "N/A")

    with col3:
        avg_ebay = df_filtered[df_filtered['source'] ==
                               'eBay (International)']['price_usd'].mean()
        st.metric("Avg eBay Price", f"${avg_ebay:.2f}" if not pd.isna(
            avg_ebay) else "N/A")

    with col4:
        if not pd.isna(avg_jiji) and not pd.isna(avg_ebay):
            price_diff = avg_jiji - avg_ebay
            st.metric("Price Difference",
                      f"${price_diff:.2f}", delta=f"{(price_diff/avg_ebay*100):.1f}%")
        else:
            st.metric("Price Difference", "N/A")

    st.divider()

    # Visualizations
    tab1, tab2, tab3, tab4 = st.tabs(
        ["Price Comparison", "Arbitrage Opportunities", "Market Analysis", "Data Explorer"])

    with tab1:
        st.markdown("### Price Distribution by Marketplace")

        col1, col2 = st.columns(2)

        with col1:
            # Box plot with custom styling
            fig_box = px.box(
                df_filtered,
                x='source',
                y='price_usd',
                color='source',
                title='Price Distribution Comparison',
                labels={'price_usd': 'Price (USD)', 'source': 'Marketplace'},
                color_discrete_map={
                    'JiJi (Nigeria)': '#667eea',
                    'eBay (International)': '#764ba2'
                }
            )
            fig_box.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(family="Inter, sans-serif", size=12),
                title_font=dict(size=16, color='#1f2937'),
                showlegend=False,
                margin=dict(l=20, r=20, t=40, b=20)
            )
            fig_box.update_xaxes(showgrid=False)
            fig_box.update_yaxes(showgrid=True, gridcolor='#f3f4f6')
            st.plotly_chart(fig_box, use_container_width=True)

        with col2:
            # Histogram with custom styling
            fig_hist = px.histogram(
                df_filtered,
                x='price_usd',
                color='source',
                barmode='overlay',
                title='Price Frequency Distribution',
                labels={'price_usd': 'Price (USD)',
                        'count': 'Number of Listings'},
                color_discrete_map={
                    'JiJi (Nigeria)': '#667eea',
                    'eBay (International)': '#764ba2'
                },
                opacity=0.7
            )
            fig_hist.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(family="Inter, sans-serif", size=12),
                title_font=dict(size=16, color='#1f2937'),
                legend=dict(orientation="h", yanchor="bottom",
                            y=1.02, xanchor="right", x=1),
                margin=dict(l=20, r=20, t=40, b=20)
            )
            fig_hist.update_xaxes(showgrid=False)
            fig_hist.update_yaxes(showgrid=True, gridcolor='#f3f4f6')
            st.plotly_chart(fig_hist, use_container_width=True)

        # Price by storage
        if not df_filtered['storage_gb'].isna().all():
            st.markdown("### Average Price by Storage Capacity")
            price_by_storage = df_filtered.groupby(['storage_gb', 'source'])[
                'price_usd'].mean().reset_index()
            fig_storage = px.bar(
                price_by_storage,
                x='storage_gb',
                y='price_usd',
                color='source',
                barmode='group',
                title='Average Price by Storage Capacity',
                labels={
                    'storage_gb': 'Storage (GB)', 'price_usd': 'Average Price (USD)'},
                color_discrete_map={
                    'JiJi (Nigeria)': '#667eea',
                    'eBay (International)': '#764ba2'
                }
            )
            fig_storage.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(family="Inter, sans-serif", size=12),
                title_font=dict(size=16, color='#1f2937'),
                legend=dict(orientation="h", yanchor="bottom",
                            y=1.02, xanchor="right", x=1),
                margin=dict(l=20, r=20, t=40, b=20)
            )
            fig_storage.update_xaxes(showgrid=False)
            fig_storage.update_yaxes(showgrid=True, gridcolor='#f3f4f6')
            st.plotly_chart(fig_storage, use_container_width=True)

    with tab2:
        st.markdown("### Arbitrage Opportunities")
        st.markdown(
            "Identify items cheaper on eBay that could be resold on JiJi for profit")

        # Calculate average prices by storage
        jiji_avg = df_jiji.groupby('storage_gb')['price_usd'].mean()
        ebay_avg = df_ebay.groupby('storage_gb')['price_usd'].mean()

        arbitrage_data = []
        for storage in jiji_avg.index:
            if storage in ebay_avg.index:
                jiji_price = jiji_avg[storage]
                ebay_price = ebay_avg[storage]
                profit = jiji_price - ebay_price
                margin = (profit / ebay_price) * 100 if ebay_price > 0 else 0

                arbitrage_data.append({
                    'Storage (GB)': int(storage),
                    'eBay Avg Price': f"${ebay_price:.2f}",
                    'JiJi Avg Price': f"${jiji_price:.2f}",
                    'Potential Profit': f"${profit:.2f}",
                    'Profit Margin': f"{margin:.1f}%"
                })

        if arbitrage_data:
            df_arbitrage = pd.DataFrame(arbitrage_data)
            st.dataframe(df_arbitrage, use_container_width=True)

            st.info("Note: Profit calculations don't include shipping, customs, taxes, or platform fees. Always factor in these costs!")
        else:
            st.warning("No arbitrage data available with current filters")

        # Best deals on eBay
        st.markdown("### Best Deals on eBay")
        ebay_sorted = df_ebay.sort_values('price_usd').head(10)
        for idx, row in ebay_sorted.iterrows():
            with st.expander(f"${row['price_usd']:.2f} - {row['title'][:60]}..."):
                st.markdown(f"**Price:** ${row['price_usd']:.2f}")
                st.markdown(f"**Storage:** {row['storage_gb']} GB" if not pd.isna(
                    row['storage_gb']) else "**Storage:** Unknown")
                st.markdown(f"**Color:** {row['color']}")
                st.markdown(f"**Link:** [{row['link']}]({row['link']})")

    with tab3:
        st.markdown("### Market Analysis")

        col1, col2 = st.columns(2)

        with col1:
            # Listings by source
            source_counts = df_filtered['source'].value_counts()
            fig_pie = px.pie(
                values=source_counts.values,
                names=source_counts.index,
                title='Listings by Marketplace',
                color_discrete_sequence=['#667eea', '#764ba2']
            )
            fig_pie.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(family="Inter, sans-serif", size=12),
                title_font=dict(size=16, color='#1f2937'),
                margin=dict(l=20, r=20, t=40, b=20)
            )
            st.plotly_chart(fig_pie, use_container_width=True)

        with col2:
            # Color distribution
            if 'color' in df_filtered.columns:
                color_counts = df_filtered['color'].value_counts()
                fig_color = px.bar(
                    x=color_counts.index,
                    y=color_counts.values,
                    title='Most Popular Colors',
                    labels={'x': 'Color', 'y': 'Number of Listings'},
                    color=color_counts.index,
                    color_discrete_sequence=px.colors.qualitative.Set3
                )
                fig_color.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(family="Inter, sans-serif", size=12),
                    title_font=dict(size=16, color='#1f2937'),
                    showlegend=False,
                    margin=dict(l=20, r=20, t=40, b=20)
                )
                fig_color.update_xaxes(showgrid=False)
                fig_color.update_yaxes(showgrid=True, gridcolor='#f3f4f6')
                st.plotly_chart(fig_color, use_container_width=True)

        # Price statistics
        st.markdown("### Price Statistics")
        stats_df = df_filtered.groupby('source')['price_usd'].agg([
            ('Min Price', 'min'),
            ('Max Price', 'max'),
            ('Average Price', 'mean'),
            ('Median Price', 'median'),
            ('Std Deviation', 'std')
        ]).round(2)
        st.dataframe(stats_df, use_container_width=True)

    with tab4:
        st.markdown("### Data Explorer")

        # Source selector
        source_filter = st.radio("Select Marketplace", [
                                 "All", "JiJi (Nigeria)", "eBay (International)"])

        if source_filter != "All":
            display_df = df_filtered[df_filtered['source'] == source_filter]
        else:
            display_df = df_filtered

        # Display data
        st.dataframe(
            display_df[['title', 'price_usd',
                        'storage_gb', 'color', 'source', 'link']],
            use_container_width=True
        )

        # Download button
        csv = display_df.to_csv(index=False)
        st.download_button(
            label="Download Data as CSV",
            data=csv,
            file_name=f"iphone_xr_data_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )

    # Footer
    st.divider()
    st.markdown("""
        <div class='footer'>
            <p><strong>iPhone XR Price Comparison Dashboard</strong></p>
            <p>Data sourced from JiJi.ng and eBay.com</p>
            <p style='font-size: 0.8rem; margin-top: 1rem;'>Built with Streamlit • Last updated: {}</p>
        </div>
    """.format(datetime.now().strftime('%B %d, %Y')), unsafe_allow_html=True)


if __name__ == "__main__":
    main()
