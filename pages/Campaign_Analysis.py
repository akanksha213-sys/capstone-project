import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

from utils.helpers import render_filters, format_number, format_currency
from services.analytics_engine import (
    get_campaign_rankings,
    get_platform_analysis,
    get_geographic_analysis,
    get_campaign_type_analysis,
    get_funnel_metrics
)
from services.recommendation_engine import run_what_if_simulation

st.set_page_config(page_title="Campaign Analysis - AI Marketing Analyzer", page_icon="📈", layout="wide")

st.markdown("<h2 style='color:#2a5298;'>📈 Campaign & Channel Analysis</h2>", unsafe_allow_html=True)
st.markdown("---")

if 'cleaned_df' not in st.session_state or st.session_state['cleaned_df'] is None:
    st.warning("⚠️ **No Dataset Loaded!** Please go to the **🏠 Home Page** in the sidebar to upload a CSV file or load the demo dataset.")
    
    if st.button("⚡ Load Demo Dataset and Continue", use_container_width=True):
        import io
        from utils.helpers import generate_sample_csv_data, clean_data, map_and_validate_columns
        sample_csv_str = generate_sample_csv_data()
        raw_df = pd.read_csv(io.StringIO(sample_csv_str))
        mapped_df, original_mapping, missing_cols = map_and_validate_columns(raw_df)
        cleaned_df, cleaning_summary = clean_data(mapped_df)
        st.session_state['cleaned_df'] = cleaned_df
        st.session_state['cleaning_summary'] = cleaning_summary
        st.rerun()
