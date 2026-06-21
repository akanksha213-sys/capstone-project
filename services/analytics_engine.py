import pandas as pd
import numpy as np
from utils.calculations import calculate_metrics

def get_campaign_rankings(df: pd.DataFrame) -> dict:
    """
    Groups data by Campaign Name and ranks campaigns by various criteria.
    """
    if df.empty:
        empty_df = pd.DataFrame(columns=['campaign_name', 'impressions', 'clicks', 'spend', 'revenue', 'conversions', 'ctr', 'conversion_rate', 'cpc', 'cpa', 'roas'])
        return {
            'all': empty_df,
            'top_revenue': empty_df,
            'top_roas': empty_df,
            'top_conv_rate': empty_df,
            'bottom_roas': empty_df,
            'highest_cpa': empty_df
        }
        
    campaign_perf = df.groupby('campaign_name').agg({
        'impressions': 'sum',
        'clicks': 'sum',
        'spend': 'sum',
        'revenue': 'sum',
        'conversions': 'sum'
    }).reset_index()
    
    campaign_perf['ctr'] = (campaign_perf['clicks'] / campaign_perf['impressions'] * 100.0).fillna(0.0)
    campaign_perf['conversion_rate'] = (campaign_perf['conversions'] / campaign_perf['clicks'] * 100.0).fillna(0.0)
    campaign_perf['cpc'] = (campaign_perf['spend'] / campaign_perf['clicks']).fillna(0.0)
    campaign_perf['cpa'] = (campaign_perf['spend'] / campaign_perf['conversions']).fillna(0.0)
    campaign_perf['roas'] = (campaign_perf['revenue'] / campaign_perf['spend']).fillna(0.0)
    
    campaign_perf.replace([np.inf, -np.inf], 0.0, inplace=True)
    
    min_spend = 10.0
    filtered_perf = campaign_perf[campaign_perf['spend'] >= min_spend]
    if filtered_perf.empty:
        filtered_perf = campaign_perf
        
    return {
        'all': campaign_perf.sort_values(by='revenue', ascending=False),
        'top_revenue': campaign_perf.nlargest(10, 'revenue'),
        'top_roas': filtered_perf.nlargest(10, 'roas'),
        'top_conv_rate': campaign_perf.nlargest(10, 'conversion_rate'),
        'bottom_roas': filtered_perf.nsmallest(10, 'roas'),
        'highest_cpa': campaign_perf[campaign_perf['conversions'] > 0].nlargest(10, 'cpa')
    }

def get_platform_analysis(df: pd.DataFrame) -> dict:
    """
    Analyzes platform performance.
    """
    if df.empty:
        empty_df = pd.DataFrame(columns=['platform', 'impressions', 'clicks', 'spend', 'revenue', 'conversions', 'ctr', 'conversion_rate', 'cpc', 'cpa', 'roas'])
        return {
            'data': empty_df,
            'best_platform': 'N/A',
            'worst_platform': 'N/A',
            'ranking': []
        }
        
    platform_perf = df.groupby('platform').agg({
        'impressions': 'sum',
        'clicks': 'sum',
        'spend': 'sum',
        'revenue': 'sum',
        'conversions': 'sum'
    }).reset_index()
    
    platform_perf['ctr'] = (platform_perf['clicks'] / platform_perf['impressions'] * 100.0).fillna(0.0)
    platform_perf['conversion_rate'] = (platform_perf['conversions'] / platform_perf['clicks'] * 100.0).fillna(0.0)
    platform_perf['cpc'] = (platform_perf['spend'] / platform_perf['clicks']).fillna(0.0)
    platform_perf['cpa'] = (platform_perf['spend'] / platform_perf['conversions']).fillna(0.0)
    platform_perf['roas'] = (platform_perf['revenue'] / platform_perf['spend']).fillna(0.0)
    
    platform_perf.replace([np.inf, -np.inf], 0.0, inplace=True)
    
    platform_ranked = platform_perf.sort_values(by='roas', ascending=False)
    
    best_platform = platform_ranked.iloc[0]['platform'] if len(platform_ranked) > 0 else 'N/A'
    worst_platform = platform_ranked.iloc[-1]['platform'] if len(platform_ranked) > 0 else 'N/A'
    
    ranking = platform_ranked['platform'].tolist()
    
    return {
        'data': platform_perf,
        'best_platform': best_platform,
        'worst_platform': worst_platform,
        'ranking': ranking
    }

