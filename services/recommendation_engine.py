import pandas as pd
import numpy as np
import datetime
from utils.calculations import calculate_metrics
from services.analytics_engine import (
    get_campaign_rankings, 
    get_platform_analysis, 
    get_geographic_analysis,
    get_campaign_type_analysis,
    get_funnel_metrics
)
from services.health_score_engine import calculate_campaign_health_scores, get_performance_alerts

def get_whats_working(df: pd.DataFrame) -> list[dict]:
    """
    Identifies high-performing elements in campaigns, platforms, and geographies.
    """
    working_items = []
    if df.empty:
        return working_items
        
    camp_rankings = get_campaign_rankings(df)
    plat_analysis = get_platform_analysis(df)
    geo_analysis = get_geographic_analysis(df)
    overall_metrics = calculate_metrics(df)
    
    # 1. Best Campaign (by Revenue)
    all_camps = camp_rankings['all']
    if not all_camps.empty:
        best_rev_camp = all_camps.iloc[0]
        working_items.append({
            'label': 'Best Campaign',
            'value': best_rev_camp['campaign_name'],
            'metric_label': 'Revenue',
            'metric_value': f"${best_rev_camp['revenue']:,.2f}",
            'explanation': f"Generated **${best_rev_camp['revenue']:,.2f}** (ROAS of **{best_rev_camp['roas']:.2f}x**), driving a massive share of overall revenue."
        })
        
    # 2. Best Platform (by ROAS)
    best_platform = plat_analysis['best_platform']
    plat_df = plat_analysis['data']
    if best_platform != 'N/A' and not plat_df.empty:
        best_plat_row = plat_df[plat_df['platform'] == best_platform].iloc[0]
        working_items.append({
            'label': 'Best Platform',
            'value': best_platform,
            'metric_label': 'ROAS',
            'metric_value': f"{best_plat_row['roas']:.2f}x",
            'explanation': f"Achieved the highest Return on Ad Spend of **{best_plat_row['roas']:.2f}x**, outperforming the account average by **{((best_plat_row['roas'] - overall_metrics['roas']) / (overall_metrics['roas'] if overall_metrics['roas'] > 0 else 1) * 100.0):.1f}%**."
        })
        
    # 3. Best Country (by Revenue)
    top_country = geo_analysis['top_country']
    geo_df = geo_analysis['data']
    if top_country != 'N/A' and not geo_df.empty:
        best_geo_row = geo_df[geo_df['country'] == top_country].iloc[0]
        working_items.append({
            'label': 'Best Country',
            'value': top_country,
            'metric_label': 'Revenue',
            'metric_value': f"${best_geo_row['revenue']:,.2f}",
            'explanation': f"The largest geographical contributor, returning **${best_geo_row['revenue']:,.2f}** with an efficient ROAS of **{best_geo_row['roas']:.2f}x**."
        })
        
    # 4. Highest ROAS Campaign (Min spend $50)
    high_roas_camps = all_camps[all_camps['spend'] >= 50.0]
    if not high_roas_camps.empty:
        highest_roas_camp = high_roas_camps.sort_values(by='roas', ascending=False).iloc[0]
        working_items.append({
            'label': 'Highest ROAS Campaign',
            'value': highest_roas_camp['campaign_name'],
            'metric_label': 'ROAS',
            'metric_value': f"{highest_roas_camp['roas']:.2f}x",
            'explanation': f"Achieved an exceptional return multiplier of **{highest_roas_camp['roas']:.2f}x** on a spend of **${highest_roas_camp['spend']:,.2f}**."
        })
        
    # 5. Highest Conversion Rate Campaign (Min 30 clicks)
    high_click_camps = all_camps[all_camps['clicks'] >= 30]
    if not high_click_camps.empty:
        highest_cvr_camp = high_click_camps.sort_values(by='conversion_rate', ascending=False).iloc[0]
        working_items.append({
            'label': 'Highest Conversion Rate',
            'value': highest_cvr_camp['campaign_name'],
            'metric_label': 'Conv. Rate',
            'metric_value': f"{highest_cvr_camp['conversion_rate']:.2f}%",
            'explanation': f"Successfully converted **{highest_cvr_camp['conversion_rate']:.2f}%** of all incoming clicks into target acquisitions."
        })
        
    # 6. Lowest CPA Campaign (Min 5 conversions)
    high_conv_camps = all_camps[all_camps['conversions'] >= 5]
    if not high_conv_camps.empty:
        lowest_cpa_camp = high_conv_camps.sort_values(by='cpa', ascending=True).iloc[0]
        working_items.append({
            'label': 'Lowest Cost Per Acquisition',
            'value': lowest_cpa_camp['campaign_name'],
            'metric_label': 'CPA',
            'metric_value': f"${lowest_cpa_camp['cpa']:.2f}",
            'explanation': f"Acquired customers most economically, costing just **${lowest_cpa_camp['cpa']:.2f}** per completed conversion."
        })
        
    return working_items

