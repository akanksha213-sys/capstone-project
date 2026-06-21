import pandas as pd
import numpy as np
import datetime
from sklearn.linear_model import LinearRegression

def calculate_metrics(df: pd.DataFrame) -> dict:
    """
    Calculates the 10 core marketing KPIs from a cleaned DataFrame.
    Guards against division by zero.
    
    Returns a dictionary of:
    - total_impressions: int
    - total_clicks: int
    - total_spend: float
    - total_revenue: float
    - total_conversions: int
    - ctr: float (percentage, e.g. 2.45)
    - cpc: float (currency)
    - cpa: float (currency)
    - conversion_rate: float (percentage, e.g. 1.2)
    - roas: float (ratio, e.g. 3.2)
    """
    if df.empty:
        return {
            'total_impressions': 0,
            'total_clicks': 0,
            'total_spend': 0.0,
            'total_revenue': 0.0,
            'total_conversions': 0,
            'ctr': 0.0,
            'cpc': 0.0,
            'cpa': 0.0,
            'conversion_rate': 0.0,
            'roas': 0.0
        }

    total_impressions = int(df['impressions'].sum())
    total_clicks = int(df['clicks'].sum())
    total_spend = float(df['spend'].sum())
    total_revenue = float(df['revenue'].sum())
    total_conversions = int(df['conversions'].sum())

    # Formulate safe division logic
    ctr = (total_clicks / total_impressions * 100.0) if total_impressions > 0 else 0.0
    cpc = (total_spend / total_clicks) if total_clicks > 0 else 0.0
    cpa = (total_spend / total_conversions) if total_conversions > 0 else 0.0
    conversion_rate = (total_conversions / total_clicks * 100.0) if total_clicks > 0 else 0.0
    roas = (total_revenue / total_spend) if total_spend > 0.0 else 0.0

    return {
        'total_impressions': total_impressions,
        'total_clicks': total_clicks,
        'total_spend': total_spend,
        'total_revenue': total_revenue,
        'total_conversions': total_conversions,
        'ctr': ctr,
        'cpc': cpc,
        'cpa': cpa,
        'conversion_rate': conversion_rate,
        'roas': roas
    }

def safe_delta(curr: float, prev: float) -> float:
    """Calculates percentage delta safely. Returns 0.0 if previous is 0."""
    if prev == 0.0:
        return 100.0 if curr > 0.0 else 0.0
    return ((curr - prev) / prev) * 100.0

def calculate_period_comparison(df: pd.DataFrame, start_date: datetime.date, end_date: datetime.date) -> dict:
    """
    Compares the current selected period to the previous period of the same duration.
    """
    duration = (end_date - start_date).days + 1
    
    # Define previous period dates
    prev_end_date = start_date - datetime.timedelta(days=1)
    prev_start_date = start_date - datetime.timedelta(days=duration)
    
    # Filter datasets
    curr_df = df[(df['date'].dt.date >= start_date) & (df['date'].dt.date <= end_date)]
    prev_df = df[(df['date'].dt.date >= prev_start_date) & (df['date'].dt.date <= prev_end_date)]
    
    # Calculate metrics
    curr_kpis = calculate_metrics(curr_df)
    prev_kpis = calculate_metrics(prev_df)
    
    # Calculate deltas
    deltas = {}
    for key in curr_kpis.keys():
        deltas[key] = safe_delta(curr_kpis[key], prev_kpis[key])
        
    return {
        'current': curr_kpis,
        'previous': prev_kpis,
        'deltas': deltas,
        'prev_start': prev_start_date,
        'prev_end': prev_end_date
    }