def get_geographic_analysis(df: pd.DataFrame) -> dict:
    """
    Analyzes country performance.
    """
    if df.empty:
        empty_df = pd.DataFrame(columns=['country', 'impressions', 'clicks', 'spend', 'revenue', 'conversions', 'ctr', 'conversion_rate', 'cpc', 'cpa', 'roas'])
        return {
            'data': empty_df,
            'top_country': 'N/A',
            'worst_country': 'N/A',
            'ranking': []
        }
        
    country_perf = df.groupby('country').agg({
        'impressions': 'sum',
        'clicks': 'sum',
        'spend': 'sum',
        'revenue': 'sum',
        'conversions': 'sum'
    }).reset_index()
    
    country_perf['ctr'] = (country_perf['clicks'] / country_perf['impressions'] * 100.0).fillna(0.0)
    country_perf['conversion_rate'] = (country_perf['conversions'] / country_perf['clicks'] * 100.0).fillna(0.0)
    country_perf['cpc'] = (country_perf['spend'] / country_perf['clicks']).fillna(0.0)
    country_perf['cpa'] = (country_perf['spend'] / country_perf['conversions']).fillna(0.0)
    country_perf['roas'] = (country_perf['revenue'] / country_perf['spend']).fillna(0.0)
    
    country_perf.replace([np.inf, -np.inf], 0.0, inplace=True)
    
    country_ranked = country_perf.sort_values(by='revenue', ascending=False)
    
    top_country = country_ranked.iloc[0]['country'] if len(country_ranked) > 0 else 'N/A'
    worst_country = country_ranked.iloc[-1]['country'] if len(country_ranked) > 0 else 'N/A'
    
    ranking = country_ranked['country'].tolist()
    
    return {
        'data': country_perf,
        'top_country': top_country,
        'worst_country': worst_country,
        'ranking': ranking
    }

def get_campaign_type_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """
    Analyzes campaign category performance.
    """
    if df.empty:
        return pd.DataFrame(columns=['campaign_type', 'impressions', 'clicks', 'spend', 'revenue', 'conversions', 'ctr', 'conversion_rate', 'cpc', 'cpa', 'roas'])
        
    type_perf = df.groupby('campaign_type').agg({
        'impressions': 'sum',
        'clicks': 'sum',
        'spend': 'sum',
        'revenue': 'sum',
        'conversions': 'sum'
    }).reset_index()
    
    type_perf['ctr'] = (type_perf['clicks'] / type_perf['impressions'] * 100.0).fillna(0.0)
    type_perf['conversion_rate'] = (type_perf['conversions'] / type_perf['clicks'] * 100.0).fillna(0.0)
    type_perf['cpc'] = (type_perf['spend'] / type_perf['clicks']).fillna(0.0)
    type_perf['cpa'] = (type_perf['spend'] / type_perf['conversions']).fillna(0.0)
    type_perf['roas'] = (type_perf['revenue'] / type_perf['spend']).fillna(0.0)
    
    type_perf.replace([np.inf, -np.inf], 0.0, inplace=True)
    
    return type_perf