def get_whats_not_working(df: pd.DataFrame) -> list[dict]:
    """
    Identifies low-performing, risk-prone campaigns and platforms.
    """
    not_working_items = []
    if df.empty:
        return not_working_items
        
    camp_rankings = get_campaign_rankings(df)
    overall_metrics = calculate_metrics(df)
    all_camps = camp_rankings['all']
    
    if all_camps.empty:
        return not_working_items
        
    # 1. Lowest ROAS Campaign (Min spend $50)
    low_roas_candidates = all_camps[all_camps['spend'] >= 50.0]
    if not low_roas_candidates.empty:
        worst_roas_camp = low_roas_candidates.sort_values(by='roas', ascending=True).iloc[0]
        if worst_roas_camp['roas'] < 1.0:
            not_working_items.append({
                'label': 'Lowest ROAS (Budget Drainer)',
                'value': worst_roas_camp['campaign_name'],
                'metric_label': 'ROAS',
                'metric_value': f"{worst_roas_camp['roas']:.2f}x",
                'severity': 'Critical',
                'explanation': f"This campaign is losing capital: spending **${worst_roas_camp['spend']:,.2f}** and generating only **${worst_roas_camp['revenue']:,.2f}** (ROAS of **{worst_roas_camp['roas']:.2f}x**)."
            })
            
    # 2. Highest CPA Campaign (Min 2 conversions or spend > 50 with 0 conversions)
    cpa_camps = all_camps[(all_camps['conversions'] > 0) & (all_camps['spend'] >= 50.0)]
    if not cpa_camps.empty:
        highest_cpa_camp = cpa_camps.sort_values(by='cpa', ascending=False).iloc[0]
        not_working_items.append({
            'label': 'Highest CPA Outlier',
            'value': highest_cpa_camp['campaign_name'],
            'metric_label': 'CPA',
            'metric_value': f"${highest_cpa_camp['cpa']:.2f}",
            'severity': 'High',
            'explanation': f"Customer acquisition cost is inflated at **${highest_cpa_camp['cpa']:.2f}**, significantly higher than the account average of **${overall_metrics['cpa']:.2f}**."
        })
        
    # 3. Poor Conversion Rate (Min 50 clicks)
    cvr_candidates = all_camps[all_camps['clicks'] >= 50]
    if not cvr_candidates.empty:
        worst_cvr_camp = cvr_candidates.sort_values(by='conversion_rate', ascending=True).iloc[0]
        if worst_cvr_camp['conversion_rate'] < 0.8:
            not_working_items.append({
                'label': 'Low Conversion Efficiency',
                'value': worst_cvr_camp['campaign_name'],
                'metric_label': 'Conv. Rate',
                'metric_value': f"{worst_cvr_camp['conversion_rate']:.2f}%",
                'severity': 'Medium',
                'explanation': f"Driving high inbound traffic (**{worst_cvr_camp['clicks']:,}** clicks) but failing to convert users, suggesting landing page friction or targeting mismatch."
            })
            
    # 4. High Spend / Low Return (Spend > 8% of total spend, ROAS < 1.2x)
    total_spend = overall_metrics['total_spend']
    if total_spend > 0:
        high_spend_candidates = all_camps[all_camps['spend'] >= (total_spend * 0.08)]
        inefficient_high_spend = high_spend_candidates[high_spend_candidates['roas'] < 1.2]
        if not inefficient_high_spend.empty:
            worst_high_spend = inefficient_high_spend.sort_values(by='roas', ascending=True).iloc[0]
            not_working_items.append({
                'label': 'High Investment / Low Return',
                'value': worst_high_spend['campaign_name'],
                'metric_label': 'Spend Share',
                'metric_value': f"{((worst_high_spend['spend']/total_spend)*100.0):.1f}%",
                'severity': 'High',
                'explanation': f"Consumed **${worst_high_spend['spend']:,.2f}** (**{((worst_high_spend['spend']/total_spend)*100.0):.1f}%** of total budget) but returned an inefficient ROAS of **{worst_high_spend['roas']:.2f}x**."
            })
            
    if not not_working_items:
        not_working_items.append({
            'label': 'Portfolio Status',
            'value': 'All Active Campaigns',
            'metric_label': 'Risk Level',
            'metric_value': 'Nominal',
            'severity': 'Low',
            'explanation': "All active campaigns are currently operating within acceptable ROAS and cost limits. No critical budget drainers detected."
        })
        
    return not_working_items

def generate_executive_ai_summary(df: pd.DataFrame) -> str:
    """
    Generates a high-level senior consultant-style summary of campaign performance.
    """
    if df.empty:
        return "No campaign data is currently loaded. Please upload a marketing dataset to generate an executive AI summary."
        
    metrics = calculate_metrics(df)
    plat_analysis = get_platform_analysis(df)
    camp_rankings = get_campaign_rankings(df)
    
    total_rev = metrics['total_revenue']
    total_spend = metrics['total_spend']
    overall_roas = metrics['roas']
    conversions = metrics['total_conversions']
    
    best_platform = plat_analysis['best_platform']
    best_plat_df = plat_analysis['data']
    
    best_plat_share = 0.0
    best_plat_roas = 0.0
    if not best_plat_df.empty and best_platform != 'N/A':
        plat_row = best_plat_df[best_plat_df['platform'] == best_platform].iloc[0]
        best_plat_share = (plat_row['revenue'] / total_rev * 100.0) if total_rev > 0 else 0.0
        best_plat_roas = plat_row['roas']
        
    all_camps = camp_rankings['all']
    scale_count = 0
    if not all_camps.empty:
        scale_candidates = all_camps[(all_camps['spend'] >= 50) & (all_camps['roas'] > max(3.0, overall_roas * 1.2))]
        scale_count = len(scale_candidates)
        
    summary = (
        f"Marketing campaigns generated **${total_rev:,.2f}** in revenue on an advertising investment of **${total_spend:,.2f}**, "
        f"resulting in a portfolio-wide Return on Ad Spend (ROAS) of **{overall_roas:.2f}x** across **{conversions:,}** total conversions. "
    )
    
    if best_platform != 'N/A' and best_plat_share > 0:
        summary += (
            f"**{best_platform}** emerged as the strongest marketing channel, single-handedly contributing **{best_plat_share:.1f}%** "
            f"of total gross revenue with a stellar channel ROAS of **{best_plat_roas:.2f}x**. "
        )
        
    if scale_count > 0:
        summary += (
            f"An analysis of individual campaign structures reveals **{scale_count} key campaign(s)** significantly outperforming the account's average ROAS, "
            f"presenting immediate scaling opportunities to capture highly efficient marginal returns."
        )
    else:
        summary += (
            "Individual campaigns are performing closely to average limits. We recommend optimizing creative messaging and demographic "
            "targeting to establish new high-performing scaling targets."
        )
        
    return summary

