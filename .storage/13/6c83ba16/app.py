"""
ML Financial Analysis Project - Streamlit Web Application
Main application for fetching, analyzing, and displaying financial data
"""

import streamlit as st
import pandas as pd
import time
from typing import Dict, Any, List
import json

# Import custom modules
from api_client import FinancialDataAPI
from ml_analyzer import FinancialMLAnalyzer
from database import DatabaseManager
from utils import (
    format_percentage, get_score_color, display_pros_cons,
    create_comparison_chart, export_analysis_report,
    get_sample_companies_list, calculate_portfolio_metrics
)
from config import SAMPLE_COMPANIES

# Page configuration
st.set_page_config(
    page_title="ML Financial Analysis",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'analysis_results' not in st.session_state:
    st.session_state.analysis_results = {}
if 'processing_status' not in st.session_state:
    st.session_state.processing_status = {}

def main():
    """Main application function"""
    
    # Title and description
    st.title("🏦 ML Financial Analysis Dashboard")
    st.markdown("""
    **Automated Financial Analysis using Machine Learning**
    
    This application fetches financial data from the StockTicker API, performs ML analysis to generate insights, 
    and displays real-time results with pros/cons categorization for Nifty100 companies.
    """)
    
    # Initialize components
    api_client = FinancialDataAPI()
    ml_analyzer = FinancialMLAnalyzer()
    db_manager = DatabaseManager()
    
    # Sidebar navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox(
        "Choose a page:",
        ["🏠 Dashboard", "🔍 Single Company Analysis", "📊 Batch Analysis", "📈 Portfolio View", "⚙️ Settings"]
    )
    
    if page == "🏠 Dashboard":
        show_dashboard(db_manager)
    elif page == "🔍 Single Company Analysis":
        show_single_analysis(api_client, ml_analyzer, db_manager)
    elif page == "📊 Batch Analysis":
        show_batch_analysis(api_client, ml_analyzer, db_manager)
    elif page == "📈 Portfolio View":
        show_portfolio_view(db_manager)
    elif page == "⚙️ Settings":
        show_settings(api_client, db_manager)

def show_dashboard(db_manager: DatabaseManager):
    """Display main dashboard with summary statistics"""
    
    st.header("📊 Dashboard Overview")
    
    # Load existing analyses
    summary = db_manager.get_companies_summary()
    
    # Display key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Total Companies Analyzed",
            value=summary.get('total_companies', 0)
        )
    
    with col2:
        avg_score = summary.get('avg_score', 0)
        st.metric(
            label="Average Score",
            value=f"{avg_score:.1f}/100",
            delta=None
        )
    
    with col3:
        top_performers = summary.get('top_performers', [])
        st.metric(
            label="Top Performer",
            value=top_performers[0]['company_id'] if top_performers else "None",
            delta=f"{top_performers[0]['score']:.1f}" if top_performers else None
        )
    
    with col4:
        last_updated = summary.get('last_updated', 'Never')
        if last_updated and last_updated != 'Never':
            last_updated = last_updated.split('T')[0]  # Show only date
        st.metric(
            label="Last Updated",
            value=last_updated
        )
    
    # Recent analyses
    if summary.get('total_companies', 0) > 0:
        st.subheader("🏆 Top Performing Companies")
        
        top_performers = summary.get('top_performers', [])
        if top_performers:
            df_top = pd.DataFrame(top_performers)
            df_top.columns = ['Company', 'Score']
            df_top['Score'] = df_top['Score'].round(1)
            st.dataframe(df_top, use_container_width=True)
        
        # Quick actions
        st.subheader("🚀 Quick Actions")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🔄 Refresh Data", use_container_width=True):
                st.rerun()
        
        with col2:
            if st.button("📥 Export All Data", use_container_width=True):
                if db_manager.export_to_csv():
                    st.success("Data exported to financial_analysis_export.csv")
                else:
                    st.error("Failed to export data")
        
        with col3:
            if st.button("🗑️ Clear All Data", use_container_width=True):
                if st.session_state.get('confirm_clear', False):
                    db_manager.clear_all_data()
                    st.session_state.analysis_results = {}
                    st.success("All data cleared!")
                    st.session_state.confirm_clear = False
                    st.rerun()
                else:
                    st.session_state.confirm_clear = True
                    st.warning("Click again to confirm deletion of all data")
    else:
        st.info("No analysis data available. Start by analyzing some companies!")
        
        # Sample companies quick start
        st.subheader("🚀 Quick Start")
        st.write("Try analyzing these sample companies:")
        
        sample_companies = SAMPLE_COMPANIES[:6]  # Show first 6
        cols = st.columns(3)
        
        for i, company in enumerate(sample_companies):
            with cols[i % 3]:
                if st.button(f"Analyze {company}", key=f"quick_{company}"):
                    st.session_state.selected_company = company
                    st.switch_page("🔍 Single Company Analysis")

