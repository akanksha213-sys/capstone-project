import pandas as pd
import numpy as np
from utils.calculations import calculate_metrics
from services.analytics_engine import get_campaign_rankings, get_platform_analysis, get_geographic_analysis

def calculate_campaign_health_scores(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculates campaign health scores (0-100) and status levels.
    Factors:
    - ROAS (35 points)
    - Conversion Rate (25 points)
    - CTR (15 points)
    - CPA (15 points)
    - Revenue Contribution (10 points)
    """
    if df.empty:
        return pd.DataFrame(columns=['campaign_name', 'health_score', 'status', 'roas', 'cpa', 'spend', 'revenue'])
        
    camp_rankings = get_campaign_rankings(df)
    camps_df = camp_rankings['all'].copy()
    
    if camps_df.empty:
        return camps_df
        
    total_rev = camps_df['revenue'].sum()
    total_spend = camps_df['spend'].sum()
    avg_cpa = (total_spend / camps_df['conversions'].sum()) if camps_df['conversions'].sum() > 0 else 50.0
    
    scores = []
    statuses = []
    explanations = []
    
    for _, r in camps_df.iterrows():
        roas = r['roas']
        cpa = r['cpa']
        ctr = r['ctr']
        cvr = r['conversion_rate']
        spend = r['spend']
        rev = r['revenue']
        
        if spend == 0:
            score = 0.0
            status = "Critical"
            explanation = "No spend recorded on this campaign, rendering health state inactive."
        else:
            # ROAS Score (weight: 35)
            roas_score = min(35.0, (roas / 3.0) * 35.0)
            
            # Conversion Rate Score (weight: 25)
            cvr_score = min(25.0, (cvr / 3.0) * 25.0)
            
            # CTR Score (weight: 15)
            ctr_score = min(15.0, (ctr / 2.5) * 15.0)
            
            # CPA Score (weight: 15)
            if r['conversions'] > 0:
                cpa_score = max(0.0, 15.0 - (cpa / (avg_cpa * 1.5)) * 15.0)
            else:
                cpa_score = 0.0
                
            # Revenue Contribution Score (weight: 10)
            rev_contrib = (rev / total_rev) if total_rev > 0 else 0.0
            rev_score = min(10.0, (rev_contrib / 0.15) * 10.0)
            
            score = roas_score + cvr_score + ctr_score + cpa_score + rev_score
            score = round(max(0.0, min(100.0, score)), 1)
            
            if score >= 90.0:
                status = "Excellent"
                explanation = "Peak performance across all channels. Keep scaling budget."
            elif score >= 75.0:
                status = "Good"
                explanation = "Highly efficient. Minor landing page tuning will unlock Excellent tier."
            elif score >= 60.0:
                status = "Average"
                explanation = "Performance is stable but mediocre. Consider targeting/creative refreshes."
            elif score >= 40.0:
                status = "Poor"
                explanation = "Wasting ad dollars. Audit keyword matches, decrease bids, and check CTR."
            else:
                status = "Critical"
                explanation = "Severely draining account ROAS. Pause immediately to save ad spend."
                
        scores.append(score)
        statuses.append(status)
        explanations.append(explanation)
        
    camps_df['health_score'] = scores
    camps_df['status'] = statuses
    camps_df['explanation'] = explanations
    
    return camps_df.sort_values(by='health_score', ascending=False)

def get_performance_alerts(df: pd.DataFrame) -> list[dict]:
    """
    Detects critical performance flags in active campaigns (used in AI insights tab).
    """
    alerts = []
    if df.empty:
        return alerts
        
    scores_df = calculate_campaign_health_scores(df)
    overall_metrics = calculate_metrics(df)
    
    for _, r in scores_df.iterrows():
        if r['spend'] < 30.0:
            continue
            
        # 1. Critical Budget Waste (Spend > $50, 0 conversions)
        if r['spend'] >= 50.0 and r['conversions'] == 0:
            alerts.append({
                'severity': 'Critical',
                'title': 'Zero-Conversion Budget Waste',
                'campaign': r['campaign_name'],
                'message': f"Campaign has consumed **${r['spend']:,.2f}** without registering a single conversion, resulting in a **0.00x** ROAS.",
                'action': "Pause campaign immediately and verify conversion tracking tag setup."
            })
            
        # 2. Critical/High CPA Outlier (CPA > $80 or CPA > overall_CPA * 2)
        elif r['conversions'] > 0 and (r['cpa'] > 80.0 or r['cpa'] > (overall_metrics['cpa'] * 2.0)):
            severity = 'Critical' if r['cpa'] > 120.0 else 'High'
            alerts.append({
                'severity': severity,
                'title': 'Acquisition Cost (CPA) Spike',
                'campaign': r['campaign_name'],
                'message': f"Cost Per Acquisition has skyrocketed to **${r['cpa']:.2f}** per conversion, far exceeding target benchmarks.",
                'action': "Audit ad group targeting. Exclude search queries driving clicks without buying intent."
            })
            
        # 3. High/Medium Low ROAS (ROAS < 1.0)
        elif r['roas'] < 0.9 and r['spend'] >= 50.0:
            alerts.append({
                'severity': 'High',
                'title': 'Sub-optimal Return Deficit',
                'campaign': r['campaign_name'],
                'message': f"Ad Return is currently negative at **{r['roas']:.2f}x** (Revenue: **${r['revenue']:,.2f}** vs Spend: **${r['spend']:,.2f}**).",
                'action': "Recommend reducing bids or shifting focus to proven high-converting placements."
            })
            
        # 4. Medium Alert: Declining/Low Conversion rate (< 0.75% with 50+ clicks)
        elif r['clicks'] >= 50 and r['conversion_rate'] < 0.75:
            alerts.append({
                'severity': 'Medium',
                'title': 'Funnel Conversion Barrier',
                'campaign': r['campaign_name'],
                'message': f"Conversion rate is depressed at **{r['conversion_rate']:.2f}%** despite driving **{r['clicks']:,}** clicks.",
                'action': "Review landing page user experience, check form length, and verify page load times."
            })
            
        # 5. Low Alert: CTR drop (< 1.0% with 1000+ impressions)
        elif r['impressions'] >= 1000 and r['ctr'] < 1.0:
            alerts.append({
                'severity': 'Low',
                'title': 'Creative Engagement Drop',
                'campaign': r['campaign_name'],
                'message': f"Click-through rate (CTR) is weak at **{r['ctr']:.2f}%** indicating creative fatigue or generic ad text.",
                'action': "Split-test ad copy variations and refresh ad graphics to re-engage the audience."
            })
            
    if not alerts:
        alerts.append({
            'severity': 'Low',
            'title': 'Portfolio Healthy',
            'campaign': 'System Scanner',
            'message': "All campaigns are performing within standard thresholds. No anomalies detected.",
            'action': "Continue current spend cycles."
        })
        
    order = {'Critical': 0, 'High': 1, 'Medium': 2, 'Low': 3}
    alerts = sorted(alerts, key=lambda x: order.get(x['severity'], 4))
    
    return alerts

def get_alerts(df: pd.DataFrame) -> list[dict]:
    """
    Creates severity-coded alerts for a centralized alert board (used in action/optimization center).
    """
    alerts = []
    if df.empty:
        return alerts
        
    camps_df = calculate_campaign_health_scores(df)
    metrics = calculate_metrics(df)
    avg_cpa = metrics['cpa']
    
    for _, r in camps_df.iterrows():
        if r['spend'] < 30.0:
            continue
            
        # Critical Alert: Budget Waste (Spend > $50, Conversions = 0)
        if r['spend'] >= 50.0 and r['conversions'] == 0:
            alerts.append({
                'severity': 'Critical',
                'title': '🚨 Zero-Conversion Budget Drainer',
                'segment': r['campaign_name'],
                'message': f"Ad campaign is consuming budget (**${r['spend']:,.2f}** spent) with zero registered conversions.",
                'action': "Pause campaign immediately and audit landing page integration tags."
            })
            
        # High Alert: CPA Spike
        elif r['conversions'] > 0 and r['cpa'] > max(80.0, avg_cpa * 1.8):
            alerts.append({
                'severity': 'High',
                'title': '📈 Inflation Alert: CPA Spike',
                'segment': r['campaign_name'],
                'message': f"Cost Per Acquisition has skyrocketed to **${r['cpa']:.2f}** (average target is **${avg_cpa:.2f}**).",
                'action': "Narrow down ad targeting filters and exclude high-cost low-intent query terms."
            })
            
        # Medium Alert: Sub-optimal ROAS
        elif r['spend'] >= 50.0 and r['roas'] < 0.95:
            alerts.append({
                'severity': 'Medium',
                'title': '⚠️ Sub-optimal Return Warning',
                'segment': r['campaign_name'],
                'message': f"The campaign ROAS is negative at **{r['roas']:.2f}x** returning less sales value than spent.",
                'action': "Optimize CPC bids or adjust search term placements to raise ROAS."
            })
            
        # Low Alert: Low CTR engagement
        elif r['impressions'] >= 500.0 and r['ctr'] < 1.0:
            alerts.append({
                'severity': 'Low',
                'title': '🎨 Creative Engagement Drop',
                'segment': r['campaign_name'],
                'message': f"Ad Click-Through Rate is weak at **{r['ctr']:.2f}%**, indicating creative ad fatigue.",
                'action': "Initiate A/B testing on primary campaign creative copy elements."
            })
            
    if not alerts:
        alerts.append({
            'severity': 'Low',
            'title': '✅ Portfolio Health Status Stable',
            'segment': 'All Campaigns',
            'message': 'No campaign alerts triggered. All campaigns are operating within normal efficiency bounds.',
            'action': 'Nominal monitoring.'
        })
        
    severity_order = {'Critical': 0, 'High': 1, 'Medium': 2, 'Low': 3}
    return sorted(alerts, key=lambda x: severity_order.get(x['severity'], 4))
