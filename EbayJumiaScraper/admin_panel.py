import streamlit as st
import mysql.connector
import pandas as pd
from datetime import datetime

# Page config
st.set_page_config(
    page_title="Products Admin Panel",
    page_icon="🛠️",
    layout="wide"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    .block-container {
        background: white;
        border-radius: 20px;
        padding: 2rem;
        margin: 1rem;
    }
    h1 {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
    }
    </style>
""", unsafe_allow_html=True)

@st.cache_resource
def get_connection():
    """Create database connection"""
    try:
        return mysql.connector.connect(
            host='localhost',
            user='root',
            password='Jehovah1#.mysql',
            database='price_comparison'
        )
    except Exception as e:
        st.error(f"Database connection failed: {e}")
        return None

def load_products():
    """Load all products from database"""
    conn = get_connection()
    if conn:
        try:
            query = "SELECT * FROM products ORDER BY id DESC"
            df = pd.read_sql(query, conn)
            return df
        except Exception as e:
            st.error(f"Error loading products: {e}")
            return pd.DataFrame()
    return pd.DataFrame()

def delete_product(product_id):
    """Delete a product by ID"""
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM products WHERE id = %s", (product_id,))
            conn.commit()
            cursor.close()
            return True
        except Exception as e:
            st.error(f"Error deleting product: {e}")
            return False
    return False

def clear_all_products():
    """Delete all products"""
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM products")
            conn.commit()
            cursor.close()
            return True
        except Exception as e:
            st.error(f"Error clearing products: {e}")
            return False
    return False

# Main app
st.title("🛠️ Products Admin Panel")
st.markdown("---")

# Sidebar
with st.sidebar:
    st.header("Actions")
    
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.cache_resource.clear()
        st.rerun()
    
    st.markdown("---")
    
    if st.button("🗑️ Clear All Products", type="secondary", use_container_width=True):
        if st.session_state.get('confirm_clear'):
            if clear_all_products():
                st.success("All products deleted!")
                st.cache_resource.clear()
                st.rerun()
            st.session_state.confirm_clear = False
        else:
            st.session_state.confirm_clear = True
            st.warning("Click again to confirm deletion")
    
    st.markdown("---")
    st.info("💡 Tip: Use filters to search products")

# Load data
df = load_products()

if df.empty:
    st.warning("No products found in database")
    st.info("Run your scrapers to populate the database:\n```\nscrapy crawl JiJiSpider\nscrapy crawl ebay_spider\n```")
else:
    # Stats
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Products", len(df))
    
    with col2:
        if 'price' in df.columns:
            avg_price = df['price'].str.replace('$', '').str.strip().astype(float).mean()
            st.metric("Average Price", f"${avg_price:.2f}")
        else:
            st.metric("Average Price", "N/A")
    
    with col3:
        latest = df['id'].max() if 'id' in df.columns else 0
        st.metric("Latest ID", latest)
    
    st.markdown("---")
    
    # Filters
    st.subheader("Filters")
    col1, col2 = st.columns(2)
    
    with col1:
        search_term = st.text_input("🔍 Search in title", "")
    
    with col2:
        if 'price' in df.columns:
            price_range = st.slider(
                "Price Range ($)",
                min_value=0.0,
                max_value=1000.0,
                value=(0.0, 1000.0)
            )
    
    # Apply filters
    filtered_df = df.copy()
    
    if search_term:
        filtered_df = filtered_df[filtered_df['title'].str.contains(search_term, case=False, na=False)]
    
    if 'price' in df.columns:
        filtered_df['price_numeric'] = filtered_df['price'].str.replace('$', '').str.strip().astype(float)
        filtered_df = filtered_df[
            (filtered_df['price_numeric'] >= price_range[0]) &
            (filtered_df['price_numeric'] <= price_range[1])
        ]
        filtered_df = filtered_df.drop('price_numeric', axis=1)
    
    st.markdown(f"### Products ({len(filtered_df)} found)")
    
    # Display products
    for idx, row in filtered_df.iterrows():
        with st.expander(f"ID: {row['id']} - {row['title'][:60]}..."):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown(f"**Title:** {row['title']}")
                st.markdown(f"**Price:** {row['price']}")
                st.markdown(f"**Link:** [{row['link']}]({row['link']})")
                
                # Show all other fields
                for col in df.columns:
                    if col not in ['id', 'title', 'price', 'link']:
                        st.markdown(f"**{col.title()}:** {row[col]}")
            
            with col2:
                if st.button(f"🗑️ Delete", key=f"del_{row['id']}"):
                    if delete_product(row['id']):
                        st.success("Deleted!")
                        st.cache_resource.clear()
                        st.rerun()
    
    # Download option
    st.markdown("---")
    csv = filtered_df.to_csv(index=False)
    st.download_button(
        label="📥 Download as CSV",
        data=csv,
        file_name=f"products_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv"
    )

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666;'>Products Admin Panel • Built with Streamlit</div>",
    unsafe_allow_html=True
)