def get_funnel_metrics(df: pd.DataFrame) -> dict:
    """
    Calculates marketing funnel counts and efficiencies.
    """
    if df.empty:
        return {
            'impressions': 0, 'clicks': 0, 'conversions': 0, 'revenue': 0.0,
            'ctr': 0.0, 'conv_rate': 0.0, 'dropoff_clicks': 100.0, 'dropoff_conv': 100.0,
            'overall_efficiency': 0.0
        }
        
    impressions = int(df['impressions'].sum())
    clicks = int(df['clicks'].sum())
    conversions = int(df['conversions'].sum())
    revenue = float(df['revenue'].sum())
    
    ctr = (clicks / impressions * 100.0) if impressions > 0 else 0.0
    conv_rate = (conversions / clicks * 100.0) if clicks > 0 else 0.0
    
    dropoff_clicks = 100.0 - ctr
    dropoff_conv = 100.0 - conv_rate
    
    overall_efficiency = (conversions / impressions * 100.0) if impressions > 0 else 0.0
    
    return {
        'impressions': impressions,
        'clicks': clicks,
        'conversions': conversions,
        'revenue': revenue,
        'ctr': ctr,
        'conv_rate': conv_rate,
        'dropoff_clicks': dropoff_clicks,
        'dropoff_conv': dropoff_conv,
        'overall_efficiency': overall_efficiency
    }

def calculate_benchmarking(df: pd.DataFrame) -> dict:
    """
    Compares Campaigns, Platforms, and Countries against the overall portfolio averages.
    
    Returns a dictionary of dataframes containing metrics, averages, percentage gaps, and status classifications:
    - 'campaigns': Campaign Benchmark DataFrame
    - 'platforms': Platform Benchmark DataFrame
    - 'countries': Country Benchmark DataFrame
    """
    if df.empty:
        return {'campaigns': pd.DataFrame(), 'platforms': pd.DataFrame(), 'countries': pd.DataFrame()}
        
    # Account averages
    avg = calculate_metrics(df)
    
    def get_benchmark_df(df_grouped, name_col):
        res_df = df_grouped.copy()
        
        res_df['roas_avg'] = avg['roas']
        res_df['roas_gap_pct'] = ((res_df['roas'] - avg['roas']) / (avg['roas'] if avg['roas'] > 0 else 1) * 100.0)
        
        res_df['cpa_avg'] = avg['cpa']
        res_df['cpa_gap_pct'] = ((avg['cpa'] - res_df['cpa']) / (avg['cpa'] if avg['cpa'] > 0 else 1) * 100.0)
        
        res_df['cvr_avg'] = avg['conversion_rate']
        res_df['cvr_gap_pct'] = ((res_df['conversion_rate'] - avg['conversion_rate']) / (avg['conversion_rate'] if avg['conversion_rate'] > 0 else 1) * 100.0)
        
        status = []
        for _, row in res_df.iterrows():
            gap = row['roas_gap_pct']
            if gap > 10.0:
                status.append("Above Average")
            elif gap < -10.0:
                status.append("Below Average")
            else:
                status.append("Average")
        res_df['status'] = status
        return res_df

    camps = get_campaign_rankings(df)['all'].copy()
    camps_bench = get_benchmark_df(camps, 'campaign_name')
    
    plats = get_platform_analysis(df)['data'].copy()
    plats_bench = get_benchmark_df(plats, 'platform')
    
    cntry = get_geographic_analysis(df)['data'].copy()
    cntry_bench = get_benchmark_df(cntry, 'country')
    
    return {
        'campaigns': camps_bench,
        'platforms': plats_bench,
        'countries': cntry_bench,
        'portfolio_averages': avg
    }

