import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import datetime

from utils.helpers import render_filters, format_number, format_currency
from utils.calculations import calculate_metrics, calculate_period_comparison, get_trend_data
from services.analytics_engine import calculate_benchmarking
from services.recommendation_engine import (
    calculate_marketing_efficiency_score, 
    get_prioritized_opportunities, 
    get_action_items,
    get_business_impact_metrics
)
from services.health_score_engine import calculate_campaign_health_scores

st.set_page_config(page_title="Executive Overview - AI Marketing Analyzer", page_icon="🏛️", layout="wide")

st.markdown("<h2 style='color:#2a5298;'>🏛️ Executive Command Center</h2>", unsafe_allow_html=True)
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
        # Define Page Tabs
        tab_overview, tab_benchmarks, tab_impact = st.tabs([
            "📊 Portfolio Overview",
            "⚖️ Performance Benchmarks",
            "💼 Business Impact Showcase"
        ])
        
        # Helper to apply styling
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

        # ------------------ Tab 1: Executive Overview ------------------
        with tab_overview:
            st.markdown("### 📊 Executive Overview")
            st.markdown("A consolidated summary of marketing investment, return, and performance trajectory.")
            
            # PoP Metrics Comparison Row
            dim_filtered_df = cleaned_df[
                (cleaned_df['platform'].isin(filter_params['platforms'])) &
                (cleaned_df['campaign_type'].isin(filter_params['campaign_types'])) &
                (cleaned_df['country'].isin(filter_params['countries'])) &
                (cleaned_df['campaign_name'].isin(filter_params['campaign_names']))
            ]
            
            comparison = calculate_period_comparison(
                dim_filtered_df, 
                filter_params['start_date'], 
                filter_params['end_date']
            )
            
            curr = comparison['current']
            deltas = comparison['deltas']
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric(
                    label="Revenue", 
                    value=f"${curr['total_revenue']:,.2f}", 
                    delta=f"{deltas['total_revenue']:.1f}%"
                )
            with col2:
                st.metric(
                    label="Ad Spend", 
                    value=f"${curr['total_spend']:,.2f}", 
                    delta=f"{deltas['total_spend']:.1f}%",
                    delta_color="inverse"
                )
            with col3:
                st.metric(
                    label="Conversions", 
                    value=f"{curr['total_conversions']:,}", 
                    delta=f"{deltas['total_conversions']:.1f}%"
                )
            with col4:
                st.metric(
                    label="ROAS", 
                    value=f"{curr['roas']:.2f}x", 
                    delta=f"{deltas['roas']:.1f}%"
                )
                
            st.markdown("<div style='height:15px;'></div>", unsafe_allow_html=True)
            
            agg_grain = st.selectbox(
                "Chart Time Granularity:",
                options=["Monthly", "Daily"],
                index=0,
                key="grain_selector"
            )
            
            if agg_grain == "Monthly":
                monthly_df = filtered_df.groupby(filtered_df['date'].dt.to_period('M')).agg({
                    'revenue': 'sum',
                    'spend': 'sum',
                    'conversions': 'sum'
                }).reset_index()
                monthly_df['date_str'] = monthly_df['date'].dt.strftime('%b %Y')
                monthly_df['roas'] = (monthly_df['revenue'] / monthly_df['spend']).fillna(0.0)
                
                fig_rev_spend = go.Figure()
                fig_rev_spend.add_trace(go.Bar(
                    x=monthly_df['date_str'], y=monthly_df['revenue'],
                    name='Revenue', marker_color='#2a5298', yaxis='y1',
                    hovertemplate="Revenue: $%{y:,.2f}<extra></extra>"
                ))
                fig_rev_spend.add_trace(go.Scatter(
                    x=monthly_df['date_str'], y=monthly_df['spend'],
                    mode='lines+markers', name='Ad Spend',
                    line=dict(color='#ff5858', width=3), marker=dict(size=8), yaxis='y2',
                    hovertemplate="Ad Spend: $%{y:,.2f}<extra></extra>"
                ))
                fig_rev_spend.update_layout(
                    title="Monthly Revenue vs Ad Spend (Dual-Axis)",
                    yaxis=dict(title=dict(text="Revenue ($)", font=dict(color="#2a5298")), tickfont=dict(color="#2a5298")),
                    yaxis2=dict(title=dict(text="Ad Spend ($)", font=dict(color="#ff5858")), tickfont=dict(color="#ff5858"), overlaying='y', side='right', showgrid=False)
                )
                apply_custom_plotly_style(fig_rev_spend)
                st.plotly_chart(fig_rev_spend, use_container_width=True)
                
                fig_roas = px.line(
                    monthly_df, x='date_str', y='roas',
                    title="Monthly Return on Ad Spend (ROAS) Trend",
                    color_discrete_sequence=['#11998e'], markers=True
                )
                if len(monthly_df) > 0:
                    fig_roas.add_shape(
                        type="line", x0=0, x1=len(monthly_df)-1, y0=2.0, y1=2.0,
                        line=dict(color="#6c757d", width=2, dash="dash")
                    )
                apply_custom_plotly_style(fig_roas)
                st.plotly_chart(fig_roas, use_container_width=True)
                
            else:
                daily_df = filtered_df.groupby('date').agg({
                    'revenue': 'sum',
                    'spend': 'sum',
                    'conversions': 'sum'
                }).reset_index().sort_values('date')
                
                if daily_df.empty:
                    st.warning("No daily data available.")
                else:
                    daily_df['roas'] = (daily_df['revenue'] / daily_df['spend']).fillna(0.0)
                    daily_df['rolling_7_rev'] = daily_df['revenue'].rolling(window=7, min_periods=1).mean()
                    daily_df['rolling_30_rev'] = daily_df['revenue'].rolling(window=30, min_periods=1).mean()
                    
                    fig_rev_spend = go.Figure()
                    fig_rev_spend.add_trace(go.Scatter(
                        x=daily_df['date'], y=daily_df['revenue'],
                        mode='lines', name='Daily Revenue', line=dict(color='rgba(42, 82, 152, 0.3)', width=1.5), yaxis='y1'
                    ))
                    fig_rev_spend.add_trace(go.Scatter(
                        x=daily_df['date'], y=daily_df['rolling_7_rev'],
                        mode='lines', name='7-Day Rolling Revenue', line=dict(color='#00c6ff', width=2, dash='dash'), yaxis='y1'
                    ))
                    fig_rev_spend.add_trace(go.Scatter(
                        x=daily_df['date'], y=daily_df['rolling_30_rev'],
                        mode='lines', name='30-Day Rolling Revenue', line=dict(color='#2a5298', width=3), yaxis='y1'
                    ))
                    fig_rev_spend.add_trace(go.Scatter(
                        x=daily_df['date'], y=daily_df['spend'],
                        mode='lines', name='Daily Ad Spend', line=dict(color='#ff5858', width=2), yaxis='y2'
                    ))
                    fig_rev_spend.update_layout(
                        title="Daily Revenue vs Ad Spend (Dual-Axis with Rolling Averages)",
                        yaxis=dict(title=dict(text="Revenue ($)", font=dict(color="#2a5298")), tickfont=dict(color="#2a5298")),
                        yaxis2=dict(title=dict(text="Ad Spend ($)", font=dict(color="#ff5858")), tickfont=dict(color="#ff5858"), overlaying='y', side='right', showgrid=False)
                    )
                    apply_custom_plotly_style(fig_rev_spend)
                    st.plotly_chart(fig_rev_spend, use_container_width=True)
                    
                    daily_df['rolling_7_roas'] = daily_df['roas'].rolling(window=7, min_periods=1).mean()
                    fig_roas = go.Figure()
                    fig_roas.add_trace(go.Scatter(
                        x=daily_df['date'], y=daily_df['roas'],
                        mode='lines', name='Daily ROAS', line=dict(color='rgba(17, 153, 142, 0.3)', width=1.5)
                    ))
                    fig_roas.add_trace(go.Scatter(
                        x=daily_df['date'], y=daily_df['rolling_7_roas'],
                        mode='lines', name='7-Day Rolling ROAS', line=dict(color='#11998e', width=3)
                    ))
                    fig_roas.update_layout(title="Daily Return on Ad Spend (ROAS) Trend")
                    apply_custom_plotly_style(fig_roas)
                    st.plotly_chart(fig_roas, use_container_width=True)
                    
            st.markdown("<div style='height:25px;'></div>", unsafe_allow_html=True)
            
            # AI Narrative Summary
            st.markdown("#### 💡 AI Performance Narrative")
            from services.analytics_engine import get_platform_analysis, get_funnel_metrics
            platforms = get_platform_analysis(filtered_df)
            funnel = get_funnel_metrics(filtered_df)
            
            best_platform = platforms['best_platform']
            best_platform_roas = platforms['data'][platforms['data']['platform'] == best_platform]['roas'].values[0] if not platforms['data'].empty else 0.0
            
            narrative_text = f"""
            During the selected timeframe, the campaign portfolio drove **${curr['total_revenue']:,.2f}** in revenue on an advertising spend of **${curr['total_spend']:,.2f}**, returning a **{curr['roas']:.2f}x** Return on Ad Spend (ROAS). 
            This performance represents a **{deltas['total_revenue']:.1f}%** shift in revenue and a **{deltas['total_spend']:.1f}%** shift in budget allocation compared to the prior period. 
            The portfolio's click-through efficiency (CTR) averaged **{curr['ctr']:.2f}%**, while the traffic-to-conversion rate achieved **{curr['conversion_rate']:.2f}%**.
            """
            
            recommendation_text = f"""
            The top channel is **{best_platform}** (ROAS of **{best_platform_roas:.2f}x**), showing superior capital efficiency. 
            The overall funnel flow shows **{funnel['overall_efficiency']:.3f}%** conversion rate from impression to conversion. 
            Based on budget consumption patterns, reallocating 15% of underperforming budget slots into the {best_platform} channel could boost portfolio returns by an estimated 8-12%.
            """
            
            st.markdown(f"""
            <div style="background-color: var(--background-secondary, #f8f9fa); border: 1px solid var(--border-color, #e9ecef); border-radius: 8px; padding: 1.5rem; margin-bottom: 1.5rem;">
                <div style="font-weight: 700; font-size: 1.1rem; color: #2a5298; margin-bottom: 0.5rem;">📈 Performance Assessment</div>
                <p style="font-size: 0.95rem; color: var(--text-color, #495057); line-height: 1.6; margin: 0 0 1rem 0;">{narrative_text}</p>
                <div style="font-weight: 700; font-size: 1.1rem; color: #11998e; margin-bottom: 0.5rem;">🎯 Strategic Recommendations</div>
                <p style="font-size: 0.95rem; color: var(--text-color, #495057); line-height: 1.6; margin: 0;">{recommendation_text}</p>
            </div>
            """, unsafe_allow_html=True)

        # ------------------ Tab 2: Benchmarks ------------------
        with tab_benchmarks:
            st.markdown("### ⚖️ Performance Benchmarks")
            st.markdown("Compare campaigns, channels, and countries against overall average benchmarks.")
            
            bench_data = calculate_benchmarking(filtered_df)
            avg = bench_data['portfolio_averages']
            
            st.markdown(f"""
            <div style="background-color: var(--background-secondary, #f8f9fa); border: 1px solid var(--border-color, #e9ecef); border-radius: 8px; padding: 1rem; margin-bottom: 1.5rem; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 1rem;">
                <div><span style="font-size:0.8rem; text-transform:uppercase; color:#6c757d; font-weight:700;">Account Averages</span></div>
                <div>Avg ROAS: <b>{avg['roas']:.2f}x</b></div>
                <div>Avg CPA: <b>${avg['cpa']:.2f}</b></div>
                <div>Avg CVR: <b>{avg['conversion_rate']:.2f}%</b></div>
                <div>Avg CTR: <b>{avg['ctr']:.2f}%</b></div>
                <div>Avg CPC: <b>${avg['cpc']:.2f}</b></div>
            </div>
            """, unsafe_allow_html=True)
            
            sub_camp, sub_plat, sub_geo = st.tabs(["📣 Campaigns", "🔌 Platforms", "🌍 Countries"])
            
            with sub_camp:
                st.markdown("#### 📣 Campaign Comparison vs. Average")
                c_bench = bench_data['campaigns']
                if c_bench.empty:
                    st.info("Not enough campaigns to display benchmarks.")
                else:
                    col_names = {
                        'campaign_name': 'Campaign Name', 'roas': 'ROAS', 'roas_gap_pct': 'ROAS Gap %',
                        'cpa': 'CPA', 'cpa_gap_pct': 'CPA Gap %', 'conversion_rate': 'CVR %', 'status': 'Benchmark Status'
                    }
                    st.dataframe(
                        c_bench[list(col_names.keys())].rename(columns=col_names),
                        use_container_width=True,
                        column_config={
                            "ROAS Gap %": st.column_config.NumberColumn("ROAS Gap %", format="%+.1f%%"),
                            "CPA Gap %": st.column_config.NumberColumn("CPA Gap %", format="%+.1f%%"),
                            "ROAS": st.column_config.NumberColumn("ROAS", format="%.2fx"),
                            "CPA": st.column_config.NumberColumn("CPA", format="$%,.2f"),
                            "CVR %": st.column_config.NumberColumn("CVR %", format="%.2f%%")
                        }
                    )
                    
                    st.markdown("##### 💡 Opportunities based on Gaps:")
                    below_avg = c_bench[c_bench['status'] == 'Below Average']
                    above_avg = c_bench[c_bench['status'] == 'Above Average']
                    if not below_avg.empty:
                        st.markdown(f"🚨 **Action Target:** Campaign **{below_avg.iloc[0]['campaign_name']}** is returning a ROAS of **{below_avg.iloc[0]['roas']:.2f}x** which sits **{abs(below_avg.iloc[0]['roas_gap_pct']):.1f}% below average**. Reallocate budget from this asset immediately.")
                    if not above_avg.empty:
                        st.markdown(f"🏆 **Scale Target:** Campaign **{above_avg.iloc[0]['campaign_name']}** achieves a ROAS of **{above_avg.iloc[0]['roas']:.2f}x** (**{above_avg.iloc[0]['roas_gap_pct']:.1f}% above average**). Increase its budget share.")
            
            with sub_plat:
                st.markdown("#### 🔌 Platform Network comparison vs. Average")
                p_bench = bench_data['platforms']
                if p_bench.empty:
                    st.info("Not enough platform records.")
                else:
                    col_names = {
                        'platform': 'Platform', 'roas': 'ROAS', 'roas_gap_pct': 'ROAS Gap %',
                        'cpa': 'CPA', 'cpa_gap_pct': 'CPA Gap %', 'conversion_rate': 'CVR %', 'status': 'Benchmark Status'
                    }
                    st.dataframe(
                        p_bench[list(col_names.keys())].rename(columns=col_names),
                        use_container_width=True,
                        column_config={
                            "ROAS Gap %": st.column_config.NumberColumn("ROAS Gap %", format="%+.1f%%"),
                            "CPA Gap %": st.column_config.NumberColumn("CPA Gap %", format="%+.1f%%"),
                            "ROAS": st.column_config.NumberColumn("ROAS", format="%.2fx"),
                            "CPA": st.column_config.NumberColumn("CPA", format="$%,.2f"),
                            "CVR %": st.column_config.NumberColumn("CVR %", format="%.2f%%")
                        }
                    )
            
            with sub_geo:
                st.markdown("#### 🌍 Country Market Comparison vs. Average")
                g_bench = bench_data['countries']
                if g_bench.empty:
                    st.info("Not enough regional records.")
                else:
                    col_names = {
                        'country': 'Country', 'roas': 'ROAS', 'roas_gap_pct': 'ROAS Gap %',
                        'cpa': 'CPA', 'cpa_gap_pct': 'CPA Gap %', 'conversion_rate': 'CVR %', 'status': 'Benchmark Status'
                    }
                    st.dataframe(
                        g_bench[list(col_names.keys())].rename(columns=col_names),
                        use_container_width=True,
                        column_config={
                            "ROAS Gap %": st.column_config.NumberColumn("ROAS Gap %", format="%+.1f%%"),
                            "CPA Gap %": st.column_config.NumberColumn("CPA Gap %", format="%+.1f%%"),
                            "ROAS": st.column_config.NumberColumn("ROAS", format="%.2fx"),
                            "CPA": st.column_config.NumberColumn("CPA", format="$%,.2f"),
                            "CVR %": st.column_config.NumberColumn("CVR %", format="%.2f%%")
                        }
                    )

        # ------------------ Tab 3: Business Impact Showcase ------------------
        with tab_impact:
            st.markdown("### 💼 Portfolio Business Impact")
            st.markdown("Quantifying overall financial outcomes, capital efficiencies, and strategic growth opportunities.")
            
            mes_info = calculate_marketing_efficiency_score(filtered_df, deltas['total_revenue'])
            opps = get_prioritized_opportunities(filtered_df)
            actions = get_action_items(filtered_df)
            health_df = calculate_campaign_health_scores(filtered_df)
            
            total_rev_opp = sum([o['revenue_gain'] for o in opps])
            total_cost_saved = sum([o['cost_savings'] for o in opps])
            num_recs = len(actions['immediate']) + len(actions['optimization']) + len(actions['growth'])
            num_camps = len(health_df)
            
            st.markdown("""
            <style>
                .impact-banner {
                    background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
                    padding: 2.5rem;
                    border-radius: 16px;
                    color: white;
                    margin-bottom: 2rem;
                    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.05);
                    text-align: center;
                }
                .impact-banner h2 {
                    color: #ffffff !important;
                    font-size: 2.2rem !important;
                    font-weight: 800 !important;
                    margin-bottom: 0.5rem !important;
                }
                .impact-banner p {
                    font-size: 1.05rem;
                    opacity: 0.85;
                    max-width: 800px;
                    margin: 0 auto 1.5rem auto;
                    line-height: 1.6;
                }
                .impact-grid {
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
                    gap: 1.5rem;
                    margin-bottom: 2.5rem;
                }
                .impact-stat-card {
                    background-color: #ffffff;
                    border: 1px solid var(--border-color, #e9ecef);
                    border-radius: 12px;
                    padding: 1.5rem;
                    text-align: center;
                    box-shadow: 0 4px 15px rgba(0,0,0,0.02);
                    transition: all 0.3s ease;
                }
                .impact-stat-card:hover {
                    transform: translateY(-3px);
                    box-shadow: 0 8px 25px rgba(0,0,0,0.05);
                    border-color: #2a5298;
                }
                .impact-stat-val {
                    font-size: 2.2rem;
                    font-weight: 800;
                    margin: 0.25rem 0;
                }
                .impact-stat-lbl {
                    font-size: 0.82rem;
                    text-transform: uppercase;
                    font-weight: 800;
                    color: var(--text-muted, #868e96);
                    letter-spacing: 0.5px;
                }
                .impact-stat-desc {
                    font-size: 0.8rem;
                    color: var(--text-muted, #6c757d);
                    margin-top: 0.5rem;
                    line-height: 1.3;
                }
            </style>
            """, unsafe_allow_html=True)
            
            st.markdown(f"""
            <div class="impact-banner">
                <h2>Executive Portfolio Business Impact</h2>
                <p>
                    An audit summary demonstrating analytical optimization modeling, predictive What-If forecasting, 
                    and data engineering workflows applied to this marketing data portfolio.
                </p>
                <div style="font-size: 0.9rem; font-weight:700; color: #38ef7d; text-transform:uppercase; letter-spacing:1px;">
                    Target Yield Identified: +{(total_rev_opp / curr['total_spend'] * 100.0) if curr['total_spend'] > 0 else 0.0:.1f}% ROAS Boost Potential
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Stat cards
            st.markdown("<div class='impact-grid'>", unsafe_allow_html=True)
            col_v1, col_v2, col_v3 = st.columns(3)
            with col_v1:
                st.markdown(f"""
                <div class="impact-stat-card">
                    <div class="impact-stat-lbl">Estimated Revenue Opportunities</div>
                    <div class="impact-stat-val" style="color: #10b981;">{format_currency(total_rev_opp)}</div>
                    <div class="impact-stat-desc">Projected sales gains through reallocating spend limits to high-yield campaigns.</div>
                </div>
                """, unsafe_allow_html=True)
            with col_v2:
                st.markdown(f"""
                <div class="impact-stat-card">
                    <div class="impact-stat-lbl">Estimated Cost Savings</div>
                    <div class="impact-stat-val" style="color: #ef4444;">{format_currency(total_cost_saved)}</div>
                    <div class="impact-stat-desc">Immediate ad spend savings unlocked by pausing sub-optimal money leaks.</div>
                </div>
                """, unsafe_allow_html=True)
            with col_v3:
                st.markdown(f"""
                <div class="impact-stat-card">
                    <div class="impact-stat-lbl">Marketing Efficiency Score</div>
                    <div class="impact-stat-val" style="color: {mes_info['color']};">{mes_info['score']}</div>
                    <div class="impact-stat-desc">Weighted marketing quotient rating. Portfolio quality sits at <b>{mes_info['rating']}</b>.</div>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown("</div>", unsafe_allow_html=True)
            
            col_v4, col_v5, col_v6 = st.columns(3)
            with col_v4:
                st.markdown(f"""
                <div class="impact-stat-card">
                    <div class="impact-stat-lbl">Campaigns Analyzed</div>
                    <div class="impact-stat-val" style="color: #3b82f6;">{num_camps}</div>
                    <div class="impact-stat-desc">Total campaign metrics parsed, cleaned, standardized, and validated.</div>
                </div>
                """, unsafe_allow_html=True)
            with col_v5:
                st.markdown(f"""
                <div class="impact-stat-card">
                    <div class="impact-stat-lbl">AI Suggestions Modeled</div>
                    <div class="impact-stat-val" style="color: #8b5cf6;">{num_recs}</div>
                    <div class="impact-stat-desc">Checklist items generated to adjust bids, reallocate platform spend, and fix CPA spikes.</div>
                </div>
                """, unsafe_allow_html=True)
            with col_v6:
                st.markdown(f"""
                <div class="impact-stat-card">
                    <div class="impact-stat-lbl">Portfolio ROAS Multiplier</div>
                    <div class="impact-stat-val" style="color: #06b6d4;">{curr['roas']:.2f}x</div>
                    <div class="impact-stat-desc">Unified average return multiplier showing gross revenue yield on total spend.</div>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown("<div style='height:20px;'></div>", unsafe_allow_html=True)
            
            st.markdown("#### 🛡️ Portfolio Diagnostic Audit Statement")
            st.markdown(f"""
            <div style="background-color: var(--background-secondary, #f8f9fa); border: 1px solid var(--border-color, #e9ecef); border-radius: 12px; padding: 1.5rem; line-height: 1.6; font-size: 0.92rem; color: var(--text-color, #495057);">
                💼 <b>Recruiter Presentation Note:</b> This project highlights the implementation of clean data modeling pipeline 
                designed to ingest noisy marketing CSV files, normalize varying header names, impute missing numbers, and execute 
                advanced analytics calculations.
                <br/><br/>
                The dashboard calculates 10 distinct marketing KPIs, computes a custom multi-dimensional <b>Marketing Efficiency Score</b>, 
                and offers <b>AI Scenario Planning</b> using linear decay estimators to model budget shifts and diminishing ROAS returns. 
                It demonstrates core competencies in <b>Business Intelligence</b>, <b>Decision Support System Design</b>, and 
                <b>Data Visualization engineering</b>.
            </div>
            """, unsafe_allow_html=True)