def generate_detailed_briefing(df: pd.DataFrame) -> dict:
    """
    Generates a structured, senior consultant-style executive briefing of campaign performance.
    """
    metrics = calculate_metrics(df)
    whats_working = get_whats_working(df)
    whats_not_working = get_whats_not_working(df)
    opportunities = scan_opportunities(df)
    recs = get_budget_recommendations(df)
    impact = get_business_impact_metrics(df)
    
    overview = (
        f"The campaign portfolio generated a total gross revenue of **${metrics['total_revenue']:,.2f}** "
        f"against an ad budget expenditure of **${metrics['total_spend']:,.2f}**, representing an account-wide Return on Ad Spend "
        f"of **{metrics['roas']:.2f}x** across **{metrics['total_conversions']:,}** conversions. "
        f"The average conversion cost (CPA) stands at **${metrics['cpa']:.2f}**, while ad clicks maintained an average "
        f"cost (CPC) of **${metrics['cpc']:.2f}** and click-through rate (CTR) of **{metrics['ctr']:.2f}%**."
    )
    
    wins = []
    for item in whats_working[:3]:
        wins.append(f"**{item['label']} ({item['value']})**: {item['explanation']}")
    if not wins:
        wins.append("No specific high-performing outliers detected; ad returns are uniformly distributed.")
        
    risks = []
    for item in whats_not_working[:3]:
        risks.append(f"**{item['label']} ({item['value']})**: {item['explanation']}")
    if not risks:
        risks.append("No active campaign currently poses significant risk or budget waste.")
        
    opps = []
    for opp in opportunities[:3]:
        opps.append(f"**{opp['title']} ({opp['campaign']})**: {opp['explanation']} -> *Recommended Action: {opp['action']}*")
    if not opps:
        opps.append("Identify new target audience demographics to establish ad testing slots.")
        
    actions = []
    for rec in recs[:4]:
        actions.append(f"**{rec['action']} on '{rec['campaign']}'**: {rec['reason']} -> *Expected Impact: {rec['impact']}*")
    if not actions:
        actions.append("Optimize keyword bid structures to align with target margins.")
        
    return {
        'overview': overview,
        'wins': wins,
        'risks': risks,
        'opportunities': opps,
        'actions': actions,
        'impact': impact
    }

def calculate_marketing_efficiency_score(df: pd.DataFrame, revenue_growth_pct: float = 0.0) -> dict:
    """
    Generates an overall Marketing Efficiency Score (MES) from 0 to 100.
    Factors:
    - ROAS (30% weight) - Target: 4.0x
    - CPA (15% weight) - Target: < $30.00
    - CTR (15% weight) - Target: 3.0%
    - Conversion Rate (20% weight) - Target: 3.5%
    - Revenue Growth (20% weight) - Target: +15.0% PoP growth
    """
    if df.empty:
        return {
            'score': 0.0,
            'rating': 'Needs Attention',
            'color': '#dc3545',
            'explanation': 'No active data detected. Load a dataset to compute marketing efficiency.',
            'breakdown': {'roas': 0.0, 'cpa': 0.0, 'ctr': 0.0, 'cvr': 0.0, 'growth': 0.0}
        }
        
    metrics = calculate_metrics(df)
    roas = metrics['roas']
    cpa = metrics['cpa']
    ctr = metrics['ctr']
    cvr = metrics['conversion_rate']
    
    roas_score = min(100.0, (roas / 4.0) * 100.0) if roas > 0 else 0.0
    
    if cpa == 0:
        cpa_score = 100.0
    else:
        cpa_score = max(0.0, 100.0 - ((cpa - 15.0) / (120.0 - 15.0) * 100.0))
        cpa_score = min(100.0, max(0.0, cpa_score))
        
    ctr_score = min(100.0, (ctr / 3.0) * 100.0) if ctr > 0 else 0.0
    cvr_score = min(100.0, (cvr / 3.5) * 100.0) if cvr > 0 else 0.0
    growth_score = max(0.0, min(100.0, 70.0 + (revenue_growth_pct * 2.0)))
    
    weighted_score = (
        (roas_score * 0.30) +
        (cpa_score * 0.15) +
        (ctr_score * 0.15) +
        (cvr_score * 0.20) +
        (growth_score * 0.20)
    )
    
    score = round(max(0.0, min(100.0, weighted_score)), 1)
    
    if score >= 90.0:
        rating = "Elite"
        color = "#10b981"
        explanation = "Outstanding efficiency. Your ad programs operate at institutional maturity, returning high capital yields with minimal friction."
    elif score >= 80.0:
        rating = "Excellent"
        color = "#14b8a6"
        explanation = "Strong capital return and healthy conversion metrics. Optimization opportunities exist in minor bid tuning and localized ad copies."
    elif score >= 70.0:
        rating = "Strong"
        color = "#3b82f6"
        explanation = "Solid overall performance, but limited by CPA inflation or moderate conversion drop-offs. Address high-cost campaign ad groups."
    elif score >= 60.0:
        rating = "Average"
        color = "#f59e0b"
        explanation = "Average returns. High ad spend is hitting saturation limits or underperforming channels are dragging down the portfolio ROAS."
    else:
        rating = "Needs Attention"
        color = "#ef4444"
        explanation = "Immediate action required. High budget leaks, sub-optimal ROAS, and inflated customer acquisition costs are draining ad budgets."
        
    return {
        'score': score,
        'rating': rating,
        'color': color,
        'explanation': explanation,
        'breakdown': {
            'roas': round(roas_score, 1),
            'cpa': round(cpa_score, 1),
            'ctr': round(ctr_score, 1),
            'cvr': round(cvr_score, 1),
            'growth': round(growth_score, 1)
        }
    }

