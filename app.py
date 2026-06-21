import streamlit as st
import pandas as pd
import io
from utils.helpers import (
    map_and_validate_columns, 
    clean_data, 
    render_landing_page,
    generate_sample_csv_data
)

# Set up page configurations
st.set_page_config(
    page_title="AI Marketing Campaign Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Global CSS styling for SaaS dashboard
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    .main-header {
        font-size: 2.2rem;
        font-weight: 800;
        color: #2a5298;
        margin-bottom: 0.2rem;
        letter-spacing: -0.5px;
    }
    .sub-header {
        font-size: 1rem;
        color: var(--text-muted, #6c757d);
        margin-bottom: 1.5rem;
    }
    
    /* Integrity Card styling */
    .integrity-card {
        background-color: var(--background-secondary, #f8f9fa);
        border: 1px solid var(--border-color, #e9ecef);
        border-radius: 8px;
        padding: 1rem;
        text-align: center;
        box-shadow: 0 2px 4px rgba(0,0,0,0.01);
    }
    .integrity-num {
        font-size: 1.4rem;
        font-weight: 700;
        color: #2a5298;
    }
    .integrity-label {
        font-size: 0.8rem;
        text-transform: uppercase;
        color: var(--text-muted, #868e96);
        margin-top: 0.25rem;
    }
</style>
""", unsafe_allow_html=True)

# Main Title Area
st.markdown("<h1 style='margin-bottom:0px; color:#2a5298;'>📊 AI-Powered Marketing Campaign Analyzer</h1>", unsafe_allow_html=True)
st.markdown("<p style='font-size:1.05rem; color:#6c757d; margin-top:4px;'>Unified Performance Intelligence & Data Validation Engine</p>", unsafe_allow_html=True)
st.markdown("---")

# Sidebar Upload Controls
st.sidebar.image("https://cdn-icons-png.flaticon.com/512/3112/3112946.png", width=60)
st.sidebar.markdown("# 📥 Campaign Import")
uploaded_file = st.sidebar.file_uploader(
    "Upload campaign CSV file", 
    type=["csv"],
    help="CSV containing columns for Date, Impressions, Clicks, Spend, Revenue, Conversions."
)

# Demo Mode Option
use_demo = st.sidebar.checkbox(
    "Load Demo Dataset",
    value=False,
    help="Enable this to populate the dashboard with realistic marketing campaign data automatically."
)

# Check if query parameter demo=true is present
if st.query_params.get("demo") == "true":
    use_demo = True

# Reset state if new file or demo check changes
if 'cleaned_df' not in st.session_state:
    st.session_state['cleaned_df'] = None

if uploaded_file is None and not use_demo:
    # Render landing page when no file is uploaded
    st.session_state['cleaned_df'] = None
    render_landing_page()
else:
    # Load and clean data
    try:
        if use_demo:
            sample_csv_str = generate_sample_csv_data()
            raw_df = pd.read_csv(io.StringIO(sample_csv_str))
        else:
            raw_df = pd.read_csv(uploaded_file)
        
        # Map and Validate Columns
        mapped_df, original_mapping, missing_cols = map_and_validate_columns(raw_df)
        
        if missing_cols:
            st.error(f"❌ **Schema Validation Failed!**")
            st.markdown(f"""
            The uploaded file is missing critical required marketing metrics. We require these performance indicators to calculate dashboard metrics:
            
            **Missing Required Columns:**
            {', '.join([f'`{col.upper()}`' for col in missing_cols])}
            
            **How to Fix:**
            Please rename your CSV columns or upload a file containing these columns (or synonyms like cost/spend, sales/revenue, conv/conversions).
            """)
            st.info("💡 You can download the **Sample CSV** from our homepage (by clearing the uploaded file in the sidebar) to see an example of a valid format.")
            
            with st.expander("Show Uploaded Columns Preview"):
                st.write("Columns found in your CSV:", list(raw_df.columns))
                st.dataframe(raw_df.head(5))
        else:
            cleaned_df, cleaning_summary = clean_data(mapped_df)
            
            # Store in session state
            st.session_state['cleaned_df'] = cleaned_df
            st.session_state['cleaning_summary'] = cleaning_summary
            
            st.sidebar.success("✅ File imported & validated successfully!")
            
            # Render Landing page details
            st.markdown("""
            <div style="background-color: rgba(40, 167, 69, 0.05); border: 1px solid rgba(40, 167, 69, 0.2); border-radius: 8px; padding: 1.5rem; margin-bottom: 2rem;">
                <h4 style="margin: 0 0 0.5rem 0; color: #28a745;">🚀 Dataset Loaded Successfully!</h4>
                <p style="margin: 0; font-size: 1rem; color: #495057;">
                    The dataset has been parsed, standardized, and validated. 
                    <b>Please use the sidebar menu to navigate to the other dashboard pages:</b>
                </p>
                <ul style="margin: 0.5rem 0 0 0; padding-left: 1.5rem; color: #495057;">
                    <li><b>Executive Overview</b>: High-level financial trends, benchmarks, and PoP metrics.</li>
                    <li><b>Campaign Analysis</b>: Funnel metrics, platform/geo breakdowns, and scenario planners.</li>
                    <li><b>AI Insights</b>: Detailed consultant briefings, anomalies, optimization center, and document reports.</li>
                    <li><b>AI Copilot</b>: Interactive AI chat assistant.</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
            
            # Show success & Data Integrity Metrics in an expander
            with st.expander("🛠️ Data Integrity & Cleaning Report", expanded=True):
                st.markdown("We automatically validated, aligned, and cleaned your dataset structure. Here is a summary of the actions taken:")
                
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.markdown(f"""
                    <div class="integrity-card">
                        <div class="integrity-num">{cleaning_summary['initial_rows']}</div>
                        <div class="integrity-label">Initial Records</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col2:
                    st.markdown(f"""
                    <div class="integrity-card">
                        <div class="integrity-num">{cleaning_summary['final_rows']}</div>
                        <div class="integrity-label">Cleaned Records</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col3:
                    st.markdown(f"""
                    <div class="integrity-card">
                        <div class="integrity-num">{cleaning_summary['duplicates_removed']}</div>
                        <div class="integrity-label">Duplicates Removed</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col4:
                    num_imputations = len(cleaning_summary['missing_values_handled'])
                    st.markdown(f"""
                    <div class="integrity-card">
                        <div class="integrity-num">{num_imputations}</div>
                        <div class="integrity-label">Imputations Done</div>
                    </div>
                    """, unsafe_allow_html=True)
                
                if cleaning_summary['missing_values_handled']:
                    st.markdown("#### Detailed Cleaning Actions:")
                    for key, val in cleaning_summary['missing_values_handled'].items():
                        st.markdown(f"- **{key.title()}**: {val}")
                        
            # Show a small preview of the cleaned dataframe
            st.markdown("### 📋 Cleaned Campaign Data Preview")
            st.dataframe(cleaned_df.head(10), use_container_width=True)
            
    except Exception as e:
        st.error(f"❌ An error occurred while parsing the CSV file: {str(e)}")
        st.info("Ensure the file is a standard CSV file and matches the expected format.")