def get_trend_data(df: pd.DataFrame, is_weekly: bool = False) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Returns resampled trend data (daily or weekly) and a dataframe of spend peaks.
    """
    # Ensure dataframe is sorted by date
    df_sorted = df.sort_values('date')
    
    # Group by date
    if is_weekly:
        trend_df = df_sorted.groupby(pd.Grouper(key='date', freq='W-MON')).agg({
            'impressions': 'sum',
            'clicks': 'sum',
            'spend': 'sum',
            'revenue': 'sum',
            'conversions': 'sum'
        }).reset_index()
    else:
        trend_df = df_sorted.groupby('date').agg({
            'impressions': 'sum',
            'clicks': 'sum',
            'spend': 'sum',
            'revenue': 'sum',
            'conversions': 'sum'
        }).reset_index()
        
    # Re-calculate daily/weekly KPIs
    trend_df['ctr'] = (trend_df['clicks'] / trend_df['impressions'] * 100.0).fillna(0.0)
    trend_df['cpc'] = (trend_df['spend'] / trend_df['clicks']).fillna(0.0)
    trend_df['cpa'] = (trend_df['spend'] / trend_df['conversions']).fillna(0.0)
    trend_df['roas'] = (trend_df['revenue'] / trend_df['spend']).fillna(0.0)
    trend_df['conversion_rate'] = (trend_df['conversions'] / trend_df['clicks'] * 100.0).fillna(0.0)
    
    # Replace infinite values
    trend_df.replace([np.inf, -np.inf], 0.0, inplace=True)
    
    # Find Spend peaks
    # We will identify the top 5 daily spend peaks in the dataset
    daily_spend = df_sorted.groupby(df_sorted['date'].dt.date)['spend'].sum().reset_index()
    if not daily_spend.empty:
        # Sort and take top 5
        peaks = daily_spend.nlargest(5, 'spend').sort_values('date')
    else:
        peaks = pd.DataFrame(columns=['date', 'spend'])
        
    return trend_df, peaks

def generate_time_series_forecast(df: pd.DataFrame, metric: str = 'revenue', forecast_days: int = 14) -> pd.DataFrame:
    """
    Fits a linear regression model on historical daily data and forecasts the metric.
    Includes a 95% confidence interval.
    """
    if df.empty:
        return pd.DataFrame()
        
    # Group by date
    daily_data = df.groupby('date')[metric].sum().reset_index().sort_values('date')
    if len(daily_data) < 3:
        return pd.DataFrame()
        
    # Fit Linear Regression on index
    X = np.arange(len(daily_data)).reshape(-1, 1)
    y = daily_data[metric].values
    
    model = LinearRegression()
    model.fit(X, y)
    
    # Calculate residuals standard deviation for confidence bands
    y_pred_hist = model.predict(X)
    residuals = y - y_pred_hist
    std_err = np.std(residuals) if len(residuals) > 1 else 0.0
    
    # Predict future
    future_indices = np.arange(len(daily_data), len(daily_data) + forecast_days).reshape(-1, 1)
    y_forecast = model.predict(future_indices)
    
    # Generate future dates
    last_date = daily_data['date'].max()
    future_dates = [last_date + datetime.timedelta(days=i+1) for i in range(forecast_days)]
    
    # Historical part DataFrame
    hist_part = pd.DataFrame({
        'date': daily_data['date'],
        'historical': daily_data[metric],
        'forecast': np.nan,
        'lower_bound': np.nan,
        'upper_bound': np.nan
    })
    
    # Forecast part DataFrame
    forecast_part = pd.DataFrame({
        'date': [last_date] + future_dates,
        'historical': np.nan,
        'forecast': [daily_data[metric].iloc[-1]] + list(y_forecast),
        'lower_bound': [daily_data[metric].iloc[-1]] + list(np.maximum(0, y_forecast - 1.96 * std_err)),
        'upper_bound': [daily_data[metric].iloc[-1]] + list(y_forecast + 1.96 * std_err)
    })
    
    forecast_df = pd.concat([hist_part, forecast_part.iloc[1:]], ignore_index=True)
    return forecast_df

def detect_anomalies(df: pd.DataFrame, metric: str = 'spend', threshold_std: float = 2.0) -> pd.DataFrame:
    """
    Identifies dates where the daily aggregated metric exceeds a standard deviation threshold.
    """
    if df.empty:
        return pd.DataFrame()
        
    daily_data = df.groupby('date')[metric].sum().reset_index().sort_values('date')
    if len(daily_data) < 3:
        return pd.DataFrame()
        
    mean_val = daily_data[metric].mean()
    std_val = daily_data[metric].std()
    
    if std_val == 0.0:
        return pd.DataFrame()
        
    daily_data['z_score'] = (daily_data[metric] - mean_val) / std_val
    anomalies = daily_data[np.abs(daily_data['z_score']) > threshold_std].copy()
    
    return anomalies

def get_correlation_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """
    Computes numerical correlation matrix including derived columns calculated per row.
    """
    if df.empty:
        return pd.DataFrame()
        
    df_calc = df.copy()
    
    # Calculate row-level KPI metrics safely
    df_calc['ctr'] = (df_calc['clicks'] / df_calc['impressions'] * 100.0).fillna(0.0)
    df_calc['cpc'] = (df_calc['spend'] / df_calc['clicks']).fillna(0.0)
    df_calc['cpa'] = (df_calc['spend'] / df_calc['conversions']).fillna(0.0)
    df_calc['roas'] = (df_calc['revenue'] / df_calc['spend']).fillna(0.0)
    
    # Clean infs from division by zero
    df_calc.replace([np.inf, -np.inf], 0.0, inplace=True)
    
    cols = ['impressions', 'clicks', 'spend', 'revenue', 'conversions', 'ctr', 'cpc', 'cpa', 'roas']
    
    # Filter to only columns that are in df
    available_cols = [c for c in cols if c in df_calc.columns]
    
    corr_matrix = df_calc[available_cols].corr().fillna(0.0)
    
    return corr_matrix