def generate_business_insights(df: pd.DataFrame) -> list[dict]:
    """
    Generates rule-based natural language insights and recommendations.
    """
    insights = []
    
    if df.empty:
        return insights
        
    campaigns = get_campaign_rankings(df)
    platforms = get_platform_analysis(df)
    countries = get_geographic_analysis(df)
    
    camp_all = campaigns['all']
    plat_all = platforms['data']
    count_all = countries['data']
    
    # 1. Highest Revenue Campaign
    if not camp_all.empty:
        best_rev_camp = camp_all.iloc[0]
        insights.append({
            'type': 'success',
            'title': 'Highest Revenue Driver',
            'message': f"**{best_rev_camp['campaign_name']}** generated the highest total revenue of **${best_rev_camp['revenue']:,.2f}** with a strong ROAS of **{best_rev_camp['roas']:.2f}x**.",
            'action': "Allocate incremental budget to this campaign during peak traffic times to capture further demand."
        })
        
    # 2. Lowest ROAS Campaign (Budget Drainer)
    camp_filtered = camp_all[camp_all['spend'] >= 100.0]
    if camp_filtered.empty:
        camp_filtered = camp_all
        
    if not camp_filtered.empty:
        worst_roas_camp = camp_filtered.sort_values('roas').iloc[0]
        if worst_roas_camp['roas'] < 1.0:
            insights.append({
                'type': 'danger',
                'title': 'Budget Inefficiency Warning',
                'message': f"**{worst_roas_camp['campaign_name']}** has a sub-optimal ROAS of **{worst_roas_camp['roas']:.2f}x**, spending **${worst_roas_camp['spend']:,.2f}** but only returning **${worst_roas_camp['revenue']:,.2f}** in revenue.",
                'action': "Recommend pausing or auditing this campaign. Check landing page relevance, ad creatives, or target audiences."
            })
            
    # 3. Best Performing Platform
    best_plat = platforms['best_platform']
    if best_plat != 'N/A' and not plat_all.empty:
        plat_data = plat_all[plat_all['platform'] == best_plat].iloc[0]
        insights.append({
            'type': 'info',
            'title': 'Top Channel Performance',
            'message': f"**{best_plat}** is your most efficient channel with a ROAS of **{plat_data['roas']:.2f}x** and a conversion rate of **{plat_data['conversion_rate']:.2f}%**.",
            'action': "Shift underutilized budgets from weaker platforms here to boost overall portfolio return."
        })
        
    # 4. Top Country Market
    top_country = countries['top_country']
    if top_country != 'N/A' and not count_all.empty:
        country_data = count_all[count_all['country'] == top_country].iloc[0]
        insights.append({
            'type': 'info',
            'title': 'Core Geographic Market',
            'message': f"**{top_country}** is the top performing market, generating **${country_data['revenue']:,.2f}** (representing a ROAS of **{country_data['roas']:.2f}x**).",
            'action': "Ensure local language matching and region-specific promotions are customized to support this geography."
        })
        
    # 5. Campaigns wasting budget (Spend > $100 but 0 conversions)
    wasting_camps = camp_all[(camp_all['spend'] >= 100.0) & (camp_all['conversions'] == 0)]
    if not wasting_camps.empty:
        wasting_camp = wasting_camps.iloc[0]
        insights.append({
            'type': 'warning',
            'title': 'Zero-Conversion Spend Warning',
            'message': f"**{wasting_camp['campaign_name']}** has spent **${wasting_camp['spend']:,.2f}** without registering a single conversion.",
            'action': "Pause this campaign immediately. Validate conversion tracking links or inspect if the ad copy is misleading."
        })
        
    # 6. Growth Opportunities (ROAS > 3.0, but Impressions below median)
    median_impr = camp_all['impressions'].median()
    growth_camps = camp_all[(camp_all['roas'] >= 3.0) & (camp_all['impressions'] < median_impr) & (camp_all['spend'] >= 50.0)]
    if not growth_camps.empty:
        growth_camp = growth_camps.iloc[0]
        insights.append({
            'type': 'warning',
            'title': 'Scale Opportunity',
            'message': f"**{growth_camp['campaign_name']}** has an excellent ROAS of **{growth_camp['roas']:.2f}x**, but low volume (only **{growth_camp['impressions']:,}** impressions).",
            'action': "This indicates a highly efficient campaign operating at a small scale. Increase budget cap by 20-30% to capture untapped demand."
        })
        
    return insights