def run_what_if_simulation(df: pd.DataFrame, budget_adj: float, cvr_adj: float, cpa_adj: float, roas_adj: float, platform_filter: str = "All") -> dict:
    """
    Simulates the performance outcomes based on user-adjusted factors.
    """
    if df.empty:
        return {}
        
    if platform_filter != "All":
        sim_df = df[df['platform'] == platform_filter]
    else:
        sim_df = df
        
    metrics = calculate_metrics(sim_df)
    
    curr_spend = metrics['total_spend']
    curr_revenue = metrics['total_revenue']
    curr_conversions = metrics['total_conversions']
    curr_roas = metrics['roas']
    curr_cvr = metrics['conversion_rate']
    curr_cpa = metrics['cpa']
    curr_cpc = metrics['cpc']
    
    roas_decay = 1.0
    if budget_adj > 0:
        roas_decay = 1.0 - (0.08 * (budget_adj / 100.0))
        
    sim_spend = curr_spend * (1 + budget_adj / 100.0)
    sim_roas = curr_roas * (1 + roas_adj / 100.0) * roas_decay
    sim_revenue = sim_spend * sim_roas
    
    sim_cvr = curr_cvr * (1 + cvr_adj / 100.0)
    
    curr_clicks = metrics['total_clicks']
    sim_clicks = (sim_spend / curr_cpc) if curr_cpc > 0 else curr_clicks
    
    sim_conversions = sim_clicks * (sim_cvr / 100.0)
    
    if cpa_adj != 0.0:
        sim_cpa = curr_cpa * (1 + cpa_adj / 100.0)
        if sim_cpa > 0:
            sim_conversions = sim_spend / sim_cpa
    else:
        sim_cpa = (sim_spend / sim_conversions) if sim_conversions > 0 else curr_cpa
        
    platform_name = "the entire campaign portfolio" if platform_filter == "All" else f"the **{platform_filter}** channel"
    
    statements = []
    if budget_adj != 0:
        direction = "increasing" if budget_adj > 0 else "reducing"
        statements.append(f"{direction} {platform_name} budget by **{abs(budget_adj)}%**")
    if roas_adj != 0:
        statements.append(f"optimizing creative messaging to boost ROAS by **{roas_adj}%**")
    if cvr_adj != 0:
        statements.append(f"tuning landing page pathways to increase CVR by **{cvr_adj}%**")
    if cpa_adj != 0:
        statements.append(f"excluding wasteful keywords to lower CPA by **{abs(cpa_adj)}%**")
        
    if not statements:
        narrative = "No scenario inputs modified. The figures match your current campaign benchmark parameters."
    else:
        action_str = ", ".join(statements)
        revenue_diff = sim_revenue - curr_revenue
        rev_dir = "increase" if revenue_diff >= 0 else "decrease"
        
        narrative = (
            f"If you execute the simulated actions: **{action_str}**; "
            f"projected ad spend will adjust to **${sim_spend:,.2f}**, and portfolio revenue is estimated to "
            f"**{rev_dir}** by **${abs(revenue_diff):,.2f}** (achieving **${sim_revenue:,.2f}** total at a **{sim_roas:.2f}x** ROAS)."
        )
        
    return {
        'current': {
            'spend': curr_spend,
            'revenue': curr_revenue,
            'conversions': curr_conversions,
            'roas': curr_roas,
            'cvr': curr_cvr,
            'cpa': curr_cpa
        },
        'simulated': {
            'spend': sim_spend,
            'revenue': sim_revenue,
            'conversions': sim_conversions,
            'roas': sim_roas,
            'cvr': sim_cvr,
            'cpa': sim_cpa
        },
        'narrative': narrative
    }

def get_prioritized_opportunities(df: pd.DataFrame) -> list[dict]:
    """
    Ranks marketing optimization opportunities by economic value.
    """
    opportunities = []
    if df.empty:
        return opportunities
        
    camps_df = calculate_campaign_health_scores(df)
    plat_analysis = get_platform_analysis(df)
    
    high_perf = camps_df[camps_df['health_score'] >= 75.0]
    for _, r in high_perf.iterrows():
        scaling_budget = r['spend'] * 0.30
        potential_rev_gain = scaling_budget * r['roas']
        confidence = min(95.0, 60.0 + (r['conversions'] * 0.5))
        
        opportunities.append({
            'title': f"Scale High-Yield Asset: {r['campaign_name']}",
            'campaign': r['campaign_name'],
            'revenue_gain': potential_rev_gain,
            'cost_savings': 0.0,
            'confidence': round(confidence),
            'action': f"Expand ad budget limit on {r['campaign_name']} by 30% (+${scaling_budget:.2f}) to scale conversion volume at a target {r['roas']:.2f}x ROAS."
        })
        
    low_perf = camps_df[camps_df['health_score'] < 50.0]
    for _, r in low_perf.iterrows():
        cost_savings = r['spend']
        confidence = min(90.0, 70.0 + (r['spend'] * 0.05))
        
        opportunities.append({
            'title': f"Mitigate Budget Bleed: {r['campaign_name']}",
            'campaign': r['campaign_name'],
            'revenue_gain': 0.0,
            'cost_savings': cost_savings,
            'confidence': round(confidence),
            'action': f"Immediately pause or restrict bids on {r['campaign_name']} to arrest a sub-optimal {r['roas']:.2f}x ROAS cash leak."
        })
        
    plat_df = plat_analysis['data']
    if len(plat_df) > 1:
        best_p = plat_analysis['best_platform']
        worst_p = plat_analysis['worst_platform']
        best_row = plat_df[plat_df['platform'] == best_p].iloc[0]
        worst_row = plat_df[plat_df['platform'] == worst_p].iloc[0]
        
        reallocation_spend = worst_row['spend'] * 0.15
        potential_rev_gain = reallocation_spend * (best_row['roas'] - worst_row['roas'])
        
        opportunities.append({
            'title': f"Shift Placements: {worst_p} → {best_p}",
            'campaign': f"Platform: {worst_p}",
            'revenue_gain': max(0.0, potential_rev_gain),
            'cost_savings': 0.0,
            'confidence': 80,
            'action': f"Redirect 15% of budget allocation from underperforming {worst_p} placements to high-yielding {best_p} placement ad groups."
        })
        
    final_opps = []
    for opp in opportunities:
        total_val = opp['revenue_gain'] + opp['cost_savings']
        if total_val >= 1000.0:
            opp['category'] = 'High Impact'
        elif total_val >= 250.0:
            opp['category'] = 'Medium Impact'
        else:
            opp['category'] = 'Low Impact'
        final_opps.append(opp)
        
    final_opps = sorted(final_opps, key=lambda x: (x['revenue_gain'] + x['cost_savings']), reverse=True)
    return final_opps

