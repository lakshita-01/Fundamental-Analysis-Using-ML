# ML Financial Analysis Project - MVP Implementation

## Overview
Create a Streamlit web application for ML-based financial analysis of Nifty100 companies.

## Core Files to Create (Max 8 files):

1. **app.py** - Main Streamlit application with UI and orchestration
2. **api_client.py** - Handle API calls to fetch financial data
3. **ml_analyzer.py** - Machine learning analysis for pros/cons generation
4. **database.py** - MySQL database operations (simulated with local storage for MVP)
5. **config.py** - Configuration settings and constants
6. **utils.py** - Utility functions for data processing
7. **requirements.txt** - Updated dependencies
8. **sample_data.json** - Sample company data for testing

## Key Features (MVP):
- Fetch financial data from StockTicker API
- ML analysis to categorize insights into pros (>10%) and cons (<10%)
- Display results in real-time on Streamlit interface
- Store analysis results (using local JSON for MVP instead of MySQL)
- Process multiple companies from Nifty100 list

## Implementation Strategy:
- Use Streamlit for the web interface
- Simulate MySQL with local JSON storage for MVP
- Focus on core ML analysis functionality
- Create interactive dashboard for viewing results
- Real-time processing with progress indicators

## API Details:
- Base URL: https://bluemutualfund.in/server/api/company.php
- API Key: ghfkffu6378382826hhdjgk
- Parameters: id={company_id}, api_key={api_key}