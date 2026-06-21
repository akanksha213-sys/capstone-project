import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Define common column mapping synonyms (lowercase keys mapping to standard internal names)
SYNONYMS = {
    'date': ['date', 'day', 'timestamp', 'time', 'period'],
    'impressions': ['impressions', 'views', 'impr', 'impression', 'reach'],
    'clicks': ['clicks', 'click', 'clicks_count'],
    'spend': ['spend', 'cost', 'ad_spend', 'adspend', 'investment', 'budget_spent'],
    'revenue': ['revenue', 'sales', 'revenue_generated', 'income', 'value', 'conversion_value'],
    'conversions': ['conversions', 'conv', 'transactions', 'leads', 'conversions_count'],
    'platform': ['platform', 'source', 'channel', 'medium', 'network'],
    'campaign_type': ['campaign_type', 'campaign type', 'type', 'ad_group_type', 'campaign_category'],
    'campaign_name': ['campaign_name', 'campaign name', 'campaign', 'ad_group', 'campaign_id'],
    'country': ['country', 'geo', 'region', 'location', 'nation']
}

REQUIRED_METRICS = ['impressions', 'clicks', 'spend', 'revenue', 'conversions']

def map_and_validate_columns(df: pd.DataFrame):
    """
    Maps columns of the uploaded DataFrame using synonyms and returns:
    - Mapped DataFrame with standardized column names.
    - Dict of original to mapped names.
    - List of missing required column names.
    """
    mapped_cols = {}
    missing_required = []
    
    # Standardize columns to lowercase for match
    df_cols_lower = [str(c).lower().strip() for c in df.columns]
    
    # Try to find a match for each standard column
    for standard_name, synonyms in SYNONYMS.items():
        matched = False
        for syn in synonyms:
            if syn in df_cols_lower:
                original_index = df_cols_lower.index(syn)
                mapped_cols[df.columns[original_index]] = standard_name
                matched = True
                break
        
        # If it's a required metric and we didn't find it, add to missing list
        if not matched and standard_name in REQUIRED_METRICS:
            missing_required.append(standard_name)

    # If any required metrics are missing, we cannot proceed with standard mapping
    if missing_required:
        return df, {}, missing_required

    # Rename the mapped columns
    renamed_df = df.rename(columns=mapped_cols)
    
    return renamed_df, {v: k for k, v in mapped_cols.items()}, []