def show_single_analysis(api_client: FinancialDataAPI, ml_analyzer: FinancialMLAnalyzer, db_manager: DatabaseManager):
    """Display single company analysis interface"""
    
    st.header("🔍 Single Company Analysis")
    
    # Company selection
    col1, col2 = st.columns([3, 1])
    
    with col1:
        company_id = st.text_input(
            "Enter Company ID (e.g., TCS, HDFCBANK, DMART):",
            value=st.session_state.get('selected_company', ''),
            placeholder="Company ID"
        ).upper()
    
    with col2:
        st.write("**Sample Companies:**")
        selected_sample = st.selectbox(
            "Quick Select:",
            [""] + SAMPLE_COMPANIES[:10],
            key="sample_selector"
        )
        if selected_sample:
            company_id = selected_sample
    
    if st.button("🔍 Analyze Company", disabled=not company_id):
        if company_id:
            analyze_single_company(company_id, api_client, ml_analyzer, db_manager)
    
    # Display existing analysis if available
    if company_id:
        existing_analysis = db_manager.get_analysis_by_company(company_id)
        if existing_analysis:
            st.subheader(f"📊 Analysis Results for {company_id}")
            display_company_analysis(existing_analysis)

def analyze_single_company(company_id: str, api_client: FinancialDataAPI, ml_analyzer: FinancialMLAnalyzer, db_manager: DatabaseManager):
    """Analyze a single company"""
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # Step 1: Fetch data
        status_text.text("Fetching financial data...")
        progress_bar.progress(25)
        
        company_data = api_client.fetch_company_data(company_id)
        
        if not company_data:
            st.error(f"Failed to fetch data for {company_id}. Please check the company ID and try again.")
            return
        
        # Step 2: Analyze data
        status_text.text("Performing ML analysis...")
        progress_bar.progress(50)
        
        analysis_result = ml_analyzer.analyze_company(company_data)
        
        # Step 3: Store results
        status_text.text("Storing results...")
        progress_bar.progress(75)
        
        if db_manager.store_analysis(analysis_result):
            st.session_state.analysis_results[company_id] = analysis_result
        
        # Step 4: Complete
        progress_bar.progress(100)
        status_text.text("Analysis complete!")
        
        time.sleep(1)
        progress_bar.empty()
        status_text.empty()
        
        # Display results
        st.success(f"✅ Successfully analyzed {company_id}")
        display_company_analysis(analysis_result)
        
    except Exception as e:
        st.error(f"Error analyzing {company_id}: {str(e)}")
        progress_bar.empty()
        status_text.empty()

def show_batch_analysis(api_client: FinancialDataAPI, ml_analyzer: FinancialMLAnalyzer, db_manager: DatabaseManager):
    """Display batch analysis interface"""
    
    st.header("📊 Batch Analysis")
    
    # Batch options
    st.subheader("Select Companies for Analysis")
    
    analysis_option = st.radio(
        "Choose analysis method:",
        ["Sample Companies (Fast)", "Custom Company List", "All Nifty100 (Slow)"]
    )
    
    companies_to_analyze = []
    
    if analysis_option == "Sample Companies (Fast)":
        selected_companies = st.multiselect(
            "Select companies to analyze:",
            SAMPLE_COMPANIES,
            default=SAMPLE_COMPANIES[:5]
        )
        companies_to_analyze = selected_companies
        
    elif analysis_option == "Custom Company List":
        custom_input = st.text_area(
            "Enter company IDs (one per line):",
            placeholder="TCS\nHDFCBANK\nDMART\n..."
        )
        if custom_input:
            companies_to_analyze = [line.strip().upper() for line in custom_input.split('\n') if line.strip()]
            
    elif analysis_option == "All Nifty100 (Slow)":
        st.warning("⚠️ This will analyze all Nifty100 companies and may take several minutes due to API rate limits.")
        companies_to_analyze = SAMPLE_COMPANIES  # For MVP, use sample companies
    
    # Display selected companies
    if companies_to_analyze:
        st.write(f"**Selected {len(companies_to_analyze)} companies:**")
        st.write(", ".join(companies_to_analyze))
        
        # Analysis settings
        col1, col2 = st.columns(2)
        with col1:
            api_delay = st.slider("API Delay (seconds):", 0.5, 5.0, 1.0, 0.5)
        with col2:
            max_companies = st.number_input("Max companies to process:", 1, len(companies_to_analyze), min(10, len(companies_to_analyze)))
        
        # Start batch analysis
        if st.button("🚀 Start Batch Analysis", type="primary"):
            run_batch_analysis(companies_to_analyze[:max_companies], api_client, ml_analyzer, db_manager, api_delay)

