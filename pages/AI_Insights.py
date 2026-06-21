import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import os
import tempfile

from utils.helpers import render_filters, format_number, format_currency
from utils.calculations import (
    calculate_metrics, 
    calculate_period_comparison, 
    generate_time_series_forecast, 
    detect_anomalies
)
from services.analytics_engine import (
    get_campaign_rankings, 
    get_platform_analysis, 
    get_geographic_analysis,
    generate_business_insights
)
from services.health_score_engine import calculate_campaign_health_scores, get_alerts, get_performance_alerts
from services.recommendation_engine import (
    generate_executive_ai_summary,
    generate_detailed_briefing,
    get_whats_working,
    get_whats_not_working,
    scan_opportunities,
    get_budget_recommendations,
    get_ai_action_plan,
    get_business_impact_metrics,
    calculate_marketing_efficiency_score,
    get_prioritized_opportunities,
    get_action_items
)
from services.report_generator import generate_pdf_report, generate_docx_report, export_df_to_pdf

st.set_page_config(page_title="AI Insights - AI Marketing Analyzer", page_icon="💡", layout="wide")

st.markdown("<h2 style='color:#2a5298;'>💡 AI Insights & Operations</h2>", unsafe_allow_html=True)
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
        tab_brief, tab_diagnostics, tab_actions, tab_export = st.tabs([
            "💡 Corporate AI Briefing",
            "📈 Diagnostics & Alerts",
            "⚙️ Executive Action Console",
            "📥 Reports Export"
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

        # Compute period growth comparison for MES score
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
        rev_growth_pct = comparison['deltas']['total_revenue']

        # ------------------ Tab 1: Corporate Briefing ------------------
        with tab_brief:
            st.markdown("### 📝 Executive AI Briefing")
            st.markdown("Automated strategic assessment of campaign performance. Output matches executive-level marketing consulting style.")
            
            # Executive Summary card
            summary = generate_executive_ai_summary(filtered_df)
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%); padding: 2rem; border-radius: 12px; color: white; margin-bottom: 2rem; box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);">
                <h4 style="margin: 0 0 0.5rem 0; color: #ffffff !important; font-weight: 800; font-size: 1.25rem;">📝 Executive AI Summary</h4>
                <p style="margin: 0; font-size: 1rem; line-height: 1.6; font-family: 'Outfit', sans-serif;">{summary}</p>
            </div>
            """, unsafe_allow_html=True)
            
            col_working, col_not_working = st.columns(2)
            with col_working:
                st.markdown("#### 🟢 What's Working")
                working_items = get_whats_working(filtered_df)
                for item in working_items:
                    st.markdown(f"""
                    <div style="background-color: var(--background-secondary, #f8f9fa); border: 1px solid var(--border-color, #e9ecef); border-left: 5px solid #28a745; border-radius: 8px; padding: 1rem; margin-bottom: 1rem;">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.25rem;">
                            <span style="font-weight: 700; font-size: 0.95rem; color: var(--text-color, #212529);">{item['label']}</span>
                            <span style="background-color: rgba(40, 167, 69, 0.1); color: #28a745; font-size: 0.75rem; font-weight: 700; padding: 0.15rem 0.4rem; border-radius: 4px;">{item['metric_label']}: {item['metric_value']}</span>
                        </div>
                        <div style="font-weight: 600; font-size: 0.9rem; color: #2a5298; margin-bottom: 0.25rem;">{item['value']}</div>
                        <div style="font-size: 0.85rem; color: var(--text-muted, #6c757d); line-height: 1.4;">{item['explanation']}</div>
                    </div>
                    """, unsafe_allow_html=True)
                    
            with col_not_working:
                st.markdown("#### 🔴 What's Not Working")
                not_working_items = get_whats_not_working(filtered_df)
                for item in not_working_items:
                    border_color = "#dc3545" if item['severity'] == 'Critical' else "#e0a800" if item['severity'] == 'High' else "#6c757d"
                    badge_bg = "rgba(220, 53, 69, 0.1)" if item['severity'] == 'Critical' else "rgba(224, 168, 0, 0.1)" if item['severity'] == 'High' else "rgba(108, 117, 125, 0.1)"
                    badge_color = "#dc3545" if item['severity'] == 'Critical' else "#b38600" if item['severity'] == 'High' else "#6c757d"
                    
                    st.markdown(f"""
                    <div style="background-color: var(--background-secondary, #f8f9fa); border: 1px solid var(--border-color, #e9ecef); border-left: 5px solid {border_color}; border-radius: 8px; padding: 1rem; margin-bottom: 1rem;">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.25rem;">
                            <span style="font-weight: 700; font-size: 0.95rem; color: var(--text-color, #212529);">{item['label']}</span>
                            <div style="display: flex; gap: 0.25rem;">
                                <span style="background-color: {badge_bg}; color: {badge_color}; font-size: 0.72rem; font-weight: 700; padding: 0.15rem 0.4rem; border-radius: 4px;">{item['severity']}</span>
                                <span style="background-color: rgba(108, 117, 125, 0.05); color: var(--text-color, #495057); font-size: 0.72rem; font-weight: 700; padding: 0.15rem 0.4rem; border-radius: 4px;">{item['metric_label']}: {item['metric_value']}</span>
                            </div>
                        </div>
                        <div style="font-weight: 600; font-size: 0.9rem; color: #ff5858; margin-bottom: 0.25rem;">{item['value']}</div>
                        <div style="font-size: 0.85rem; color: var(--text-muted, #6c757d); line-height: 1.4;">{item['explanation']}</div>
                    </div>
                    """, unsafe_allow_html=True)
                    
            st.markdown("---")
            
            # Opportunity Scanner
            st.markdown("#### 🎯 Opportunity Scanner")
            opportunities = scan_opportunities(filtered_df)
            col_opp1, col_opp2 = st.columns(2)
            
            for idx, opp in enumerate(opportunities):
                target_col = col_opp1 if idx % 2 == 0 else col_opp2
                icon = "📈" if opp['type'] == 'scale' else "🚀" if opp['type'] == 'growth' else "🌐" if opp['type'] == 'underutilized' else "💡"
                border_col = "#00c6ff" if opp['type'] == 'scale' else "#11998e" if opp['type'] == 'growth' else "#654ea3" if opp['type'] == 'underutilized' else "#2a5298"
                
                with target_col:
                    st.markdown(f"""
                    <div style="background-color: var(--background-secondary, #ffffff); border: 1px solid var(--border-color, #e9ecef); border-left: 5px solid {border_col}; border-radius: 10px; padding: 1.25rem; margin-bottom: 1rem; box-shadow: 0 4px 6px rgba(0,0,0,0.015);">
                        <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.5rem;">
                            <span style="font-size: 1.25rem;">{icon}</span>
                            <span style="font-weight: 700; font-size: 1.05rem; color: #2a5298;">{opp['title']}</span>
                        </div>
                        <div style="font-weight: 600; font-size: 0.88rem; color: var(--text-color, #495057); margin-bottom: 0.25rem;">Target: {opp['campaign']}</div>
                        <div style="font-size: 0.85rem; color: var(--text-muted, #6c757d); line-height: 1.4; margin-bottom: 0.75rem;">{opp['explanation']}</div>
                        <div style="background-color: rgba(42, 82, 152, 0.03); border: 1px dashed rgba(42, 82, 152, 0.2); border-radius: 6px; padding: 0.6rem 0.8rem; font-size: 0.85rem; color: var(--text-color, #212529);">
                            <b>⚡ Recommended Action:</b> {opp['action']}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

        # ------------------ Tab 2: Diagnostics & Alerts ------------------
        with tab_diagnostics:
            st.markdown("### 📈 Campaign Diagnostics & Predictive Alerts")
            
            col_diag_ctrl, col_diag_chart = st.columns([1, 2])
            
            with col_diag_ctrl:
                st.markdown("##### ⚙️ Diagnostics Controls")
                anomaly_metric = st.selectbox("Select Anomaly Target Metric:", ["spend", "revenue", "conversions"], index=0)
                anomaly_std = st.slider("Anomaly Z-Score Threshold (Std Dev):", 1.0, 3.5, 2.0, 0.1)
                
                forecast_metric = st.selectbox("Select Forecast Target Metric:", ["revenue", "spend", "conversions"], index=0)
                forecast_days = st.slider("Forecast Range (Days):", 7, 30, 14, 1)
                
            with col_diag_chart:
                # 1. Forecast Chart
                forecast_df = generate_time_series_forecast(filtered_df, forecast_metric, forecast_days)
                if not forecast_df.empty:
                    fig_fore = go.Figure()
                    fig_fore.add_trace(go.Scatter(
                        x=forecast_df['date'], y=forecast_df['historical'],
                        mode='lines', name='Historical Data', line=dict(color='#2a5298', width=2)
                    ))
                    fig_fore.add_trace(go.Scatter(
                        x=forecast_df['date'], y=forecast_df['forecast'],
                        mode='lines+markers', name='Predicted Forecast', line=dict(color='#11998e', width=2, dash='dash')
                    ))
                    fig_fore.add_trace(go.Scatter(
                        x=forecast_df['date'], y=forecast_df['upper_bound'],
                        mode='lines', name='Upper Margin (95% CI)', line=dict(width=0), showlegend=False
                    ))
                    fig_fore.add_trace(go.Scatter(
                        x=forecast_df['date'], y=forecast_df['lower_bound'],
                        mode='lines', name='Lower Margin (95% CI)', line=dict(width=0), fill='tonexty',
                        fillcolor='rgba(17, 153, 142, 0.1)', showlegend=False
                    ))
                    fig_fore.update_layout(title=f"Time-Series Forecasting Model: {forecast_metric.title()}")
                    apply_custom_plotly_style(fig_fore)
                    st.plotly_chart(fig_fore, use_container_width=True)
                    
            st.markdown("---")
            
            # Anomalies and Alerts List
            col_alerts, col_anom = st.columns([1.2, 0.8])
            
            with col_alerts:
                st.markdown("#### 🚨 Centralized Alerts Board")
                active_alerts = get_alerts(filtered_df)
                
                for alert in active_alerts:
                    badge_color = "#dc3545" if alert['severity'] == "Critical" else "#fd7e14" if alert['severity'] == "High" else "#f59e0b" if alert['severity'] == "Medium" else "#28a745"
                    badge_bg = "rgba(220,53,69,0.05)" if alert['severity'] == "Critical" else "rgba(253,126,20,0.05)" if alert['severity'] == "High" else "rgba(245,158,11,0.05)"
                    
                    st.markdown(f"""
                    <div style="background-color: {badge_bg}; border: 1px solid var(--border-color, #e9ecef); border-left: 5px solid {badge_color}; border-radius: 8px; padding: 1rem; margin-bottom: 0.8rem;">
                        <div style="display:flex; justify-content:space-between; margin-bottom:0.25rem;">
                            <span style="font-weight: 800; color: {badge_color}; font-size:0.9rem;">{alert['title']}</span>
                            <span style="font-size:0.75rem; text-transform:uppercase; color:{badge_color}; font-weight:800;">{alert['severity']}</span>
                        </div>
                        <div style="font-weight:600; font-size:0.88rem; color:#212529; margin-bottom:0.25rem;">Segment: {alert['segment']}</div>
                        <div style="font-size:0.83rem; color:#495057; line-height:1.4; margin-bottom:0.4rem;">{alert['message']}</div>
                        <div style="font-size:0.82rem; color:#2a5298;"><b>⚡ Fix Action:</b> {alert['action']}</div>
                    </div>
                    """, unsafe_allow_html=True)
                    
            with col_anom:
                st.markdown("#### 🔍 Spend/Revenue Anomalies Detected")
                anoms = detect_anomalies(filtered_df, anomaly_metric, anomaly_std)
                if anoms.empty:
                    st.success(f"No statistical outliers detected in daily {anomaly_metric} aggregates at {anomaly_std} Std Dev.")
                else:
                    st.warning(f"Detected **{len(anoms)}** daily statistical outliers:")
                    for _, row in anoms.iterrows():
                        st.markdown(f"- **{row['date'].strftime('%d %b, %Y')}**: Daily aggregated {anomaly_metric} was **${row[anomaly_metric]:,.2f}** (Z-Score: **{row['z_score']:+.2f}**)")
                        
            st.markdown("---")
            
            # Health Score diagnostics table
            st.markdown("#### 🩺 Campaign Health Diagnostics")
            health_df = calculate_campaign_health_scores(filtered_df)
            if not health_df.empty:
                col_names = {
                    'campaign_name': 'Campaign Name', 'health_score': 'Health Score',
                    'status': 'Status', 'spend': 'Spend', 'roas': 'ROAS', 'explanation': 'Diagnostic Analysis'
                }
                st.dataframe(
                    health_df[list(col_names.keys())].rename(columns=col_names),
                    use_container_width=True,
                    column_config={
                        "Health Score": st.column_config.NumberColumn("Health Score (0-100)", format="%.1f"),
                        "Spend": st.column_config.NumberColumn("Spend", format="$%,.2f"),
                        "ROAS": st.column_config.NumberColumn("ROAS", format="%.2fx")
                    }
                )

        # ------------------ Tab 3: Action Console ------------------
        with tab_actions:
            st.markdown("### ⚙️ Executive Action Console")
            st.markdown("Prioritized operational roadmap based on campaign inefficiencies and high returns.")
            
            actions = get_action_items(filtered_df)
            opps = get_prioritized_opportunities(filtered_df)
            
            col_imm, col_opt, col_gro = st.columns(3)
            with col_imm:
                st.markdown("<h5 style='color:#ef4444;'>Immediate Actions</h5>", unsafe_allow_html=True)
                if not actions['immediate']:
                    st.markdown("<div style='font-size:0.85rem; color:#6c757d;'>No immediate actions triggered.</div>", unsafe_allow_html=True)
                for item in actions['immediate']:
                    st.markdown(f"""
                    <div style="border: 1px solid var(--border-color, #e9ecef); border-left: 4px solid #ef4444; border-radius: 8px; padding: 1rem; margin-bottom: 0.8rem; background-color:#ffffff;">
                        <div style="display:flex; justify-content:space-between; margin-bottom:0.25rem;">
                            <span style="font-size:0.75rem; text-transform:uppercase; color:#ef4444; font-weight:800;">{item['priority']}</span>
                            <span style="font-size:0.75rem; color:#6c757d;">Effort: <b>{item['effort']}</b></span>
                        </div>
                        <div style="font-weight:700; font-size:0.92rem; color:#212529; margin-bottom:0.4rem;">{item['title']}</div>
                        <div style="font-size:0.82rem; color:#495057; line-height:1.4; margin-bottom:0.4rem;">{item['impact']}</div>
                        <div style="font-size:0.8rem; color:#10b981;"><b>Expected ROI:</b> {item['roi']}x</div>
                    </div>
                    """, unsafe_allow_html=True)
                    
            with col_opt:
                st.markdown("<h5 style='color:#f59e0b;'>Optimization Actions</h5>", unsafe_allow_html=True)
                if not actions['optimization']:
                    st.markdown("<div style='font-size:0.85rem; color:#6c757d;'>No optimization actions triggered.</div>", unsafe_allow_html=True)
                for item in actions['optimization']:
                    st.markdown(f"""
                    <div style="border: 1px solid var(--border-color, #e9ecef); border-left: 4px solid #f59e0b; border-radius: 8px; padding: 1rem; margin-bottom: 0.8rem; background-color:#ffffff;">
                        <div style="display:flex; justify-content:space-between; margin-bottom:0.25rem;">
                            <span style="font-size:0.75rem; text-transform:uppercase; color:#f59e0b; font-weight:800;">{item['priority']}</span>
                            <span style="font-size:0.75rem; color:#6c757d;">Effort: <b>{item['effort']}</b></span>
                        </div>
                        <div style="font-weight:700; font-size:0.92rem; color:#212529; margin-bottom:0.4rem;">{item['title']}</div>
                        <div style="font-size:0.82rem; color:#495057; line-height:1.4; margin-bottom:0.4rem;">{item['impact']}</div>
                        <div style="font-size:0.8rem; color:#10b981;"><b>Expected ROI:</b> {item['roi']}x</div>
                    </div>
                    """, unsafe_allow_html=True)
                    
            with col_gro:
                st.markdown("<h5 style='color:#10b981;'>Growth Actions</h5>", unsafe_allow_html=True)
                if not actions['growth']:
                    st.markdown("<div style='font-size:0.85rem; color:#6c757d;'>No growth actions triggered.</div>", unsafe_allow_html=True)
                for item in actions['growth']:
                    st.markdown(f"""
                    <div style="border: 1px solid var(--border-color, #e9ecef); border-left: 4px solid #10b981; border-radius: 8px; padding: 1rem; margin-bottom: 0.8rem; background-color:#ffffff;">
                        <div style="display:flex; justify-content:space-between; margin-bottom:0.25rem;">
                            <span style="font-size:0.75rem; text-transform:uppercase; color:#10b981; font-weight:800;">{item['priority']}</span>
                            <span style="font-size:0.75rem; color:#6c757d;">Effort: <b>{item['effort']}</b></span>
                        </div>
                        <div style="font-weight:700; font-size:0.92rem; color:#212529; margin-bottom:0.4rem;">{item['title']}</div>
                        <div style="font-size:0.82rem; color:#495057; line-height:1.4; margin-bottom:0.4rem;">{item['impact']}</div>
                        <div style="font-size:0.8rem; color:#10b981;"><b>Expected ROI:</b> {item['roi']}x</div>
                    </div>
                    """, unsafe_allow_html=True)
                    
            st.markdown("---")
            
            # Interactive checklist simulator
            col_checklist, col_sim_score = st.columns([2.2, 0.8])
            selected_opps = []
            
            with col_checklist:
                st.markdown("#### ⚡ Prioritized Opportunity Execution Checklist")
                for idx, opp in enumerate(opps):
                    val_str = f"Est Revenue Gain: +${opp['revenue_gain']:,.2f}" if opp['revenue_gain'] > 0 else f"Est Cost Savings: ${opp['cost_savings']:,.2f}"
                    badge_color = "#10b981" if opp['revenue_gain'] > 0 else "#ef4444"
                    
                    st.markdown(f"""
                    <div style="background-color: var(--background-secondary, #f8f9fa); border: 1px solid var(--border-color, #e9ecef); border-radius: 8px; padding: 0.8rem; margin-bottom: 0.5rem; display: flex; flex-direction:column; gap:0.25rem;">
                        <div style="display:flex; justify-content:space-between; align-items:center;">
                            <span style="font-weight: 700; color: #2a5298; font-size:0.95rem;">{opp['title']}</span>
                            <span style="background-color:{badge_color}; color:white; font-size:0.75rem; font-weight:800; padding:0.15rem 0.4rem; border-radius:4px;">{opp['category']}</span>
                        </div>
                        <div style="font-size:0.85rem; color:var(--text-color, #495057);">{opp['action']}</div>
                        <div style="display:flex; justify-content:space-between; align-items:center; font-size:0.8rem; color:var(--text-muted, #6c757d); margin-top:0.25rem; font-weight:600;">
                            <span>{val_str}</span>
                            <span>Confidence: {opp['confidence']}%</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    checked = st.checkbox(f"Execute Scenario: {opp['title']}", key=f"ins_opp_check_{idx}")
                    if checked:
                        selected_opps.append(opp)
                        
            with col_sim_score:
                st.markdown("##### 🔮 Dynamic MES Simulation")
                base_mes = calculate_marketing_efficiency_score(filtered_df, rev_growth_pct)['score']
                
                # Mock simulation math
                sim_df = filtered_df.copy()
                total_added_rev = 0.0
                total_saved_cost = 0.0
                for opp in selected_opps:
                    total_added_rev += opp['revenue_gain']
                    total_saved_cost += opp['cost_savings']
                    
                sim_metrics = calculate_metrics(sim_df)
                sim_spend = max(1.0, sim_metrics['total_spend'] - total_saved_cost + (total_added_rev / 3.0))
                sim_revenue = sim_metrics['total_revenue'] + total_added_rev - (total_saved_cost * 0.2)
                sim_conversions = sim_metrics['total_conversions'] + (total_added_rev / sim_metrics['cpa'] if sim_metrics['cpa'] > 0 else 0)
                sim_cvr = (sim_conversions / (sim_metrics['total_clicks'] if sim_metrics['total_clicks'] > 0 else 1)) * 100.0
                sim_roas = sim_revenue / sim_spend
                sim_cpa = sim_spend / sim_conversions if sim_conversions > 0 else sim_metrics['cpa']
                
                roas_score = min(100.0, (sim_roas / 4.0) * 100.0) if sim_roas > 0 else 0.0
                cpa_score = min(100.0, max(0.0, max(0.0, 100.0 - ((sim_cpa - 15.0) / (120.0 - 15.0) * 100.0))))
                ctr_score = min(100.0, (sim_metrics['ctr'] / 3.0) * 100.0)
                cvr_score = min(100.0, (sim_cvr / 3.5) * 100.0)
                
                sim_rev_growth = rev_growth_pct + ((total_added_rev / sim_metrics['total_revenue'] * 100.0) if sim_metrics['total_revenue'] > 0 else 0)
                growth_score = max(0.0, min(100.0, 70.0 + (sim_rev_growth * 2.0)))
                
                sim_weighted_score = (roas_score * 0.30) + (cpa_score * 0.15) + (ctr_score * 0.15) + (cvr_score * 0.20) + (growth_score * 0.20)
                sim_mes = round(max(0.0, min(100.0, sim_weighted_score)), 1)
                
                st.metric(label="Simulated MES", value=f"{sim_mes}", delta=f"{sim_mes - base_mes:+.1f} pts")
                st.markdown(f"""
                <div style="background-color: var(--background-secondary, #f8f9fa); border: 1px solid var(--border-color, #e9ecef); border-radius: 8px; padding: 0.75rem; font-size: 0.8rem; margin-top: 1rem;">
                    📈 <b>Projection:</b> Executing <b>{len(selected_opps)}</b> selected improvements shifts portfolio rating to <b>{sim_mes}</b>.
                </div>
                """, unsafe_allow_html=True)

        # ------------------ Tab 4: Reports Export ------------------
        with tab_export:
            st.markdown("### 📥 Executive Report Export Console")
            st.markdown("Compile and download professional, formatted PDF or Word intelligence briefs.")
            
            # Ensure reports folder exists
            reports_dir = os.path.abspath(os.path.join(".", "reports"))
            if not os.path.exists(reports_dir):
                os.makedirs(reports_dir)
                
            pdf_path = os.path.join(reports_dir, "executive_marketing_intelligence_brief.pdf")
            docx_path = os.path.join(reports_dir, "executive_marketing_intelligence_brief.docx")
            
            col_pdf_down, col_docx_down = st.columns(2)
            
            with col_pdf_down:
                st.markdown("##### 📕 PDF Executive Briefing")
                st.markdown("Generates a detailed 11-section formal briefing layout including cover page, platform comparisons, health diagnostics, and budgets shift checklists.")
                
                if st.button("⚡ Compile PDF Report", key="compile_pdf_btn", use_container_width=True):
                    with st.spinner("Compiling PDF brief..."):
                        try:
                            generate_pdf_report(filtered_df, pdf_path)
                            st.success("PDF Compiled successfully!")
                        except Exception as e:
                            st.error(f"Error generating PDF: {str(e)}")
                            
                if os.path.exists(pdf_path):
                    with open(pdf_path, "rb") as f:
                        st.download_button(
                            label="📥 Download Executive Briefing (PDF)",
                            data=f.read(),
                            file_name="executive_marketing_intelligence_brief.pdf",
                            mime="application/pdf",
                            use_container_width=True,
                            key="download_pdf_btn"
                        )
                        
            with col_docx_down:
                st.markdown("##### 📘 Word Document Briefing")
                st.markdown("Generates an editable Microsoft Word (.docx) document formatted with styled heading systems and performance tables.")
                
                if st.button("⚡ Compile Word Brief", key="compile_docx_btn", use_container_width=True):
                    with st.spinner("Compiling Word document..."):
                        try:
                            generate_docx_report(filtered_df, docx_path)
                            st.success("Word Document Compiled successfully!")
                        except Exception as e:
                            st.error(f"Error generating DOCX: {str(e)}")
                            
                if os.path.exists(docx_path):
                    with open(docx_path, "rb") as f:
                        st.download_button(
                            label="📥 Download Executive Briefing (DOCX)",
                            data=f.read(),
                            file_name="executive_marketing_intelligence_brief.docx",
                            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                            use_container_width=True,
                            key="download_docx_btn"
                        )
                        
            st.markdown("---")
            
            # Simple direct table PDF export
            st.markdown("##### 📋 Quick Segment PDF Data Exporter")
            st.markdown("Export the current filtered segment summary table straight to a clean tabular PDF.")
            
            export_target = st.selectbox("Select Table to Export:", ["Campaign Rankings", "Platform Breakdown", "Country Breakdown"])
            
            if export_target == "Campaign Rankings":
                rankings = get_campaign_rankings(filtered_df)
                raw_table_df = rankings['all'].copy()
            elif export_target == "Platform Breakdown":
                platforms = get_platform_analysis(filtered_df)
                raw_table_df = platforms['data'].copy()
            else:
                countries = get_geographic_analysis(filtered_df)
                raw_table_df = countries['data'].copy()
                
            if not raw_table_df.empty:
                st.dataframe(raw_table_df.head(10), use_container_width=True)
                
                pdf_bytes = export_df_to_pdf(raw_table_df, f"Marketing Intelligence: {export_target}")
                st.download_button(
                    label=f"📥 Download {export_target} (PDF)",
                    data=pdf_bytes,
                    file_name=f"{export_target.lower().replace(' ', '_')}_export.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                    key="quick_pdf_export_btn"
                )