def get_action_items(df: pd.DataFrame) -> dict:
    """
    Compiles operational action items with priorities and efforts.
    """
    actions = {
        'immediate': [],
        'optimization': [],
        'growth': []
    }
    if df.empty:
        return actions
        
    camps_df = calculate_campaign_health_scores(df)
    
    critical_camps = camps_df[camps_df['health_score'] < 45.0]
    for _, r in critical_camps.iterrows():
        actions['immediate'].append({
            'title': f"Pause Campaign: {r['campaign_name']}",
            'priority': "Critical",
            'roi': 0.0,
            'impact': f"Stop wasted spend of **${r['spend']:,.2f}** immediately.",
            'effort': "Low"
        })
        
    if not actions['immediate']:
        actions['immediate'].append({
            'title': "Audit Conversion Tags",
            'priority': "High",
            'roi': 1.0,
            'impact': "Ensure tag configurations are reporting lead events accurately across mobile landing pages.",
            'effort': "Low"
        })
        
    avg_camps = camps_df[(camps_df['health_score'] >= 45.0) & (camps_df['health_score'] < 70.0)]
    for _, r in avg_camps.head(2).iterrows():
        actions['optimization'].append({
            'title': f"Optimize Ad Bids: {r['campaign_name']}",
            'priority': "Medium",
            'roi': round(r['roas'] * 1.1, 1),
            'impact': f"Tune CPC targets downward to align campaign CPA back to account target margins.",
            'effort': "Medium"
        })
        
    if not actions['optimization']:
        actions['optimization'].append({
            'title': "Optimize Top Mobile Landing Page Layouts",
            'priority': "Medium",
            'roi': 2.5,
            'impact': "Improve click-to-lead landing page layout to combat conversion drop-off rates.",
            'effort': "High"
        })
        
    growth_camps = camps_df[camps_df['health_score'] >= 70.0]
    for _, r in growth_camps.head(2).iterrows():
        actions['growth'].append({
            'title': f"Scale Budget limits: {r['campaign_name']}",
            'priority': "High",
            'roi': round(r['roas'], 1),
            'impact': f"Expand campaign daily budget limits to capture unspent high-efficiency impressions.",
            'effort': "Low"
        })
        
    if not actions['growth']:
        actions['growth'].append({
            'title': "Initiate Regional Demographic Scaling",
            'priority': "High",
            'roi': 3.0,
            'impact': "Expand geographic target bids in top-performing countries.",
            'effort': "Medium"
        })
        
    return actions

def scan_opportunities(df: pd.DataFrame) -> list[dict]:
    """
    Identifies optimization and growth opportunities (used in AI insights tab).
    """
    opportunities = []
    if df.empty:
        return opportunities
        
    camp_rankings = get_campaign_rankings(df)
    plat_analysis = get_platform_analysis(df)
    overall_metrics = calculate_metrics(df)
    all_camps = camp_rankings['all']
    
    if all_camps.empty:
        return opportunities
        
    median_spend = all_camps['spend'].median()
    high_roas_low_spend = all_camps[(all_camps['roas'] >= max(3.0, overall_metrics['roas'] * 1.3)) & (all_camps['spend'] < median_spend) & (all_camps['spend'] >= 30.0)]
    if not high_roas_low_spend.empty:
        target = high_roas_low_spend.sort_values(by='roas', ascending=False).iloc[0]
        opportunities.append({
            'type': 'scale',
            'title': 'High-Yield Scaling Target',
            'campaign': target['campaign_name'],
            'impact': 'High Revenue Uplift',
            'explanation': f"**{target['campaign_name']}** achieves an outstanding ROAS of **{target['roas']:.2f}x** but operates on a tiny budget of **${target['spend']:,.2f}**.",
            'action': "Increase daily budget cap by **25-40%** to capture additional highly efficient conversions."
        })
        
    high_ctr_camps = all_camps[(all_camps['ctr'] >= 3.5) & (all_camps['conversion_rate'] >= 2.0) & (all_camps['spend'] < median_spend)]
    if not high_ctr_camps.empty:
        target = high_ctr_camps.sort_values(by='ctr', ascending=False).iloc[0]
        opportunities.append({
            'type': 'growth',
            'title': 'High Engagement Growth Slot',
            'campaign': target['campaign_name'],
            'impact': 'Traffic Acceleration',
            'explanation': f"Ad creative resonance is exceptionally high (CTR: **{target['ctr']:.2f}%**, CVR: **{target['conversion_rate']:.2f}%**).",
            'action': "Expand audience target parameters and increase daily bids to accelerate traffic volume."
        })
        
    plat_df = plat_analysis['data']
    total_spend = overall_metrics['total_spend']
    if not plat_df.empty and total_spend > 0:
        plat_df['spend_share'] = (plat_df['spend'] / total_spend)
        underutilized_plats = plat_df[(plat_df['roas'] >= overall_metrics['roas'] * 1.1) & (plat_df['spend_share'] < 0.20)]
        if not underutilized_plats.empty:
            target_plat = underutilized_plats.sort_values(by='roas', ascending=False).iloc[0]
            opportunities.append({
                'type': 'underutilized',
                'title': 'Underutilized Platform Potential',
                'campaign': f"Platform: {target_plat['platform']}",
                'impact': 'Efficiency Optimization',
                'explanation': f"**{target_plat['platform']}** drives a high ROAS of **{target_plat['roas']:.2f}x** but only represents **{(target_plat['spend_share']*100.0):.1f}%** of total ad spend.",
                'action': "Shift **10-15%** of underperforming budget from low-yield platforms to this channel."
            })
            
    geo = get_geographic_analysis(df)
    geo_df = geo['data']
    if not geo_df.empty:
        geo_df['revenue_share'] = (geo_df['revenue'] / overall_metrics['total_revenue'] * 100.0) if overall_metrics['total_revenue'] > 0 else 0.0
        best_geo_roas = geo_df[geo_df['roas'] >= overall_metrics['roas'] * 1.25]
        if not best_geo_roas.empty:
            target_geo = best_geo_roas.sort_values(by='roas', ascending=False).iloc[0]
            opportunities.append({
                'type': 'segment',
                'title': 'High-Converting Regional Hub',
                'campaign': f"Country: {target_geo['country']}",
                'impact': 'Localized Scaling Boost',
                'explanation': f"Targeting in **{target_geo['country']}** yields an impressive ROAS of **{target_geo['roas']:.2f}x** (accounting for **{target_geo['revenue_share']:.1f}%** of revenue).",
                'action': "Launch tailored regional promotions and custom localized campaign variants in this country."
            })
            
    if not opportunities:
        opportunities.append({
            'type': 'general',
            'title': 'Creative Split-Testing',
            'campaign': 'All Active Campaigns',
            'impact': 'Incremental ROAS Gain',
            'explanation': "Core campaign indicators are stable. No massive margin discrepancies detected.",
            'action': "Initiate creative split-testing (A/B testing) on primary ad creatives to discover new breakout scaling targets."
        })
        
    return opportunities

