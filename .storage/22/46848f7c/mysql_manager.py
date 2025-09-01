"""
MySQL Database Integration Module
Handles database operations for storing ML analysis results
"""

import mysql.connector
from mysql.connector import Error, pooling
import logging
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
import json
from contextlib import contextmanager

from config import DB_CONFIG

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('mysql_operations.log'),
        logging.StreamHandler()
    ]
)

class MySQLManager:
    def __init__(self, config: Dict[str, str] = None):
        """
        Initialize MySQL manager with connection pooling
        
        Args:
            config (Dict): Database configuration
        """
        self.config = config or DB_CONFIG
        self.logger = logging.getLogger(__name__)
        self.connection_pool = None
        
        # Initialize connection pool
        self._create_connection_pool()
        
        # Ensure database and tables exist
        self._initialize_database()
    
    def _create_connection_pool(self):
        """Create MySQL connection pool for better performance"""
        try:
            pool_config = {
                'pool_name': 'financial_analysis_pool',
                'pool_size': 5,
                'pool_reset_session': True,
                'host': self.config['host'],
                'user': self.config['user'],
                'password': self.config['password'],
                'database': self.config['database'],
                'autocommit': True,
                'charset': 'utf8mb4',
                'collation': 'utf8mb4_unicode_ci'
            }
            
            self.connection_pool = mysql.connector.pooling.MySQLConnectionPool(**pool_config)
            self.logger.info("MySQL connection pool created successfully")
            
        except Error as e:
            self.logger.error(f"Error creating connection pool: {str(e)}")
            self.connection_pool = None
    
    @contextmanager
    def get_connection(self):
        """
        Context manager for database connections
        
        Yields:
            mysql.connector.connection: Database connection
        """
        connection = None
        try:
            if self.connection_pool:
                connection = self.connection_pool.get_connection()
            else:
                connection = mysql.connector.connect(**self.config)
            
            yield connection
            
        except Error as e:
            self.logger.error(f"Database connection error: {str(e)}")
            if connection:
                connection.rollback()
            raise
        finally:
            if connection and connection.is_connected():
                connection.close()
    
    def _initialize_database(self):
        """Initialize database and create tables if they don't exist"""
        try:
            with self.get_connection() as connection:
                cursor = connection.cursor()
                
                # Create database if it doesn't exist
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.config['database']}")
                cursor.execute(f"USE {self.config['database']}")
                
                # Create ml table with comprehensive schema
                create_table_query = """
                CREATE TABLE IF NOT EXISTS ml (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    company_id VARCHAR(50) NOT NULL,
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
                    
                    -- Indexes
                    UNIQUE KEY unique_company (company_id),
                    INDEX idx_company_score (company_id, overall_score),
                    INDEX idx_analysis_timestamp (analysis_timestamp),
                    INDEX idx_overall_score (overall_score DESC)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """
                
                cursor.execute(create_table_query)
                connection.commit()
                
                self.logger.info("Database and tables initialized successfully")
                
        except Error as e:
            self.logger.error(f"Error initializing database: {str(e)}")
            raise
    
    def store_analysis_result(self, analysis_data: Dict[str, Any]) -> bool:
        """
        Store ML analysis result in database
        
        Args:
            analysis_data (Dict): Complete analysis result from ML analyzer
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            with self.get_connection() as connection:
                cursor = connection.cursor()
                
                # Extract data from analysis result
                company_id = analysis_data.get('company_id', '')
                company_name = analysis_data.get('company_name', company_id)
                
                # Overall metrics
                overall_score = analysis_data.get('overall_score', 0)
                data_quality_score = analysis_data.get('data_quality_score', 0)
                
                # Financial ratios
                ratios = analysis_data.get('ratios', {})
                metrics = analysis_data.get('metrics', ratios)  # Fallback to metrics if ratios not found
                
                # Balance sheet data
                balance_sheet = analysis_data.get('balance_sheet', {})
                
                # P&L data
                profit_loss = analysis_data.get('profit_loss', {})
                
                # Cash flow data
                cash_flow = analysis_data.get('cash_flow', {})
                
                # Analysis results
                pros = json.dumps(analysis_data.get('pros', []))
                cons = json.dumps(analysis_data.get('cons', []))
                processing_notes = json.dumps(analysis_data.get('processing_notes', []))
                
                # Metadata
                raw_data_size = analysis_data.get('raw_data_size', 0)
                api_response_time = analysis_data.get('api_response_time', 0)
                
                # Use INSERT ... ON DUPLICATE KEY UPDATE for upsert functionality
                insert_query = """
                INSERT INTO ml (
                    company_id, company_name, overall_score, data_quality_score,
                    roe, profit_growth, sales_growth, dividend_yield, debt_to_equity, current_ratio,
                    total_assets, total_liabilities, shareholders_equity,
                    revenue, net_profit, operating_profit, profit_margin,
                    operating_cash_flow, investing_cash_flow, financing_cash_flow, net_cash_flow,
                    pros, cons, processing_notes, raw_data_size, api_response_time
                ) VALUES (
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s
                ) ON DUPLICATE KEY UPDATE
                    company_name = VALUES(company_name),
                    overall_score = VALUES(overall_score),
                    data_quality_score = VALUES(data_quality_score),
                    roe = VALUES(roe),
                    profit_growth = VALUES(profit_growth),
                    sales_growth = VALUES(sales_growth),
                    dividend_yield = VALUES(dividend_yield),
                    debt_to_equity = VALUES(debt_to_equity),
                    current_ratio = VALUES(current_ratio),
                    total_assets = VALUES(total_assets),
                    total_liabilities = VALUES(total_liabilities),
                    shareholders_equity = VALUES(shareholders_equity),
                    revenue = VALUES(revenue),
                    net_profit = VALUES(net_profit),
                    operating_profit = VALUES(operating_profit),
                    profit_margin = VALUES(profit_margin),
                    operating_cash_flow = VALUES(operating_cash_flow),
                    investing_cash_flow = VALUES(investing_cash_flow),
                    financing_cash_flow = VALUES(financing_cash_flow),
                    net_cash_flow = VALUES(net_cash_flow),
                    pros = VALUES(pros),
                    cons = VALUES(cons),
                    processing_notes = VALUES(processing_notes),
                    raw_data_size = VALUES(raw_data_size),
                    api_response_time = VALUES(api_response_time),
                    updated_at = CURRENT_TIMESTAMP
                """
                
                # Prepare values tuple
                values = (
                    company_id, company_name, overall_score, data_quality_score,
                    metrics.get('roe', 0), metrics.get('profit_growth', 0), 
                    metrics.get('sales_growth', 0), metrics.get('dividend_yield', 0),
                    metrics.get('debt_to_equity', 0), metrics.get('current_ratio', 0),
                    balance_sheet.get('total_assets', 0), balance_sheet.get('total_liabilities', 0),
                    balance_sheet.get('shareholders_equity', 0),
                    profit_loss.get('revenue', 0), profit_loss.get('net_profit', 0),
                    profit_loss.get('operating_profit', 0), profit_loss.get('profit_margin', 0),
                    cash_flow.get('operating_cash_flow', 0), cash_flow.get('investing_cash_flow', 0),
                    cash_flow.get('financing_cash_flow', 0), cash_flow.get('net_cash_flow', 0),
                    pros, cons, processing_notes, raw_data_size, api_response_time
                )
                
                cursor.execute(insert_query, values)
                connection.commit()
                
                self.logger.info(f"Successfully stored analysis for {company_id}")
                return True
                
        except Error as e:
            self.logger.error(f"Error storing analysis for {analysis_data.get('company_id', 'Unknown')}: {str(e)}")
            return False
        except Exception as e:
            self.logger.error(f"Unexpected error storing analysis: {str(e)}")
            return False
    
    def get_company_analysis(self, company_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve analysis result for a specific company
        
        Args:
            company_id (str): Company identifier
            
        Returns:
            Dict or None: Analysis data if found
        """
        try:
            with self.get_connection() as connection:
                cursor = connection.cursor(dictionary=True)
                
                query = "SELECT * FROM ml WHERE company_id = %s"
                cursor.execute(query, (company_id,))
                
                result = cursor.fetchone()
                
                if result:
                    # Parse JSON fields
                    result['pros'] = json.loads(result['pros']) if result['pros'] else []
                    result['cons'] = json.loads(result['cons']) if result['cons'] else []
                    result['processing_notes'] = json.loads(result['processing_notes']) if result['processing_notes'] else []
                    
                    self.logger.info(f"Retrieved analysis for {company_id}")
                    return result
                else:
                    self.logger.info(f"No analysis found for {company_id}")
                    return None
                    
        except Error as e:
            self.logger.error(f"Error retrieving analysis for {company_id}: {str(e)}")
            return None
    
    def get_all_analyses(self, limit: int = 100, order_by: str = 'overall_score DESC') -> List[Dict[str, Any]]:
        """
        Retrieve all analysis results
        
        Args:
            limit (int): Maximum number of results
            order_by (str): SQL ORDER BY clause
            
        Returns:
            List of analysis dictionaries
        """
        try:
            with self.get_connection() as connection:
                cursor = connection.cursor(dictionary=True)
                
                query = f"SELECT * FROM ml ORDER BY {order_by} LIMIT %s"
                cursor.execute(query, (limit,))
                
                results = cursor.fetchall()
                
                # Parse JSON fields for each result
                for result in results:
                    result['pros'] = json.loads(result['pros']) if result['pros'] else []
                    result['cons'] = json.loads(result['cons']) if result['cons'] else []
                    result['processing_notes'] = json.loads(result['processing_notes']) if result['processing_notes'] else []
                
                self.logger.info(f"Retrieved {len(results)} analysis results")
                return results
                
        except Error as e:
            self.logger.error(f"Error retrieving all analyses: {str(e)}")
            return []
    
    def get_top_performers(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get top performing companies by overall score
        
        Args:
            limit (int): Number of top performers to return
            
        Returns:
            List of top performer dictionaries
        """
        try:
            with self.get_connection() as connection:
                cursor = connection.cursor(dictionary=True)
                
                query = """
                SELECT company_id, company_name, overall_score, roe, profit_growth, 
                       sales_growth, analysis_timestamp
                FROM ml 
                WHERE overall_score > 0 
                ORDER BY overall_score DESC 
                LIMIT %s
                """
                
                cursor.execute(query, (limit,))
                results = cursor.fetchall()
                
                self.logger.info(f"Retrieved {len(results)} top performers")
                return results
                
        except Error as e:
            self.logger.error(f"Error retrieving top performers: {str(e)}")
            return []
    
    def get_portfolio_statistics(self) -> Dict[str, Any]:
        """
        Get portfolio-level statistics
        
        Returns:
            Dict with portfolio statistics
        """
        try:
            with self.get_connection() as connection:
                cursor = connection.cursor(dictionary=True)
                
                # Basic statistics
                stats_query = """
                SELECT 
                    COUNT(*) as total_companies,
                    AVG(overall_score) as avg_score,
                    MAX(overall_score) as max_score,
                    MIN(overall_score) as min_score,
                    AVG(roe) as avg_roe,
                    AVG(profit_growth) as avg_profit_growth,
                    AVG(sales_growth) as avg_sales_growth,
                    SUM(CASE WHEN overall_score >= 80 THEN 1 ELSE 0 END) as high_performers,
                    SUM(CASE WHEN overall_score >= 60 AND overall_score < 80 THEN 1 ELSE 0 END) as medium_performers,
                    SUM(CASE WHEN overall_score < 60 THEN 1 ELSE 0 END) as low_performers
                FROM ml
                WHERE overall_score > 0
                """
                
                cursor.execute(stats_query)
                stats = cursor.fetchone()
                
                # Recent updates
                recent_query = """
                SELECT company_id, overall_score, updated_at
                FROM ml 
                ORDER BY updated_at DESC 
                LIMIT 5
                """
                
                cursor.execute(recent_query)
                recent_updates = cursor.fetchall()
                
                portfolio_stats = {
                    'summary': stats,
                    'recent_updates': recent_updates,
                    'last_updated': datetime.now().isoformat()
                }
                
                self.logger.info("Retrieved portfolio statistics")
                return portfolio_stats
                
        except Error as e:
            self.logger.error(f"Error retrieving portfolio statistics: {str(e)}")
            return {}
    
    def batch_store_analyses(self, analyses: List[Dict[str, Any]]) -> Tuple[int, int]:
        """
        Store multiple analysis results in batch
        
        Args:
            analyses (List): List of analysis dictionaries
            
        Returns:
            Tuple: (successful_count, failed_count)
        """
        successful_count = 0
        failed_count = 0
        
        self.logger.info(f"Starting batch storage of {len(analyses)} analyses")
        
        for analysis in analyses:
            if self.store_analysis_result(analysis):
                successful_count += 1
            else:
                failed_count += 1
        
        self.logger.info(f"Batch storage completed: {successful_count} successful, {failed_count} failed")
        
        return successful_count, failed_count
    
    def export_database_schema(self, output_file: str = "ml_table_schema.sql") -> bool:
        """
        Export database schema to SQL file
        
        Args:
            output_file (str): Output SQL file path
            
        Returns:
            bool: True if successful
        """
        try:
            with self.get_connection() as connection:
                cursor = connection.cursor()
                
                # Get table creation statement
                cursor.execute(f"SHOW CREATE TABLE ml")
                result = cursor.fetchone()
                
                if result:
                    create_statement = result[1]
                    
                    # Write to file
                    with open(output_file, 'w') as f:
                        f.write("-- ML Financial Analysis Database Schema\n")
                        f.write(f"-- Generated on: {datetime.now().isoformat()}\n\n")
                        f.write("USE financial_analysis;\n\n")
                        f.write(create_statement + ";\n")
                    
                    self.logger.info(f"Database schema exported to {output_file}")
                    return True
                    
        except Error as e:
            self.logger.error(f"Error exporting database schema: {str(e)}")
            return False
    
    def cleanup_old_records(self, days_old: int = 30) -> int:
        """
        Clean up old analysis records
        
        Args:
            days_old (int): Number of days old to consider for cleanup
            
        Returns:
            int: Number of records deleted
        """
        try:
            with self.get_connection() as connection:
                cursor = connection.cursor()
                
                delete_query = """
                DELETE FROM ml 
                WHERE updated_at < DATE_SUB(NOW(), INTERVAL %s DAY)
                AND overall_score = 0
                """
                
                cursor.execute(delete_query, (days_old,))
                deleted_count = cursor.rowcount
                connection.commit()
                
                self.logger.info(f"Cleaned up {deleted_count} old records")
                return deleted_count
                
        except Error as e:
            self.logger.error(f"Error cleaning up old records: {str(e)}")
            return 0
    
    def test_connection(self) -> Dict[str, Any]:
        """
        Test database connection and return diagnostics
        
        Returns:
            Dict: Connection test results
        """
        test_results = {
            'connection_successful': False,
            'database_exists': False,
            'table_exists': False,
            'record_count': 0,
            'error_message': None
        }
        
        try:
            with self.get_connection() as connection:
                cursor = connection.cursor()
                
                test_results['connection_successful'] = True
                
                # Check if database exists
                cursor.execute(f"SHOW DATABASES LIKE '{self.config['database']}'")
                if cursor.fetchone():
                    test_results['database_exists'] = True
                    
                    # Check if table exists
                    cursor.execute(f"USE {self.config['database']}")
                    cursor.execute("SHOW TABLES LIKE 'ml'")
                    if cursor.fetchone():
                        test_results['table_exists'] = True
                        
                        # Get record count
                        cursor.execute("SELECT COUNT(*) FROM ml")
                        test_results['record_count'] = cursor.fetchone()[0]
            
            self.logger.info("Database connection test successful")
            
        except Error as e:
            test_results['error_message'] = str(e)
            self.logger.error(f"Database connection test failed: {str(e)}")
        
        return test_results

# Example usage and testing
if __name__ == "__main__":
    # Test MySQL manager
    mysql_manager = MySQLManager()
    
    # Test connection
    test_results = mysql_manager.test_connection()
    print("Connection Test Results:")
    print(json.dumps(test_results, indent=2))
    
    # Test with sample data
    sample_analysis = {
        'company_id': 'TEST_MYSQL',
        'company_name': 'Test Company Limited',
        'overall_score': 75.5,
        'data_quality_score': 85.0,
        'metrics': {
            'roe': 18.5,
            'profit_growth': 12.3,
            'sales_growth': 15.2,
            'dividend_yield': 2.8,
            'debt_to_equity': 0.4,
            'current_ratio': 1.8
        },
        'pros': ['Strong ROE performance', 'Good growth metrics'],
        'cons': ['Moderate dividend yield'],
        'processing_notes': ['Test data insertion']
    }
    
    # Store test data
    if mysql_manager.store_analysis_result(sample_analysis):
        print("Test data stored successfully")
        
        # Retrieve test data
        retrieved = mysql_manager.get_company_analysis('TEST_MYSQL')
        if retrieved:
            print(f"Retrieved data for {retrieved['company_id']}")