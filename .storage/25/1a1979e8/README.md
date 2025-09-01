# ML Financial Analysis System

## 🏦 Overview

The **ML Financial Analysis System** is a comprehensive Python-based application that automates financial analysis for Nifty100 companies. It fetches real-time financial data via API, performs machine learning-based analysis, and provides actionable insights through multiple interfaces.

## 🚀 Features

### Core Functionality
- **📊 Real-time Data Fetching**: Integrates with StockTicker API to fetch Balance Sheet, P&L, and Cash Flow data
- **🤖 ML-based Analysis**: Categorizes financial metrics into Pros (>10%) and Cons (<10%) with intelligent insights
- **💾 Dual Storage**: Supports both MySQL database and local JSON storage
- **🌐 Web Interface**: Interactive Streamlit dashboard with multiple analysis views
- **💻 Terminal CLI**: Command-line interface with color-coded output and real-time logging
- **📈 Portfolio Analytics**: Comprehensive portfolio-level analysis and comparisons

### Advanced Features
- **🔄 Batch Processing**: Analyze multiple companies with progress tracking
- **📋 Excel Integration**: Load Nifty100 companies from Excel files
- **🛡️ Error Handling**: Robust retry logic, timeout handling, and comprehensive logging
- **📊 Data Quality Scoring**: Automatic data quality assessment (0-100 scale)
- **🎨 Color-coded CLI**: Green for pros, red for cons, with progress bars
- **📤 Export Capabilities**: CSV export, SQL schema export, and analysis reports

## 🏗️ Architecture

```
ML Financial Analysis System
├── Data Layer
│   ├── Excel Reader (Nifty100 companies)
│   ├── API Client (StockTicker integration)
│   └── Data Processor (cleaning & normalization)
├── Analysis Layer
│   ├── ML Analyzer (pros/cons categorization)
│   └── Scoring Engine (0-100 financial health score)
├── Storage Layer
│   ├── MySQL Manager (production database)
│   └── JSON Storage (development/fallback)
└── Interface Layer
    ├── Streamlit Web App (interactive dashboard)
    └── Terminal CLI (command-line interface)
```

## 📋 Prerequisites

### System Requirements
- Python 3.8+
- MySQL 5.7+ (optional, falls back to JSON storage)
- 4GB RAM minimum
- Internet connection for API access

### Dependencies
```bash
pip install streamlit pandas requests scikit-learn numpy matplotlib seaborn plotly mysql-connector-python
```

## 🚀 Quick Start

### 1. Installation
```bash
# Clone or download the project
cd ml-financial-analysis

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration
Edit `config.py` to set your API credentials and database settings:
```python
API_BASE_URL = "https://bluemutualfund.in/server/api/company.php"
API_KEY = "your_api_key_here"

DB_CONFIG = {
    "host": "localhost",
    "user": "root", 
    "password": "your_password",
    "database": "financial_analysis"
}
```

### 3. Run Web Interface
```bash
streamlit run app.py
```
Access the web interface at `http://localhost:8501`

### 4. Run Terminal CLI
```bash
# Analyze single company
python terminal_cli.py --company TCS

# Analyze multiple companies
python terminal_cli.py --batch TCS HDFCBANK DMART

# Analyze all Nifty100 companies
python terminal_cli.py --all

# Show portfolio summary
python terminal_cli.py --portfolio

# Test system components
python terminal_cli.py --test
```

## 📁 Project Structure

```
ml-financial-analysis/
├── 📄 Core Application Files
│   ├── app.py                     # Main Streamlit web application
│   ├── terminal_cli.py           # Command-line interface
│   └── config.py                 # Configuration settings
├── 🔧 Data Processing Modules  
│   ├── excel_reader.py           # Excel file processing for Nifty100 companies
│   ├── enhanced_api_client.py    # API integration with retry logic
│   ├── data_processor.py         # Data cleaning and normalization
│   └── ml_analyzer.py            # ML analysis and insights generation
├── 💾 Database Modules
│   ├── mysql_manager.py          # MySQL database operations
│   └── database.py               # Local JSON storage (fallback)
├── 🛠️ Utility Modules
│   ├── utils.py                  # Helper functions and formatting
│   └── sample_data.json          # Sample financial data for testing
├── 📋 Configuration & Documentation
│   ├── requirements.txt          # Python dependencies
│   ├── README.md                 # This documentation
│   └── todo.md                   # Development roadmap
└── 📊 Generated Files (Runtime)
    ├── *.log                     # Application logs
    ├── analysis_results.json     # Local analysis storage
    └── processed_*.json          # Processed data exports
```

## 🎯 Usage Guide

### Web Interface Usage

#### 1. Dashboard Overview
- View portfolio statistics and top performers
- Quick access to recent analyses
- Export and data management options

#### 2. Single Company Analysis
- Enter company ID (e.g., TCS, HDFCBANK)
- View comprehensive analysis results
- Export individual company reports