def run_batch_analysis(companies: List[str], api_client: FinancialDataAPI, ml_analyzer: FinancialMLAnalyzer, db_manager: DatabaseManager, delay: float):
    """Run batch analysis for multiple companies"""
    
    st.subheader("🔄 Processing Companies...")
    
    # Progress tracking
    progress_bar = st.progress(0)
    status_text = st.empty()
    results_container = st.container()
    
    successful_analyses = 0
    failed_companies = []
    
    for i, company_id in enumerate(companies):
        try:
            # Update progress
            progress = (i + 1) / len(companies)
            progress_bar.progress(progress)
            status_text.text(f"Processing {company_id} ({i+1}/{len(companies)})")
            
            # Fetch and analyze
            company_data = api_client.fetch_company_data(company_id)
            
            if company_data:
                analysis_result = ml_analyzer.analyze_company(company_data)
                
                if db_manager.store_analysis(analysis_result):
                    st.session_state.analysis_results[company_id] = analysis_result
                    successful_analyses += 1
                    
                    # Show real-time results
                    with results_container:
                        st.success(f"✅ {company_id} - Score: {analysis_result.get('overall_score', 0):.1f}/100")
                else:
                    failed_companies.append(company_id)
            else:
                failed_companies.append(company_id)
                with results_container:
                    st.error(f"❌ {company_id} - Failed to fetch data")
            
            # Rate limiting
            if i < len(companies) - 1:
                time.sleep(delay)
                
        except Exception as e:
            failed_companies.append(company_id)
            with results_container:
                st.error(f"❌ {company_id} - Error: {str(e)}")
    
    # Final results
    progress_bar.progress(1.0)
    status_text.text("Batch analysis complete!")
    
    st.subheader("📊 Batch Analysis Summary")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Successful", successful_analyses)
    with col2:
        st.metric("Failed", len(failed_companies))
    with col3:
        st.metric("Success Rate", f"{(successful_analyses/len(companies)*100):.1f}%")
    
    if failed_companies:
        st.warning(f"Failed to analyze: {', '.join(failed_companies)}")

def show_portfolio_view(db_manager: DatabaseManager):
    """Display portfolio analysis view"""
    
    st.header("📈 Portfolio Analysis")
    
    # Load all analyses
    all_analyses = db_manager.load_all_analyses()
    
    if not all_analyses:
        st.info("No analysis data available. Please analyze some companies first.")
        return
    
    # Convert to dictionary format
    analyses_dict = {analysis['company_id']: analysis for analysis in all_analyses}
    
    # Portfolio metrics
    portfolio_metrics = calculate_portfolio_metrics(analyses_dict)
    
    st.subheader("📊 Portfolio Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Companies", portfolio_metrics.get('total_companies', 0))
    with col2:
        st.metric("Average Score", f"{portfolio_metrics.get('avg_score', 0):.1f}")
    with col3:
        st.metric("Best Score", f"{portfolio_metrics.get('max_score', 0):.1f}")
    with col4:
        st.metric("Worst Score", f"{portfolio_metrics.get('min_score', 0):.1f}")
    
    # Performance distribution
    st.subheader("🎯 Performance Distribution")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            "High Performers (80+)",
            portfolio_metrics.get('high_performers', 0),
            delta=f"{portfolio_metrics.get('high_performers', 0)/portfolio_metrics.get('total_companies', 1)*100:.1f}%"
        )
    with col2:
        st.metric(
            "Medium Performers (60-80)",
            portfolio_metrics.get('medium_performers', 0),
            delta=f"{portfolio_metrics.get('medium_performers', 0)/portfolio_metrics.get('total_companies', 1)*100:.1f}%"
        )
    with col3:
        st.metric(
            "Low Performers (<60)",
            portfolio_metrics.get('low_performers', 0),
            delta=f"{portfolio_metrics.get('low_performers', 0)/portfolio_metrics.get('total_companies', 1)*100:.1f}%"
        )
    
    # Comparison charts
    st.subheader("📊 Metric Comparisons")
    
    metric_options = ['overall_score', 'roe', 'profit_growth', 'sales_growth', 'dividend_yield']
    selected_metric = st.selectbox("Select metric to compare:", metric_options)
    
    if selected_metric == 'overall_score':
        # Create score comparison
        scores_data = [(analysis['company_id'], analysis.get('overall_score', 0)) for analysis in all_analyses]
        scores_df = pd.DataFrame(scores_data, columns=['Company', 'Overall Score'])
        scores_df = scores_df.sort_values('Overall Score', ascending=False)
        
        st.bar_chart(scores_df.set_index('Company'))
    else:
        create_comparison_chart(analyses_dict, selected_metric)
    
    # Detailed table
    st.subheader("📋 Detailed Analysis Table")
    
    # Prepare data for table
    table_data = []
    for analysis in all_analyses:
        metrics = analysis.get('metrics', {})
        row = {
            'Company': analysis['company_id'],
            'Score': analysis.get('overall_score', 0),
            'ROE (%)': metrics.get('roe', 0),
            'Profit Growth (%)': metrics.get('profit_growth', 0),
            'Sales Growth (%)': metrics.get('sales_growth', 0),
            'Dividend Yield (%)': metrics.get('dividend_yield', 0),
            'Pros Count': len(analysis.get('pros', [])),
            'Cons Count': len(analysis.get('cons', []))
        }
        table_data.append(row)
    
    if table_data:
        df = pd.DataFrame(table_data)
        df = df.sort_values('Score', ascending=False)
        st.dataframe(df, use_container_width=True)