def clean_data(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """
    Cleans the mapped DataFrame:
    - Parses date column
    - Fills missing values
    - Handles duplicates
    Returns the cleaned DataFrame and a dictionary summary of cleaning actions taken.
    """
    summary = {
        'initial_rows': len(df),
        'initial_cols': len(df.columns),
        'missing_values_handled': {},
        'duplicates_removed': 0
    }
    
    # 1. Clean Date Column
    if 'date' in df.columns:
        df['date'] = pd.to_datetime(df['date'], errors='coerce')
        nat_count = df['date'].isna().sum()
        if nat_count > 0:
            df = df.dropna(subset=['date'])
            summary['missing_values_handled']['date'] = f"Dropped {nat_count} rows with invalid dates"
    else:
        today = datetime.now().date()
        df['date'] = [today - timedelta(days=i % 30) for i in range(len(df))]
        df['date'] = pd.to_datetime(df['date'])
        summary['missing_values_handled']['date'] = "Generated default dates (last 30 days)"

    # 2. Fill Missing Values for Standard Metrics
    for metric in REQUIRED_METRICS:
        if metric in df.columns:
            null_count = df[metric].isna().sum()
            if null_count > 0:
                df[metric] = pd.to_numeric(df[metric], errors='coerce').fillna(0.0)
                summary['missing_values_handled'][metric] = f"Imputed {null_count} nulls to 0.0"
            else:
                df[metric] = pd.to_numeric(df[metric], errors='coerce').fillna(0.0)
        else:
            df[metric] = 0.0
            summary['missing_values_handled'][metric] = "Added missing required metric column filled with 0.0"

    # Ensure correct types
    df['impressions'] = df['impressions'].astype(int)
    df['clicks'] = df['clicks'].astype(int)
    df['conversions'] = df['conversions'].astype(int)
    df['spend'] = df['spend'].astype(float)
    df['revenue'] = df['revenue'].astype(float)

    # 3. Handle campaign_name vs campaign_type when only one is available
    if 'campaign_name' in df.columns and 'campaign_type' not in df.columns:
        df['campaign_type'] = df['campaign_name']
        summary['missing_values_handled']['campaign_type'] = "Created campaign_type from campaign_name"
    elif 'campaign_type' in df.columns and 'campaign_name' not in df.columns:
        df['campaign_name'] = df['campaign_type']
        summary['missing_values_handled']['campaign_name'] = "Created campaign_name from campaign_type"

    # 4. Fill Missing Values for Standard Dimensions
    for dim in ['platform', 'campaign_type', 'campaign_name', 'country']:
        if dim in df.columns:
            null_count = df[dim].isna().sum()
            if null_count > 0:
                df[dim] = df[dim].fillna('Unknown')
                summary['missing_values_handled'][dim] = f"Imputed {null_count} nulls to 'Unknown'"
            df[dim] = df[dim].astype(str)
        else:
            df[dim] = 'Unknown'
            summary['missing_values_handled'][dim] = f"Added missing dimension column filled with 'Unknown'"

    # 5. Handle Duplicate Records
    duplicates_count = df.duplicated().sum()
    if duplicates_count > 0:
        df = df.drop_duplicates()
        summary['duplicates_removed'] = int(duplicates_count)

    summary['final_rows'] = len(df)
    summary['final_cols'] = len(df.columns)
    
    return df, summary

def generate_sample_csv_data() -> str:
    """
    Generates a realistic mock marketing campaign dataset in CSV format.
    """
    np.random.seed(42)
    
    platforms = ['Google Ads', 'Meta Ads', 'LinkedIn Ads', 'TikTok Ads', 'YouTube Ads']
    campaign_types = ['Search', 'Retargeting', 'Prospecting', 'Video', 'Story', 'Sponsored Content']
    countries = ['USA', 'Canada', 'UK', 'Germany', 'Australia']
    
    start_date = datetime.now() - timedelta(days=90)
    data = []
    
    for i in range(1200):
        date = (start_date + timedelta(days=np.random.randint(0, 90))).strftime('%Y-%m-%d')
        platform = np.random.choice(platforms)
        
        if platform == 'LinkedIn Ads':
            campaign_type = np.random.choice(['Sponsored Content', 'Lead Gen', 'Retargeting'])
        elif platform == 'Google Ads':
            campaign_type = np.random.choice(['Search', 'Shopping', 'Display', 'Video'])
        else:
            campaign_type = np.random.choice(campaign_types)
            
        country = np.random.choice(countries)
        
        if platform == 'Google Ads':
            impressions = np.random.randint(5000, 50000)
            ctr = np.random.uniform(0.02, 0.06)
        elif platform == 'Meta Ads':
            impressions = np.random.randint(8000, 60000)
            ctr = np.random.uniform(0.015, 0.04)
        elif platform == 'LinkedIn Ads':
            impressions = np.random.randint(1000, 10000)
            ctr = np.random.uniform(0.005, 0.015)
        else:
            impressions = np.random.randint(3000, 25000)
            ctr = np.random.uniform(0.01, 0.035)
            
        clicks = int(impressions * ctr)
        if clicks < 1:
            clicks = 1
            
        if platform == 'LinkedIn Ads':
            cpc = np.random.uniform(3.00, 9.00)
        elif platform == 'Google Ads':
            cpc = np.random.uniform(1.00, 4.00)
        else:
            cpc = np.random.uniform(0.30, 2.00)
            
        spend = round(clicks * cpc, 2)
        
        conv_rate = np.random.uniform(0.01, 0.05)
        conversions = int(clicks * conv_rate)
        if conversions == 0 and np.random.rand() > 0.6:
            conversions = 1
            
        if conversions > 0:
            avg_order_value = np.random.uniform(40.0, 150.0)
            revenue = round(conversions * avg_order_value, 2)
        else:
            revenue = 0.0
            
        campaign_num = (i % 3) + 1
        campaign_name = f"{platform} - {campaign_type} ({country}) - C{campaign_num}"
            
        data.append({
            'Date': date,
            'Platform': platform,
            'Campaign Type': campaign_type,
            'Campaign Name': campaign_name,
            'Country': country,
            'Impressions': impressions,
            'Clicks': clicks,
            'Spend': spend,
            'Revenue': revenue,
            'Conversions': conversions
        })
        
    df = pd.DataFrame(data)
    df = pd.concat([df, df.iloc[:5]], ignore_index=True)
    
    df.loc[10, 'Impressions'] = np.nan
    df.loc[25, 'Spend'] = np.nan
    df.loc[40, 'Platform'] = np.nan
    
    return df.to_csv(index=False)

def format_number(val):
    if val >= 1_000_000:
        return f"{val/1_000_000:.2f}M"
    elif val >= 1_000:
        return f"{val:,.0f}"
    return str(val)

def format_currency(val):
    if val >= 1_000_000:
        return f"${val/1_000_000:.2f}M"
    return f"${val:,.2f}"

def render_filters(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """
    Renders synchronized sidebar filters (Date Range, Platform, Campaign Type, Country)
    using st.session_state and returns the filtered DataFrame.
    """
    if df.empty:
        return df, {}

    st.sidebar.markdown("## 🎛️ Dashboard Filters")
    
    min_date = df['date'].min().date()
    max_date = df['date'].max().date()
    platforms = sorted(df['platform'].unique().tolist())
    campaign_types = sorted(df['campaign_type'].unique().tolist())
    countries = sorted(df['country'].unique().tolist())
    
    # Initialize session states
    if 'filter_start_date' not in st.session_state:
        st.session_state['filter_start_date'] = min_date
    if 'filter_end_date' not in st.session_state:
        st.session_state['filter_end_date'] = max_date
    if 'filter_platforms' not in st.session_state:
        st.session_state['filter_platforms'] = platforms
    if 'filter_campaign_types' not in st.session_state:
        st.session_state['filter_campaign_types'] = campaign_types
    if 'filter_countries' not in st.session_state:
        st.session_state['filter_countries'] = countries

    # Date Range Input
    st.sidebar.subheader("📅 Date Range")
    date_range = st.sidebar.date_input(
        "Campaign Date Range",
        value=(st.session_state['filter_start_date'], st.session_state['filter_end_date']),
        min_value=min_date,
        max_value=max_date
    )
    
    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_date, end_date = date_range
    elif isinstance(date_range, tuple) and len(date_range) == 1:
        start_date = date_range[0]
        end_date = date_range[0]
    else:
        start_date = date_range
        end_date = date_range
        
    st.session_state['filter_start_date'] = start_date
    st.session_state['filter_end_date'] = end_date

    # Platform Multi-select
    st.sidebar.subheader("🌐 Platform")
    selected_platforms = st.sidebar.multiselect(
        "Select Platforms",
        options=platforms,
        default=st.session_state['filter_platforms'],
        help="Filter metrics by advertising platform."
    )
    st.session_state['filter_platforms'] = selected_platforms

    # Campaign Type Multi-select
    st.sidebar.subheader("📣 Campaign Type")
    selected_campaigns = st.sidebar.multiselect(
        "Select Campaign Types",
        options=campaign_types,
        default=st.session_state['filter_campaign_types'],
        help="Filter metrics by type of marketing campaign."
    )
    st.session_state['filter_campaign_types'] = selected_campaigns

    # Country Multi-select
    st.sidebar.subheader("🌎 Country")
    selected_countries = st.sidebar.multiselect(
        "Select Countries",
        options=countries,
        default=st.session_state['filter_countries'],
        help="Filter metrics by target region/country."
    )
    st.session_state['filter_countries'] = selected_countries

    # Apply Filters to DataFrame
    filtered_df = df[
        (df['date'].dt.date >= start_date) &
        (df['date'].dt.date <= end_date) &
        (df['platform'].isin(selected_platforms)) &
        (df['campaign_type'].isin(selected_campaigns)) &
        (df['country'].isin(selected_countries))
    ]

    st.sidebar.markdown("---")
    st.sidebar.caption("💡 *Tip: Deselect all to filter to zero records or select all to view the full dataset.*")

    filter_params = {
        'start_date': start_date,
        'end_date': end_date,
        'platforms': selected_platforms,
        'campaign_types': selected_campaigns,
        'countries': selected_countries,
        'campaign_names': sorted(df['campaign_name'].unique().tolist())
    }

    return filtered_df, filter_params

def render_landing_page():
    """
    Renders a premium SaaS-style landing page.
    """
    st.markdown("""
    <style>
        .landing-hero {
            background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
            padding: 3rem 2rem;
            border-radius: 12px;
            color: white;
            text-align: center;
            margin-bottom: 2.5rem;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
        }
        .landing-hero h1 {
            color: #ffffff !important;
            font-size: 2.5rem !important;
            font-weight: 800 !important;
            margin-bottom: 0.5rem !important;
            letter-spacing: -0.5px;
        }
        .landing-hero p {
            font-size: 1.15rem;
            opacity: 0.9;
            max-width: 800px;
            margin: 0 auto 1.5rem auto;
            line-height: 1.6;
        }
        .benefit-card {
            background-color: var(--background-secondary, #f8f9fa);
            border: 1px solid var(--border-color, #e9ecef);
            border-left: 5px solid #2a5298;
            padding: 1.5rem;
            border-radius: 8px;
            height: 100%;
            transition: all 0.3s ease;
            box-shadow: 0 2px 10px rgba(0,0,0,0.02);
        }
        .benefit-card:hover {
            transform: translateY(-3px);
            box-shadow: 0 6px 15px rgba(0,0,0,0.06);
            border-left-color: #00c6ff;
        }
        .benefit-title {
            font-weight: 700;
            font-size: 1.1rem;
            margin-bottom: 0.5rem;
            color: var(--text-color, #212529);
        }
        .benefit-desc {
            font-size: 0.95rem;
            color: var(--text-muted, #6c757d);
            line-height: 1.5;
        }
        .cta-container {
            margin-top: 2rem;
            padding: 1.5rem;
            background: rgba(42, 82, 152, 0.05);
            border: 1px dashed #2a5298;
            border-radius: 10px;
            text-align: center;
        }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="landing-hero">
        <h1>AI-Powered Marketing Campaign Analyzer</h1>
        <p>
            An enterprise-grade Business Intelligence (BI) dashboard to unify your marketing channels. 
            Upload performance data, track cross-channel KPIs, identify cost optimization targets, 
            and generate predictive analytics instantly.
        </p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="benefit-card">
            <div class="benefit-title">📊 Unified BI Dashboard</div>
            <div class="benefit-desc">
                Clean aggregation of cost, clicks, conversions, and revenue. Track core indicators like CPA, CPC, ROAS, and CTR in a single visual panel.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="benefit-card">
            <div class="benefit-title">⚙️ Robust Data Auto-Mapping</div>
            <div class="benefit-desc">
                Upload CSVs from Google, Meta, or custom templates. Smart synonym detection resolves varying headers, normalizes dates, and handles null records.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="benefit-card">
            <div class="benefit-title">🔮 Future-Ready Insights</div>
            <div class="benefit-desc">
                Designed to support Phase 2-10 features: Budget Optimization engines, Time-series Forecasting, Anomaly detection, and PDF executive reports.
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)
    
    st.markdown("""
    <div class="cta-container">
        <h4 style="margin-top:0;">🚀 Get Started Instantly</h4>
        <p style="margin-bottom: 1rem; font-size: 0.95rem; color: var(--text-muted, #495057);">
            Don't have a marketing CSV on hand? Download our high-fidelity sample data (complete with real-world noise, 
            missing metrics, and minor duplicates to showcase our loader's cleaning features) and upload it in the sidebar.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    col_left, col_mid, col_right = st.columns([1, 1, 1])
    with col_mid:
        sample_csv = generate_sample_csv_data()
        st.download_button(
            label="📥 Download Sample Marketing CSV",
            data=sample_csv,
            file_name="sample_marketing_data.csv",
            mime="text/csv",
            use_container_width=True
        )