def get_budget_recommendations(df: pd.DataFrame) -> list[dict]:
    """
    Generates strategic budget actions: Increase, Reduce, Pause.
    """
    recommendations = []
    if df.empty:
        return recommendations
        
    scores_df = calculate_campaign_health_scores(df)
    
    pause_targets = scores_df[scores_df['health_score'] < 45.0].sort_values(by='health_score')
    for _, r in pause_targets.head(3).iterrows():
        recommendations.append({
            'action': 'Pause Campaign',
            'campaign': r['campaign_name'],
            'reason': f"Extremely poor efficiency. Health Score is **{r['health_score']:.1f}** with a sub-optimal ROAS of **{r['roas']:.2f}x** and a high CPA of **${r['cpa']:.2f}**.",
            'impact': f"Stops immediate cash burn, saving **${r['spend']:,.2f}** in monthly ad spend."
        })
        
    increase_targets = scores_df[scores_df['health_score'] >= 75.0].sort_values(by='roas', ascending=False)
    for _, r in increase_targets.head(3).iterrows():
        rec_inc = r['spend'] * 0.25
        if rec_inc < 20.0:
            rec_inc = 50.0
        recommendations.append({
            'action': 'Increase Budget',
            'campaign': r['campaign_name'],
            'reason': f"High-performing campaign structure. Health Score is **{r['health_score']:.1f}** with a strong ROAS of **{r['roas']:.2f}x** and low CPA of **${r['cpa']:.2f}**.",
            'impact': f"Incrementally raise budget by **25%** (+${rec_inc:,.2f}) to drive an estimated **${(rec_inc * r['roas']):,.2f}** in marginal revenue."
        })
        
    reduce_targets = scores_df[(scores_df['health_score'] >= 45.0) & (scores_df['health_score'] < 60.0) & (scores_df['spend'] >= 100.0)]
    for _, r in reduce_targets.head(2).iterrows():
        rec_dec = r['spend'] * 0.20
        recommendations.append({
            'action': 'Reduce Budget',
            'campaign': r['campaign_name'],
            'reason': f"Mediocre return profile. Health Score is **{r['health_score']:.1f}** and ROAS of **{r['roas']:.2f}x** indicates budget is over-saturated.",
            'impact': f"Reduce spend by **20%** (-${rec_dec:,.2f}) to improve overall account return margins and reallocate capital."
        })
        
    if not recommendations:
        recommendations.append({
            'action': 'Optimize Bids',
            'campaign': 'All Active Campaigns',
            'reason': "Account KPIs are uniformly aligned. No campaign shows critical deficit or outlier performance.",
            'impact': "Audit landing page load speeds and mobile responsiveness to unlock a latent conversion boost."
        })
        
    return recommendations

def get_ai_action_plan(df: pd.DataFrame) -> dict:
    """
    Generates a prioritized checklist of operations to execute immediately.
    """
    plan = {
        'Priority 1: Immediate Actions': [],
        'Priority 2: Optimization Actions': [],
        'Priority 3: Growth Actions': []
    }
    if df.empty:
        return plan
        
    scores_df = calculate_campaign_health_scores(df)
    alerts = get_performance_alerts(df)
    recs = get_budget_recommendations(df)
    plat = get_platform_analysis(df)
    
    critical_alerts = [a for a in alerts if a['severity'] in ['Critical', 'High']]
    for a in critical_alerts[:3]:
        plan['Priority 1: Immediate Actions'].append(
            f"**Pause/Audit '{a['campaign']}'**: {a['title']} - {a['action']} (Potential savings: **${a['message'].split('spend:')[0].split('$')[-1].split(' ')[0] if '$' in a['message'] else 'Variable'}**)."
        )
        
    if not plan['Priority 1: Immediate Actions']:
        paused_recs = [r for r in recs if r['action'] == 'Pause Campaign']
        if paused_recs:
            for r in paused_recs[:2]:
                plan['Priority 1: Immediate Actions'].append(f"**Pause '{r['campaign']}'**: {r['reason']}")
        else:
            plan['Priority 1: Immediate Actions'].append("**Verification**: Inspect conversion tags on all active landing pages to verify event accuracy.")
            
    reduce_recs = [r for r in recs if r['action'] in ['Reduce Budget', 'Optimize Bids']]
    for r in reduce_recs[:2]:
        plan['Priority 2: Optimization Actions'].append(f"**Reallocate Spend from '{r['campaign']}'**: {r['reason']} {r['impact']}")
        
    if plat['ranking'] and len(plat['ranking']) > 1:
        best_p = plat['best_platform']
        worst_p = plat['worst_platform']
        best_roas = plat['data'][plat['data']['platform'] == best_p]['roas'].values[0]
        plan['Priority 2: Optimization Actions'].append(
            f"**Shift channel weighting**: Trim spend on **{worst_p}** ads by 10-15% and redirect it to **{best_p}** to capitalize on its **{best_roas:.2f}x** ROAS."
        )
        
    if not plan['Priority 2: Optimization Actions']:
        plan['Priority 2: Optimization Actions'].append("**Bid Tuning**: Lower keyword bids by 15% on keywords with CPA above target margins.")
        
    increase_recs = [r for r in recs if r['action'] == 'Increase Budget']
    for r in increase_recs[:2]:
        plan['Priority 3: Growth Actions'].append(f"**Scale '{r['campaign']}'**: {r['reason']} {r['impact']}")
        
    geo = get_geographic_analysis(df)
    if geo['top_country'] != 'N/A':
        plan['Priority 3: Growth Actions'].append(
            f"**Localize Ad Content**: Expand geographic bids in **{geo['top_country']}** and deploy region-specific marketing offers."
        )
        
    if not plan['Priority 3: Growth Actions']:
        plan['Priority 3: Growth Actions'].append("**A/B Testing**: Initiate creative refresh for top impressions drivers to battle banner ad fatigue.")
        
    return plan

