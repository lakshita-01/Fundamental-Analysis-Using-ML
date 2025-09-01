"""
Configuration settings for ML Financial Analysis Project
"""

# API Configuration
API_BASE_URL = "https://bluemutualfund.in/server/api/company.php"
API_KEY = "ghfkffu6378382826hhdjgk"

# ML Analysis Thresholds
PROS_THRESHOLD = 10.0  # Values > 10% are considered pros
CONS_THRESHOLD = 10.0  # Values < 10% are considered cons

# Sample Nifty100 Companies for testing
SAMPLE_COMPANIES = [
    "TCS", "HDFCBANK", "DMART", "RELIANCE", "INFY", "ICICIBANK", 
    "KOTAKBANK", "LT", "SBIN", "BHARTIARTL", "ASIANPAINT", "MARUTI",
    "HCLTECH", "AXISBANK", "WIPRO", "ULTRACEMCO", "NESTLEIND", "BAJFINANCE"
]

# Predefined Analysis Templates
PROS_TEMPLATES = [
    "Company is almost debt-free.",
    "Company has reduced debt.",
    "Company has a good return on equity (ROE) track record: {roe}% ROE",
    "Company has been maintaining a healthy dividend payout of {dividend}%",
    "Company has delivered good profit growth of {profit_growth}%",
    "Company's median sales growth is {sales_growth}% of last 10 years"
]

CONS_TEMPLATES = [
    "The company has delivered a poor sales growth of {sales_growth}% over past five years.",
    "Company is not paying out dividend.",
    "Company has a low return on equity of {roe}% over last 3 years.",
    "Company has high debt levels affecting financial stability.",
    "Declining profit margins indicate operational challenges."
]

# Database Configuration (for future MySQL integration)
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "financial_analysis",
    "table": "ml"
}