#### 3. Batch Analysis
- Select multiple companies for processing
- Real-time progress tracking
- Configurable API rate limiting

#### 4. Portfolio View
- Compare all analyzed companies
- Interactive charts and metrics
- Performance distribution analysis

### Terminal CLI Usage

#### Basic Commands
```bash
# Single company analysis
python terminal_cli.py --company TCS

# Multiple companies
python terminal_cli.py --batch TCS HDFCBANK DMART RELIANCE

# All Nifty100 companies (with progress bar)
python terminal_cli.py --all

# Portfolio summary with top performers
python terminal_cli.py --portfolio

# System diagnostics
python terminal_cli.py --test
```

#### Interactive Mode
```bash
# Run without arguments for interactive menu
python terminal_cli.py
```

### API Integration

#### Supported Endpoints
- **Base URL**: `https://bluemutualfund.in/server/api/company.php`
- **Parameters**: `id={company_id}&api_key={api_key}`
- **Response**: JSON with financial data

#### Rate Limiting
- Default: 1 request per second
- Configurable delay between requests
- Automatic retry on failures (max 3 attempts)

## 🗄️ Database Schema

### MySQL Table: `ml`
```sql
CREATE TABLE ml (
    id INT AUTO_INCREMENT PRIMARY KEY,
    company_id VARCHAR(50) NOT NULL UNIQUE,
    company_name VARCHAR(255),
    analysis_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    -- Overall Analysis
    overall_score DECIMAL(5,2) DEFAULT 0.00,
    data_quality_score DECIMAL(5,2) DEFAULT 0.00,
    
    -- Financial Metrics  
    roe DECIMAL(8,2) DEFAULT 0.00,
    profit_growth DECIMAL(8,2) DEFAULT 0.00,
    sales_growth DECIMAL(8,2) DEFAULT 0.00,
    dividend_yield DECIMAL(8,2) DEFAULT 0.00,
    debt_to_equity DECIMAL(8,2) DEFAULT 0.00,
    current_ratio DECIMAL(8,2) DEFAULT 0.00,
    
    -- Balance Sheet (in Crores)
    total_assets DECIMAL(15,2) DEFAULT 0.00,
    total_liabilities DECIMAL(15,2) DEFAULT 0.00,
    shareholders_equity DECIMAL(15,2) DEFAULT 0.00,
    
    -- P&L (in Crores)
    revenue DECIMAL(15,2) DEFAULT 0.00,
    net_profit DECIMAL(15,2) DEFAULT 0.00,
    operating_profit DECIMAL(15,2) DEFAULT 0.00,
    profit_margin DECIMAL(8,2) DEFAULT 0.00,
    
    -- Cash Flow (in Crores)
    operating_cash_flow DECIMAL(15,2) DEFAULT 0.00,
    investing_cash_flow DECIMAL(15,2) DEFAULT 0.00,
    financing_cash_flow DECIMAL(15,2) DEFAULT 0.00,
    net_cash_flow DECIMAL(15,2) DEFAULT 0.00,
    
    -- Analysis Results (JSON)
    pros JSON,
    cons JSON,
    processing_notes JSON,
    
    -- Metadata
    raw_data_size INT DEFAULT 0,
    api_response_time DECIMAL(8,3) DEFAULT 0.000,
    
    -- Indexes for performance
    INDEX idx_company_score (company_id, overall_score),
    INDEX idx_analysis_timestamp (analysis_timestamp),
    INDEX idx_overall_score (overall_score DESC)
);
```

## 🔧 Configuration Options

### API Configuration
```python
# config.py
API_BASE_URL = "https://bluemutualfund.in/server/api/company.php"
API_KEY = "your_api_key"
PROS_THRESHOLD = 10.0  # Values > 10% are pros
CONS_THRESHOLD = 10.0  # Values < 10% are cons
```

### Database Configuration
```python
# MySQL settings
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "password",
    "database": "financial_analysis",
    "table": "ml"
}
```

### Analysis Templates
```python
# Customizable insight templates
PROS_TEMPLATES = [
    "Company is almost debt-free.",
    "Company has a good return on equity (ROE) track record: {roe}% ROE",
    "Company has delivered good profit growth of {profit_growth}%"
]

CONS_TEMPLATES = [
    "The company has delivered poor sales growth of {sales_growth}%",
    "Company is not paying out dividend.",
    "Company has high debt levels affecting financial stability."
]
```

## 📊 Sample Output