def show_settings(api_client: FinancialDataAPI, db_manager: DatabaseManager):
    """Display settings and configuration"""
    
    st.header("⚙️ Settings & Configuration")
    
    # API Settings
    st.subheader("🔌 API Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.code("API Base URL:\nhttps://bluemutualfund.in/server/api/company.php")
        
    with col2:
        if st.button("🧪 Test API Connection"):
            with st.spinner("Testing API connection..."):
                if api_client.test_api_connection():
                    st.success("✅ API connection successful!")
                else:
                    st.error("❌ API connection failed!")
    
    # Database Settings
    st.subheader("💾 Database Configuration")
    
    analyses_count = len(db_manager.load_all_analyses())
    st.info(f"Currently storing {analyses_count} company analyses in local JSON storage.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📊 View Storage Info"):
            import os
            if os.path.exists(db_manager.storage_file):
                file_size = os.path.getsize(db_manager.storage_file)
                st.write(f"Storage file: {db_manager.storage_file}")
                st.write(f"File size: {file_size} bytes")
                st.write(f"Total analyses: {analyses_count}")
            else:
                st.write("No storage file found.")
    
    with col2:
        if st.button("🔄 Backup Data"):
            import shutil
            from datetime import datetime
            
            backup_name = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            try:
                shutil.copy(db_manager.storage_file, backup_name)
                st.success(f"✅ Data backed up to {backup_name}")
            except Exception as e:
                st.error(f"❌ Backup failed: {str(e)}")
    
    # Application Info
    st.subheader("ℹ️ Application Information")
    
    st.markdown("""
    **ML Financial Analysis Dashboard v1.0**
    
    **Features:**
    - Real-time financial data fetching from StockTicker API
    - Machine learning-based analysis with pros/cons categorization
    - Interactive dashboard with portfolio view
    - Batch processing for multiple companies
    - Local data storage with export capabilities
    
    **Tech Stack:**
    - Frontend: Streamlit
    - Backend: Python with Pandas, Requests, Scikit-learn
    - Storage: Local JSON (MySQL ready for production)
    
    **API Information:**
    - Base URL: https://bluemutualfund.in/server/api/company.php
    - Rate Limiting: Recommended 1-2 seconds between calls
    - Supported Companies: Nifty100 companies
    """)

def display_company_analysis(analysis: Dict[str, Any]):
    """Display detailed analysis for a company"""
    
    company_id = analysis.get('company_id', 'Unknown')
    overall_score = analysis.get('overall_score', 0)
    metrics = analysis.get('metrics', {})
    pros = analysis.get('pros', [])
    cons = analysis.get('cons', [])
    
    # Overall score with color
    score_color = get_score_color(overall_score)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown(f"### Overall Financial Health Score")
    with col2:
        st.markdown(f"<h2 style='color: {score_color}; text-align: right;'>{overall_score:.1f}/100</h2>", unsafe_allow_html=True)
    
    # Key metrics
    st.subheader("📊 Key Financial Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("ROE", format_percentage(metrics.get('roe', 0)))
    with col2:
        st.metric("Profit Growth", format_percentage(metrics.get('profit_growth', 0)))
    with col3:
        st.metric("Sales Growth", format_percentage(metrics.get('sales_growth', 0)))
    with col4:
        st.metric("Dividend Yield", format_percentage(metrics.get('dividend_yield', 0)))
    
    # Pros and Cons
    st.subheader("🎯 Analysis Insights")
    display_pros_cons(pros, cons)
    
    # Export option
    if st.button(f"📄 Export {company_id} Report"):
        report = export_analysis_report(analysis, company_id)
        st.download_button(
            label="Download Report",
            data=report,
            file_name=f"{company_id}_financial_analysis.txt",
            mime="text/plain"
        )

if __name__ == "__main__":
    main()