def get_business_impact_metrics(df: pd.DataFrame) -> dict:
    """
    Quantifies the economic impact of executing AI recommendations.
    """
    if df.empty:
        return {
            'revenue_opportunities': 0.0,
            'cost_savings': 0.0,
            'potential_roas': 0.0,
            'efficiency_score': 0.0
        }
        
    scores_df = calculate_campaign_health_scores(df)
    overall_metrics = calculate_metrics(df)
    
    poor_camps = scores_df[scores_df['health_score'] < 50.0]
    cost_savings = float(poor_camps['spend'].sum())
    
    high_perf_camps = scores_df[scores_df['health_score'] >= 70.0]
    avg_high_roas = float(high_perf_camps['roas'].mean()) if not high_perf_camps.empty else float(overall_metrics['roas'])
    
    revenue_opportunity = cost_savings * avg_high_roas
    
    poor_revenue = float(poor_camps['revenue'].sum())
    projected_revenue = overall_metrics['total_revenue'] - poor_revenue + revenue_opportunity
    projected_spend = overall_metrics['total_spend']
    potential_roas = (projected_revenue / projected_spend) if projected_spend > 0.0 else 0.0
    
    total_spend = overall_metrics['total_spend']
    if total_spend > 0:
        efficiency_score = float((scores_df['health_score'] * scores_df['spend']).sum() / total_spend)
    else:
        efficiency_score = 0.0
        
    return {
        'revenue_opportunities': revenue_opportunity,
        'cost_savings': cost_savings,
        'potential_roas': potential_roas,
        'efficiency_score': efficiency_score
    }