else:
    cleaned_df = st.session_state['cleaned_df']
    
    # Render synchronized sidebar filters
    filtered_df, filter_params = render_filters(cleaned_df)
    
    if filtered_df.empty:
        st.warning("⚠️ **No Data Matches Selected Filters!** Please adjust your filter selections in the sidebar.")
    else:
        # Define sub-tabs
        tab_perf, tab_plat_geo, tab_simulation = st.tabs([
            "📣 Campaign Performance",
            "🔌 Platform & Geography",
            "🔮 Scenario Simulator"
        ])
        
        def apply_custom_plotly_style(fig):
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_family="Outfit, sans-serif",
                font_color="#495057",
                title_font_size=15,
                title_font_family="Outfit, sans-serif",
                title_font_color="#2a5298",
                margin=dict(l=20, r=20, t=50, b=20),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1,
                    bgcolor="rgba(255,255,255,0.6)"
                )
            )
            fig.update_xaxes(showgrid=True, gridcolor="rgba(233,236,239,0.6)")
            fig.update_yaxes(showgrid=True, gridcolor="rgba(233,236,239,0.6)")
            return fig

        # ------------------ Tab 1: Campaign Performance ------------------
        with tab_perf:
            st.markdown("### 📣 Campaign Performance Analysis")
            st.markdown("Analyze funnel conversion rates and campaign performance rankings.")
            
            col_funnel, col_stats = st.columns([2, 1])
            funnel_metrics = get_funnel_metrics(filtered_df)
            
            with col_funnel:
                fig_funnel = go.Figure(go.Funnel(
                    y=["Impressions", "Clicks", "Conversions"],
                    x=[funnel_metrics['impressions'], funnel_metrics['clicks'], funnel_metrics['conversions']],
                    textinfo="value+percent initial+percent previous",
                    marker=dict(color=["#2a5298", "#00c6ff", "#11998e"]),
                    connector=dict(fillcolor="rgba(100, 150, 250, 0.15)")
                ))
                apply_custom_plotly_style(fig_funnel)
                fig_funnel.update_layout(title="Campaign Funnel Conversion Flow")
                st.plotly_chart(fig_funnel, use_container_width=True)
                
            with col_stats:
                st.markdown("<div style='height:40px;'></div>", unsafe_allow_html=True)
                st.markdown(f"""
                <div style="background-color: var(--background-secondary, #f8f9fa); border: 1px solid var(--border-color, #e9ecef); border-radius: 8px; padding: 1.25rem;">
                    <div style="margin-bottom:1rem;">
                        <span style="font-size:0.8rem; color:#868e96; font-weight:700; text-transform:uppercase;">Click-Through Rate (CTR)</span>
                        <h3 style="margin:0; color:#2a5298;">{funnel_metrics['ctr']:.2f}%</h3>
                        <span style="font-size:0.75rem; color:#6c757d;">Impression to Click conversion</span>
                    </div>
                    <div style="margin-bottom:1rem;">
                        <span style="font-size:0.8rem; color:#868e96; font-weight:700; text-transform:uppercase;">Conversion Rate (CVR)</span>
                        <h3 style="margin:0; color:#11998e;">{funnel_metrics['conv_rate']:.2f}%</h3>
                        <span style="font-size:0.75rem; color:#6c757d;">Click to Conversion conversion</span>
                    </div>
                    <div style="margin-bottom:1rem;">
                        <span style="font-size:0.8rem; color:#868e96; font-weight:700; text-transform:uppercase;">Funnel Efficiency</span>
                        <h3 style="margin:0; color:#654ea3;">{funnel_metrics['overall_efficiency']:.2f}%</h3>
                        <span style="font-size:0.75rem; color:#6c757d;">Conversions per Impression</span>
                    </div>
                    <div>
                        <span style="font-size:0.8rem; color:#868e96; font-weight:700; text-transform:uppercase;">Drop-Off Rate</span>
                        <h3 style="margin:0; color:#ff5858;">{(100.0 - funnel_metrics['overall_efficiency']):.2f}%</h3>
                        <span style="font-size:0.75rem; color:#6c757d;">Total audience drop-off</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
            st.markdown("---")
            
            # Rankings
            rankings = get_campaign_rankings(filtered_df)
            col_chart, col_rank_sel = st.columns([3, 1])
            
            with col_rank_sel:
                chart_metric = st.radio(
                    "Rank Campaigns By:",
                    options=[
                        "Top 10 by Revenue", 
                        "Top 10 by ROAS", 
                        "Top 10 by Conversion Rate",
                        "Bottom 10 by ROAS", 
                        "Highest CPA Campaigns"
                    ],
                    key="camp_rank_radio"
                )
                
            if chart_metric == "Top 10 by Revenue":
                chart_data = rankings['top_revenue']
                y_val = 'revenue'
                title = "Top 10 Campaigns by Revenue ($)"
                color = '#2a5298'
            elif chart_metric == "Top 10 by ROAS":
                chart_data = rankings['top_roas']
                y_val = 'roas'
                title = "Top 10 Campaigns by ROAS (multiplier)"
                color = '#38ef7d'
            elif chart_metric == "Top 10 by Conversion Rate":
                chart_data = rankings['top_conv_rate']
                y_val = 'conversion_rate'
                title = "Top 10 Campaigns by Conversion Rate (%)"
                color = '#00c6ff'
            elif chart_metric == "Bottom 10 by ROAS":
                chart_data = rankings['bottom_roas']
                y_val = 'roas'
                title = "Bottom 10 Campaigns by ROAS (spend >= $10)"
                color = '#ff5858'
            else:
                chart_data = rankings['highest_cpa']
                y_val = 'cpa'
                title = "Highest CPA Campaigns ($ per conversion)"
                color = '#e0a800'
                
            with col_chart:
                if chart_data.empty:
                    st.info("Not enough data to display campaign rankings.")
                else:
                    fig = px.bar(
                        chart_data.sort_values(by=y_val, ascending=True), 
                        x=y_val, y='campaign_name', orientation='h',
                        title=title, color_discrete_sequence=[color]
                    )
                    apply_custom_plotly_style(fig)
                    fig.update_layout(margin=dict(l=150, r=20, t=50, b=20))
                    st.plotly_chart(fig, use_container_width=True)
                    
            st.markdown("---")
            
            # Comparison matrix
            st.markdown("#### 📋 Campaign Comparison Matrix")
            all_campaigns = rankings['all'].copy()
            if not all_campaigns.empty:
                search_query = st.text_input("🔍 Search Campaigns by Name:", "", key="camp_search")
                if search_query:
                    all_campaigns = all_campaigns[all_campaigns['campaign_name'].str.contains(search_query, case=False)]
                    
                col_names = {
                    'campaign_name': 'Campaign Name', 'revenue': 'Revenue', 'spend': 'Spend',
                    'clicks': 'Clicks', 'conversions': 'Conversions', 'ctr': 'CTR',
                    'conversion_rate': 'Conversion Rate', 'cpc': 'CPC', 'cpa': 'CPA', 'roas': 'ROAS'
                }
                
                st.dataframe(
                    all_campaigns[list(col_names.keys())].rename(columns=col_names),
                    use_container_width=True,
                    column_config={
                        "Revenue": st.column_config.NumberColumn("Revenue", format="$%,.2f"),
                        "Spend": st.column_config.NumberColumn("Spend", format="$%,.2f"),
                        "CTR": st.column_config.NumberColumn("CTR", format="%.2f%%"),
                        "Conversion Rate": st.column_config.NumberColumn("Conv. Rate", format="%.2f%%"),
                        "CPC": st.column_config.NumberColumn("CPC", format="$%,.2f"),
                        "CPA": st.column_config.NumberColumn("CPA", format="$%,.2f"),
                        "ROAS": st.column_config.NumberColumn("ROAS", format="%.2fx")
                    }
                )
                
                # Export Filtered CSV Button
                csv_data = filtered_df.to_csv(index=False)
                st.download_button(
                    label="📥 Export Filtered Campaign Data (CSV)",
                    data=csv_data,
                    file_name="filtered_campaign_data.csv",
                    mime="text/csv",
                    key="download_filtered_csv"
                )

        # ------------------ Tab 2: Platform & Geography ------------------
        with tab_plat_geo:
            st.markdown("### 🔌 Platform & Geographic Channels")
            
            st.markdown("#### Platform Performance")
            plat_results = get_platform_analysis(filtered_df)
            plat_df = plat_results['data']
            
            if plat_df.empty:
                st.warning("No platform data available.")
            else:
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown(f"""
                    <div class="integrity-card" style="border-left: 5px solid #28a745; text-align: center;">
                        <div class="integrity-num">{plat_results['best_platform']}</div>
                        <div class="integrity-label">🏆 Best Platform (ROAS)</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col2:
                    st.markdown(f"""
                    <div class="integrity-card" style="border-left: 5px solid #dc3545; text-align: center;">
                        <div class="integrity-num">{plat_results['worst_platform']}</div>
                        <div class="integrity-label">⚠️ Worst Platform (ROAS)</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col3:
                    ranks_str = " → ".join(plat_results['ranking'])
                    st.markdown(f"""
                    <div class="integrity-card" style="border-left: 5px solid #00c6ff; text-align: center;">
                        <div class="integrity-num" style="font-size:0.95rem; padding-top:6px; padding-bottom:6px;">{ranks_str}</div>
                        <div class="integrity-label">🔢 Platform Rankings</div>
                    </div>
                    """, unsafe_allow_html=True)
                
                st.markdown("<div style='height:20px;'></div>", unsafe_allow_html=True)
                
                col_p1, col_p2 = st.columns(2)
                with col_p1:
                    fig_plat_rev = px.pie(
                        plat_df, values='revenue', names='platform', hole=0.45, 
                        title="Revenue Contribution by Platform", color_discrete_sequence=px.colors.qualitative.Prism
                    )
                    apply_custom_plotly_style(fig_plat_rev)
                    st.plotly_chart(fig_plat_rev, use_container_width=True)
                    
                    fig_plat_roas = px.bar(
                        plat_df.sort_values('roas', ascending=False), x='platform', y='roas',
                        title="ROAS by Platform (multiplier)", color='roas', color_continuous_scale='Greens'
                    )
                    apply_custom_plotly_style(fig_plat_roas)
                    st.plotly_chart(fig_plat_roas, use_container_width=True)
                    
                with col_p2:
                    fig_plat_spend = px.pie(
                        plat_df, values='spend', names='platform', hole=0.45, 
                        title="Ad Spend Share by Platform", color_discrete_sequence=px.colors.qualitative.Prism
                    )
                    apply_custom_plotly_style(fig_plat_spend)
                    st.plotly_chart(fig_plat_spend, use_container_width=True)
                    
                    fig_plat_cr = px.bar(
                        plat_df.sort_values('conversion_rate', ascending=False), x='platform', y='conversion_rate',
                        title="Conversion Rate by Platform (%)", color='conversion_rate', color_continuous_scale='Blues'
                    )
                    apply_custom_plotly_style(fig_plat_cr)
                    st.plotly_chart(fig_plat_cr, use_container_width=True)
                    
            st.markdown("---")
            
            # Country markets
            st.markdown("#### 🌍 Geographic Markets")
            geo_results = get_geographic_analysis(filtered_df)
            geo_df = geo_results['data']
            
            if geo_df.empty:
                st.warning("No country data available.")
            else:
                col_g1, col_g2 = st.columns(2)
                with col_g1:
                    fig_geo_rev = px.bar(
                        geo_df.sort_values(by='revenue', ascending=False), x='country', y=['revenue', 'spend'],
                        title="Revenue vs Spend by Country ($)", barmode='group',
                        color_discrete_map={'revenue': '#2a5298', 'spend': '#ff5858'},
                        labels={'value': 'Amount ($)', 'variable': 'Metric'}
                    )
                    apply_custom_plotly_style(fig_geo_rev)
                    st.plotly_chart(fig_geo_rev, use_container_width=True)
                with col_g2:
                    fig_geo_conv = px.bar(
                        geo_df.sort_values(by='conversions', ascending=False), x='country', y='conversions',
                        title="Conversions by Country (count)", color_discrete_sequence=['#eaafc8']
                    )
                    apply_custom_plotly_style(fig_geo_conv)
                    st.plotly_chart(fig_geo_conv, use_container_width=True)
                    
            st.markdown("---")
            
            # Category scatter bubble chart
            st.markdown("#### 📣 Campaign Categories")
            type_df = get_campaign_type_analysis(filtered_df)
            if not type_df.empty:
                fig_type_bubble = px.scatter(
                    type_df, x='conversion_rate', y='roas', size='revenue',
                    color='campaign_type', text='campaign_type',
                    title="Category Efficiency Bubble Chart (size = Revenue)",
                    labels={'conversion_rate': 'Conversion Rate (%)', 'roas': 'ROAS (multiplier)'}
                )
                fig_type_bubble.update_traces(textposition='top center')
                apply_custom_plotly_style(fig_type_bubble)
                st.plotly_chart(fig_type_bubble, use_container_width=True)

        # ------------------ Tab 3: Scenario Planner ------------------
        with tab_simulation:
            st.markdown("### 🔮 AI Scenario Simulator")
            st.markdown("Simulate budget adjustments and CVR changes to forecast ad revenue yields.")
            
            col_ctrl, col_viz = st.columns([1.1, 1.9])
            platforms_list = ["All"] + list(filtered_df['platform'].unique())
            
            with col_ctrl:
                st.markdown("##### ⚙️ Simulation Controls")
                sim_platform = st.selectbox(
                    "Target Segment Platform:",
                    options=platforms_list,
                    index=0,
                    key="sim_plat_select"
                )
                st.markdown("---")
                budget_pct = st.slider("Adjust Ad Spend Budget (%)", -50, 150, 0, 5, key="sim_spend_slider")
                roas_pct = st.slider("Adjust Creative Return (ROAS %)", -30, 100, 0, 5, key="sim_roas_slider")
                cvr_pct = st.slider("Adjust Landing Page CVR (%)", -20, 100, 0, 5, key="sim_cvr_slider")
                cpa_pct = st.slider("Adjust Acquisition Cost (CPA %)", -40, 40, 0, 5, key="sim_cpa_slider")
                
            sim_res = run_what_if_simulation(filtered_df, budget_pct, cvr_pct, cpa_pct, roas_pct, sim_platform)
            
            if not sim_res:
                st.error("Simulation failed. Check dataset columns.")
            else:
                curr = sim_res['current']
                sim = sim_res['simulated']
                
                with col_viz:
                    st.markdown("##### 🔮 Simulation Summary Projection")
                    c1, c2, c3 = st.columns(3)
                    with c1:
                        st.metric(
                            label="Simulated Ad Spend",
                            value=f"${sim['spend']:,.2f}",
                            delta=f"{(sim['spend'] - curr['spend'])/curr['spend']*100:.1f}%" if curr['spend'] > 0 else "0.0%"
                        )
                    with c2:
                        st.metric(
                            label="Simulated Revenue",
                            value=f"${sim['revenue']:,.2f}",
                            delta=f"{(sim['revenue'] - curr['revenue'])/curr['revenue']*100:.1f}%" if curr['revenue'] > 0 else "0.0%"
                        )
                    with c3:
                        st.metric(
                            label="Simulated ROAS",
                            value=f"{sim['roas']:.2f}x",
                            delta=f"{(sim['roas'] - curr['roas'])/curr['roas']*100:.1f}%" if curr['roas'] > 0 else "0.0%"
                        )
                        
                    st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)
                    
                    c4, c5 = st.columns(2)
                    with c4:
                        st.metric(
                            label="Simulated Conversions",
                            value=f"{sim['conversions']:,.0f}",
                            delta=f"{(sim['conversions'] - curr['conversions'])/curr['conversions']*100:.1f}%" if curr['conversions'] > 0 else "0.0%"
                        )
                    with c5:
                        st.metric(
                            label="Simulated CPA",
                            value=f"${sim['cpa']:.2f}",
                            delta=f"{(sim['cpa'] - curr['cpa'])/curr['cpa']*100:.1f}%" if curr['cpa'] > 0 else "0.0%",
                            delta_color="inverse"
                        )
                        
                    st.markdown("---")
                    
                    st.markdown(f"""
                    <div style="background-color: rgba(42, 82, 152, 0.03); border: 1px solid rgba(42, 82, 152, 0.15); border-left: 5px solid #2a5298; border-radius: 8px; padding: 1rem; margin-bottom: 1.5rem;">
                        <div style="font-weight: 700; color: #2a5298; margin-bottom: 0.25rem; font-size: 0.95rem;">📊 Business Impact Statement</div>
                        <p style="margin: 0; font-size: 0.9rem; line-height: 1.5; color: var(--text-color, #495057);">{sim_res['narrative']}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Bar Chart
                    fig_sim = go.Figure()
                    fig_sim.add_trace(go.Bar(
                        x=['Spend', 'Revenue'], y=[curr['spend'], curr['revenue']],
                        name='Current Baseline', marker_color='#6c757d',
                        hovertemplate="Current: $%{y:,.2f}<extra></extra>"
                    ))
                    fig_sim.add_trace(go.Bar(
                        x=['Spend', 'Revenue'], y=[sim['spend'], sim['revenue']],
                        name='Simulated Scenario', marker_color='#2a5298',
                        hovertemplate="Simulated: $%{y:,.2f}<extra></extra>"
                    ))
                    fig_sim.update_layout(
                        barmode='group',
                        title="Financial Projection Comparison (Spend vs Revenue)",
                        yaxis_title="Amount ($)"
                    )
                    apply_custom_plotly_style(fig_sim)
                    st.plotly_chart(fig_sim, use_container_width=True)
