"""
Utility functions for the ML Financial Analysis Project
"""

import json
import pandas as pd
from typing import Dict, List, Any, Optional
import streamlit as st

def format_currency(amount: float, currency: str = "₹") -> str:
    """
    Format number as currency
    
    Args:
        amount (float): Amount to format
        currency (str): Currency symbol
        
    Returns:
        Formatted currency string
    """
    if amount >= 10000000:  # 1 crore
        return f"{currency}{amount/10000000:.2f} Cr"
    elif amount >= 100000:  # 1 lakh
        return f"{currency}{amount/100000:.2f} L"
    elif amount >= 1000:  # 1 thousand
        return f"{currency}{amount/1000:.2f} K"
    else:
        return f"{currency}{amount:.2f}"

def format_percentage(value: float, decimal_places: int = 2) -> str:
    """
    Format number as percentage
    
    Args:
        value (float): Value to format
        decimal_places (int): Number of decimal places
        
    Returns:
        Formatted percentage string
    """
    return f"{value:.{decimal_places}f}%"

def get_score_color(score: float) -> str:
    """
    Get color based on score value
    
    Args:
        score (float): Score value (0-100)
        
    Returns:
        Color string for Streamlit
    """
    if score >= 80:
        return "green"
    elif score >= 60:
        return "orange"
    else:
        return "red"

def create_metric_card(title: str, value: str, delta: Optional[str] = None) -> None:
    """
    Create a metric card in Streamlit
    
    Args:
        title (str): Metric title
        value (str): Metric value
        delta (str, optional): Delta value
    """
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.metric(
            label=title,
            value=value,
            delta=delta
        )

def display_pros_cons(pros: List[str], cons: List[str]) -> None:
    """
    Display pros and cons in a formatted way
    
    Args:
        pros (List[str]): List of pros
        cons (List[str]): List of cons
    """
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("✅ Pros")
        if pros:
            for i, pro in enumerate(pros, 1):
                st.write(f"{i}. {pro}")
        else:
            st.write("No significant pros identified.")
    
    with col2:
        st.subheader("❌ Cons")
        if cons:
            for i, con in enumerate(cons, 1):
                st.write(f"{i}. {con}")
        else:
            st.write("No significant cons identified.")

def create_comparison_chart(companies_data: Dict[str, Any], metric: str) -> None:
    """
    Create comparison chart for multiple companies
    
    Args:
        companies_data (Dict): Dictionary of company analysis data
        metric (str): Metric to compare
    """
    if not companies_data:
        st.write("No data available for comparison.")
        return
    
    # Prepare data for chart
    chart_data = []
    
    for company_id, analysis in companies_data.items():
        metrics = analysis.get('metrics', {})
        value = metrics.get(metric, 0)
        
        chart_data.append({
            'Company': company_id,
            metric.replace('_', ' ').title(): value
        })
    
    if chart_data:
        df = pd.DataFrame(chart_data)
        st.bar_chart(df.set_index('Company'))
    else:
        st.write(f"No {metric} data available for comparison.")

def export_analysis_report(analysis_data: Dict[str, Any], company_id: str) -> str:
    """
    Generate a formatted analysis report
    
    Args:
        analysis_data (Dict): Analysis data for a company
        company_id (str): Company identifier
        
    Returns:
        Formatted report string
    """
    report = f"""
# Financial Analysis Report: {company_id}

## Overall Score: {analysis_data.get('overall_score', 0)}/100

## Key Metrics:
"""
    
    metrics = analysis_data.get('metrics', {})
    for metric, value in metrics.items():
        if metric in ['roe', 'profit_growth', 'sales_growth', 'dividend_yield']:
            report += f"- {metric.replace('_', ' ').title()}: {format_percentage(value)}\n"
        else:
            report += f"- {metric.replace('_', ' ').title()}: {value:.2f}\n"
    
    report += "\n## Strengths (Pros):\n"
    pros = analysis_data.get('pros', [])
    for i, pro in enumerate(pros, 1):
        report += f"{i}. {pro}\n"
    
    report += "\n## Areas of Concern (Cons):\n"
    cons = analysis_data.get('cons', [])
    for i, con in enumerate(cons, 1):
        report += f"{i}. {con}\n"
    
    report += f"\n## Analysis Date: {analysis_data.get('analysis_timestamp', 'N/A')}\n"
    
    return report

def validate_company_id(company_id: str) -> bool:
    """
    Validate company ID format
    
    Args:
        company_id (str): Company identifier to validate
        
    Returns:
        bool: True if valid, False otherwise
    """
    if not company_id:
        return False
    
    # Basic validation - alphanumeric, no spaces, reasonable length
    return (company_id.isalnum() and 
            len(company_id) >= 2 and 
            len(company_id) <= 20)

def get_sample_companies_list() -> List[str]:
    """
    Get list of sample Nifty100 companies
    
    Returns:
        List of company identifiers
    """
    from config import SAMPLE_COMPANIES
    return SAMPLE_COMPANIES

def calculate_portfolio_metrics(analyses: Dict[str, Any]) -> Dict[str, float]:
    """
    Calculate portfolio-level metrics from multiple company analyses
    
    Args:
        analyses (Dict): Dictionary of company analyses
        
    Returns:
        Portfolio metrics dictionary
    """
    if not analyses:
        return {}
    
    scores = [analysis.get('overall_score', 0) for analysis in analyses.values()]
    
    portfolio_metrics = {
        'avg_score': sum(scores) / len(scores) if scores else 0,
        'max_score': max(scores) if scores else 0,
        'min_score': min(scores) if scores else 0,
        'total_companies': len(analyses),
        'high_performers': len([s for s in scores if s >= 80]),
        'medium_performers': len([s for s in scores if 60 <= s < 80]),
        'low_performers': len([s for s in scores if s < 60])
    }
    
    return portfolio_metrics

def load_nifty100_companies() -> List[str]:
    """
    Load Nifty100 companies list
    In a real implementation, this would read from the Excel file
    
    Returns:
        List of company identifiers
    """
    # For MVP, return sample companies
    # In production, this would parse the actual Nifty100Companies Excel file
    return get_sample_companies_list()