def process_copilot_query(df: pd.DataFrame, query: str, chat_history: list) -> str:
    """
    Processes natural language queries from the AI Marketing Copilot.
    """
    if df.empty:
        return "No campaign data is currently loaded. Please upload a dataset to begin."
        
    query_lower = query.strip().lower()
    
    target_entity = None
    entity_type = None
    
    all_platforms = [p.lower() for p in df['platform'].unique()]
    all_countries = [c.lower() for c in df['country'].unique()]
    
    is_context_query = query_lower in ["why?", "why", "explain why", "why?", "explain", "why is that?", "how?", "tell me why", "reason?"]
    
    if is_context_query and chat_history:
        for msg in reversed(chat_history):
            if msg.get('role') == 'assistant':
                msg_content = msg.get('content', '').lower()
                
                found_plat = None
                for plat in all_platforms:
                    if plat in msg_content:
                        found_plat = plat
                        break
                if found_plat:
                    target_entity = next(p for p in df['platform'].unique() if p.lower() == found_plat)
                    entity_type = 'platform'
                    break
                
                found_camp = None
                for camp in df['campaign_name'].unique():
                    if camp.lower() in msg_content:
                        found_camp = camp
                        break
                if found_camp:
                    target_entity = found_camp
                    entity_type = 'campaign'
                    break
                
                found_country = None
                for country in all_countries:
                    if country in msg_content:
                        found_country = country
                        break
                if found_country:
                    target_entity = next(c for c in df['country'].unique() if c.lower() == found_country)
                    entity_type = 'country'
                    break
                    
    if is_context_query and not target_entity:
        impact = get_business_impact_metrics(df)
        return (
            f"The overall account exhibits a **{impact['efficiency_score']:.1f}%** marketing efficiency score. "
            "This health level is driven by conversion rate drop-offs (landing page conversion performance) "
            "and ad spend inefficiencies (low-ROAS campaigns) across the portfolio. Let me know if you would like me to analyze a specific platform or campaign!"
        )

    campaign_match = None
    for camp_name in df['campaign_name'].unique():
        if camp_name.lower() in query_lower:
            campaign_match = camp_name
            break
            
    if not campaign_match and ("why is" in query_lower or "underperforming" in query_lower or "explain" in query_lower):
        for camp_name in sorted(df['campaign_name'].unique(), key=len, reverse=True):
            cleaned_camp = camp_name.replace("(", "").replace(")", "").replace("-", " ")
            parts = [p.strip() for p in cleaned_camp.lower().split() if len(p.strip()) > 2]
            if parts and all(p in query_lower for p in parts[:2]):
                campaign_match = camp_name
                break

    if target_entity:
        if entity_type == 'platform':
            plat_analysis = get_platform_analysis(df)
            plat_df = plat_analysis['data']
            row = plat_df[plat_df['platform'] == target_entity].iloc[0]
            overall = calculate_metrics(df)
            cvr_diff = row['conversion_rate'] - overall['conversion_rate']
            cvr_direction = "higher" if cvr_diff >= 0 else "lower"
            roas_diff = row['roas'] - overall['roas']
            roas_direction = "outperforming" if roas_diff >= 0 else "underperforming"
            
            return (
                f"**{target_entity}** achieves a Return on Ad Spend of **{row['roas']:.2f}x** (which is {roas_direction} the account average of **{overall['roas']:.2f}x**). "
                f"Its click-to-conversion rate is **{row['conversion_rate']:.2f}%** ({cvr_direction} by **{abs(cvr_diff):.2f}%** compared to the account average). "
                f"It has consumed **${row['spend']:,.2f}** (representing **{row['spend']/overall['total_spend']*100.0:.1f}%** of total budget) "
                f"and returned **${row['revenue']:,.2f}** in revenue. "
                f"The core driver of its performance is its Cost Per Acquisition (CPA) of **${row['cpa']:.2f}** and click cost (CPC) of **${row['cpc']:.2f}**."
            )
        elif entity_type == 'campaign':
            campaign_match = target_entity
        elif entity_type == 'country':
            geo_analysis = get_geographic_analysis(df)
            geo_df = geo_analysis['data']
            row = geo_df[geo_df['country'] == target_entity].iloc[0]
            overall = calculate_metrics(df)
            return (
                f"Geographic targeting in **{target_entity}** achieves a ROAS of **{row['roas']:.2f}x** (compared to the portfolio average of **{overall['roas']:.2f}x**). "
                f"It has driven **${row['revenue']:,.2f}** in revenue on a budget of **${row['spend']:,.2f}**, completing **{row['conversions']:,}** conversions. "
                f"Its average Cost Per Acquisition is **${row['cpa']:.2f}** and click-through efficiency CTR stands at **{row['ctr']:.2f}%**."
            )

    if campaign_match:
        scores_df = calculate_campaign_health_scores(df)
        campaign_row = scores_df[scores_df['campaign_name'] == campaign_match].iloc[0]
        overall = calculate_metrics(df)
        
        status_color = "🟢" if campaign_row['health_score'] >= 75 else "🟡" if campaign_row['health_score'] >= 60 else "🔴"
        
        response = (
            f"### {status_color} Campaign Audit: **{campaign_match}**\n\n"
            f"- **Health Rating**: **{campaign_row['health_score']}/100** ({campaign_row['status']})\n"
            f"- **Ad Spend**: **${campaign_row['spend']:,.2f}** (Revenue: **${campaign_row['revenue']:,.2f}**)\n"
            f"- **ROAS Return**: **{campaign_row['roas']:.2f}x** (Account Portfolio Average: **{overall['roas']:.2f}x**)\n"
            f"- **CPA Margin**: **${campaign_row['cpa']:.2f}** per lead (Account Average: **${overall['cpa']:.2f}**)\n"
            f"- **CTR Engagement**: **{campaign_row['ctr']:.2f}%** | **CVR Funnel**: **{campaign_row['conversion_rate']:.2f}%**\n\n"
            f"**Diagnostic Assessment**: {campaign_row['explanation']}\n\n"
        )
        
        if campaign_row['health_score'] < 45:
            response += f"**Copilot Action Plan**: This campaign is highly inefficient and losing money. We recommend **pausing it immediately** to prevent further ad spend waste."
        elif campaign_row['health_score'] >= 75:
            response += f"**Copilot Action Plan**: This campaign is performing at peak margins. We recommend **scaling its daily budget limit by 20-30%** to capture incremental conversions."
        else:
            response += f"**Copilot Action Plan**: Performance is stable but mediocre. We recommend **reviewing landing page layouts** to improve CVR and checking match types to lower CPC."
            
        return response

    platform_query_match = None
    for plat in df['platform'].unique():
        if plat.lower() in query_lower:
            platform_query_match = plat
            break
            
    if platform_query_match:
        plat_analysis = get_platform_analysis(df)
        plat_df = plat_analysis['data']
        row = plat_df[plat_df['platform'] == platform_query_match].iloc[0]
        overall = calculate_metrics(df)
        
        return (
            f"### Platform Performance: **{platform_query_match}**\n\n"
            f"- **Spend**: **${row['spend']:,.2f}** (Revenue: **${row['revenue']:,.2f}**)\n"
            f"- **ROAS Yield**: **{row['roas']:.2f}x** (Portfolio Average: **{overall['roas']:.2f}x**)\n"
            f"- **CPA**: **${row['cpa']:.2f}** (Average CPC: **${row['cpc']:.2f}**)\n"
            f"- **Funnel Rates**: CTR: **{row['ctr']:.2f}%** | CVR: **{row['conversion_rate']:.2f}%**\n\n"
            f"**Channel Recommendation**: "
            + (f"This channel is performing with excellent capital efficiency. We suggest allocating a higher budget weight here." if row['roas'] > overall['roas'] else "This channel is performing below the portfolio average. We suggest optimizing bid strategies or audit query categories.")
        )

    country_query_match = None
    for country in df['country'].unique():
        if country.lower() in query_lower:
            country_query_match = country
            break
            
    if country_query_match:
        geo_analysis = get_geographic_analysis(df)
        geo_df = geo_analysis['data']
        row = geo_df[geo_df['country'] == country_query_match].iloc[0]
        overall = calculate_metrics(df)
        
        return (
            f"### Regional Market Performance: **{country_query_match}**\n\n"
            f"- **Revenue Generated**: **${row['revenue']:,.2f}** on **${row['spend']:,.2f}** spend.\n"
            f"- **ROAS**: **{row['roas']:.2f}x** (Portfolio Average: **{overall['roas']:.2f}x**)\n"
            f"- **Conversions**: **{row['conversions']:,}** acquisitions at a CPA of **${row['cpa']:.2f}**.\n"
            f"- **Click Engagement**: CTR: **{row['ctr']:.2f}%** | Click-to-Conversion: **{row['conversion_rate']:.2f}%**."
        )

    if any(k in query_lower for k in ["roas", "return", "revenue", "spend", "cost", "conversion", "clicks", "kpi"]):
        overall = calculate_metrics(df)
        return (
            f"### Account Portfolio KPIs\n\n"
            f"- **Total Revenue**: **${overall['total_revenue']:,.2f}**\n"
            f"- **Total Ad Spend**: **${overall['total_spend']:,.2f}**\n"
            f"- **ROAS Multiplier**: **{overall['roas']:.2f}x**\n"
            f"- **Conversions**: **{overall['total_conversions']:,}** (CPA: **${overall['cpa']:.2f}**)\n"
            f"- **Funnel Rates**: CTR: **{overall['ctr']:.2f}%** | CVR: **{overall['conversion_rate']:.2f}%**\n\n"
            "Would you like me to analyze a specific campaign or drill down into one of your channel platforms?"
        )

    if any(k in query_lower for k in ["recommend", "action", "do next", "opportunity", "what should", "fix"]):
        recs = get_budget_recommendations(df)
        opps = scan_opportunities(df)
        
        response = "### AI Strategic Action Recommendations\n\n"
        response += "Here are the top budget optimizations recommended by our engine:\n"
        for r in recs[:3]:
            response += f"- **{r['action']}** on **{r['campaign']}**: {r['reason']} ({r['impact']})\n"
            
        response += "\nHere are the top scaling opportunities:\n"
        for o in opps[:2]:
            response += f"- **{o['title']}** ({o['campaign']}): {o['explanation']} *Action directive: {o['action']}*\n"
            
        return response

    return (
        "Hello! I am your AI Marketing Copilot. I can analyze your campaign dataset, audit individual campaigns, channels, or target regions, and suggest budget shifts. "
        "Try asking me queries like:\n"
        "- *'How is Meta Ads performing?'*\n"
        "- *'Why is Google Ads - Search (USA) - C1 underperforming?'*\n"
        "- *'What are my top budget recommendations?'*\n"
        "- *'What are the core KPIs for the account?'*"
    )