### Terminal CLI Output
```
╔══════════════════════════════════════════════════════════════════════════════╗
║                     ML FINANCIAL ANALYSIS SYSTEM                             ║
║                          Terminal Interface v1.0                             ║
╚══════════════════════════════════════════════════════════════════════════════╝

[10:30:15] INFO: TCS - Starting analysis
[10:30:16] INFO: TCS - Fetching financial data from API
[10:30:18] ✅ SUCCESS: TCS - Data fetched successfully

============================================================
📊 ANALYSIS RESULT: TCS
============================================================
Overall Score: 85.2/100

📈 Key Metrics:
  • ROE: 25.40%
  • Profit Growth: 18.20%
  • Sales Growth: 15.80%
  • Dividend Yield: 3.20%

✅ Strengths (Pros):
  1. Company has a good return on equity (ROE) track record: 25.4% ROE
  2. Company has delivered good profit growth of 18.2%
  3. Company's median sales growth is 15.8% of last 10 years

❌ Areas of Concern (Cons):
  1. Dividend yield could be higher for better income generation

Data Quality: 92.5/100
============================================================
```

### Web Interface Screenshots
*[Screenshots would be included in actual documentation]*

## 🚨 Error Handling

### API Errors
- **Timeout Handling**: Configurable timeout with retry logic
- **Rate Limiting**: Automatic delays between requests
- **Invalid Response**: JSON validation and error logging
- **Connection Issues**: Graceful fallback and error reporting

### Database Errors
- **Connection Failures**: Automatic fallback to JSON storage
- **Schema Issues**: Auto-creation of tables and indexes
- **Data Validation**: Type checking and constraint validation

### Data Processing Errors
- **Missing Fields**: Intelligent field mapping and defaults
- **Invalid Values**: Range validation and capping
- **Format Issues**: Automatic data type conversion

## 📈 Performance Optimization

### API Performance
- Connection pooling for database operations
- Request session reuse for API calls
- Configurable concurrent processing limits
- Intelligent retry strategies with exponential backoff

### Database Performance
- Optimized indexes for common queries
- Batch insert operations for multiple records
- Connection pooling for concurrent access
- Parameterized queries for security

### Memory Management
- Streaming data processing for large datasets
- Garbage collection optimization
- Efficient data structures for analysis

## 🔒 Security Considerations

### API Security
- Secure API key storage in configuration
- Request validation and sanitization
- Rate limiting to prevent abuse
- HTTPS enforcement for API calls

### Database Security
- Parameterized queries to prevent SQL injection
- Connection encryption (SSL/TLS)
- User privilege management
- Regular backup procedures

## 🧪 Testing

### Unit Tests
```bash
# Test individual components
python -m pytest tests/test_api_client.py
python -m pytest tests/test_ml_analyzer.py
python -m pytest tests/test_database.py
```

### Integration Tests
```bash
# Test system integration
python terminal_cli.py --test
```

### Manual Testing
```bash
# Test with sample data
python terminal_cli.py --company TCS
python terminal_cli.py --batch TCS HDFCBANK
```

## 🐛 Troubleshooting

### Common Issues

#### API Connection Problems
```bash
# Test API connectivity
python terminal_cli.py --test

# Check logs
tail -f api_client.log
```

#### Database Connection Issues
```bash
# Verify MySQL connection
mysql -u root -p -h localhost

# Check database logs
tail -f mysql_operations.log
```

#### Performance Issues
```bash
# Monitor system resources
htop

# Check application logs
tail -f terminal_analysis.log
```

### Log Files
- `api_client.log` - API request/response logs
- `mysql_operations.log` - Database operation logs  
- `terminal_analysis.log` - CLI session logs
- `data_processing.log` - Data cleaning logs
- `nifty100_processing.log` - Excel processing logs

## 🚀 Deployment

### Local Development
```bash
# Install dependencies
pip install -r requirements.txt

# Run web interface
streamlit run app.py

# Run CLI
python terminal_cli.py --test
```

### Production Deployment
```bash
# Set up MySQL database
mysql -u root -p < ml_table_schema.sql

# Configure production settings
export API_KEY="production_api_key"
export DB_PASSWORD="production_password"

# Run with production configuration
streamlit run app.py --server.port 8501
```

### Docker Deployment
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app.py"]
```

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Install development dependencies
4. Make changes and test
5. Submit pull request

### Code Standards
- Follow PEP 8 style guidelines
- Add docstrings to all functions
- Include unit tests for new features
- Update documentation for changes

### Reporting Issues
- Use GitHub issues for bug reports
- Include system information and logs
- Provide steps to reproduce issues
- Suggest potential solutions

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **StockTicker API** for financial data
- **Streamlit** for web interface framework
- **MySQL** for database storage
- **Pandas** for data processing
- **Scikit-learn** for ML capabilities

## 📞 Support

For support and questions:
- 📧 Email: support@financial-analysis.com
- 📖 Documentation: [Project Wiki](link-to-wiki)
- 🐛 Issues: [GitHub Issues](link-to-issues)
- 💬 Discussions: [GitHub Discussions](link-to-discussions)

---

**Version**: 1.0.0  
**Last Updated**: December 2024  
**Maintainer**: ML Financial Analysis Team