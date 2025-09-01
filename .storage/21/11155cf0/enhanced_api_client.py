"""
Enhanced API Client with comprehensive error handling, retries, and logging
"""

import requests
import json
import time
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
import os
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry

from config import API_BASE_URL, API_KEY
from excel_reader import Nifty100ExcelReader
from data_processor import FinancialDataProcessor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('api_client.log'),
        logging.StreamHandler()
    ]
)

class EnhancedFinancialDataAPI:
    def __init__(self, max_retries: int = 3, timeout: int = 30, rate_limit_delay: float = 1.0):
        """
        Initialize enhanced API client with retry logic and error handling
        
        Args:
            max_retries (int): Maximum number of retry attempts
            timeout (int): Request timeout in seconds
            rate_limit_delay (float): Delay between requests in seconds
        """
        self.base_url = API_BASE_URL
        self.api_key = API_KEY
        self.max_retries = max_retries
        self.timeout = timeout
        self.rate_limit_delay = rate_limit_delay
        self.logger = logging.getLogger(__name__)
        
        # Initialize session with retry strategy
        self.session = self._create_session_with_retries()
        
        # Initialize components
        self.excel_reader = Nifty100ExcelReader()
        self.data_processor = FinancialDataProcessor()
        
        # Statistics tracking
        self.stats = {
            'total_requests': 0,
            'successful_requests': 0,
            'failed_requests': 0,
            'retry_attempts': 0,
            'companies_processed': 0,
            'start_time': datetime.now(),
            'errors': []
        }
        
    def _create_session_with_retries(self) -> requests.Session:
        """
        Create requests session with retry strategy
        
        Returns:
            requests.Session: Configured session with retry logic
        """
        session = requests.Session()
        
        # Define retry strategy
        retry_strategy = Retry(
            total=self.max_retries,
            status_forcelist=[429, 500, 502, 503, 504],
            method_whitelist=["HEAD", "GET", "OPTIONS"],
            backoff_factor=1
        )
        
        # Mount adapter with retry strategy
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        return session
    
    def fetch_company_data(self, company_id: str, retry_count: int = 0) -> Optional[Dict[str, Any]]:
        """
        Fetch financial data for a specific company with enhanced error handling
        
        Args:
            company_id (str): Company identifier
            retry_count (int): Current retry attempt number
            
        Returns:
            Dict containing financial data or None if failed
        """
        self.stats['total_requests'] += 1
        
        try:
            self.logger.info(f"Fetching data for {company_id} (attempt {retry_count + 1})")
            
            params = {
                'id': company_id,
                'api_key': self.api_key
            }
            
            # Make API request
            response = self.session.get(
                self.base_url, 
                params=params, 
                timeout=self.timeout,
                headers={'User-Agent': 'FinancialAnalysis/1.0'}
            )
            
            # Log request details
            self.logger.debug(f"Request URL: {response.url}")
            self.logger.debug(f"Response Status: {response.status_code}")
            
            # Check response status
            response.raise_for_status()
            
            # Parse JSON response
            try:
                data = response.json()
            except json.JSONDecodeError as e:
                self.logger.error(f"JSON decode error for {company_id}: {str(e)}")
                self.logger.debug(f"Response content: {response.text[:500]}")
                raise
            
            # Validate response data
            if not self._validate_response_data(data, company_id):
                raise ValueError(f"Invalid response data for {company_id}")
            
            # Add metadata
            data['company_id'] = company_id
            data['fetch_timestamp'] = datetime.now().isoformat()
            data['api_response_size'] = len(response.text)
            
            # Process and clean the data
            processed_data = self.data_processor.clean_and_preprocess(data, company_id)
            
            self.stats['successful_requests'] += 1
            self.logger.info(f"✅ Successfully fetched and processed data for {company_id}")
            
            return processed_data
            
        except requests.exceptions.Timeout:
            error_msg = f"Timeout error for {company_id} after {self.timeout} seconds"
            self.logger.error(error_msg)
            self._log_error(company_id, "TIMEOUT", error_msg)
            return self._handle_retry_or_fail(company_id, retry_count, error_msg)
            
        except requests.exceptions.ConnectionError:
            error_msg = f"Connection error for {company_id}"
            self.logger.error(error_msg)
            self._log_error(company_id, "CONNECTION_ERROR", error_msg)
            return self._handle_retry_or_fail(company_id, retry_count, error_msg)
            
        except requests.exceptions.HTTPError as e:
            error_msg = f"HTTP error for {company_id}: {e.response.status_code}"
            self.logger.error(error_msg)
            self._log_error(company_id, "HTTP_ERROR", error_msg)
            
            # Don't retry on client errors (4xx)
            if 400 <= e.response.status_code < 500:
                self.stats['failed_requests'] += 1
                return None
            
            return self._handle_retry_or_fail(company_id, retry_count, error_msg)
            
        except json.JSONDecodeError as e:
            error_msg = f"JSON parsing error for {company_id}: {str(e)}"
            self.logger.error(error_msg)
            self._log_error(company_id, "JSON_ERROR", error_msg)
            return self._handle_retry_or_fail(company_id, retry_count, error_msg)
            
        except Exception as e:
            error_msg = f"Unexpected error for {company_id}: {str(e)}"
            self.logger.error(error_msg)
            self._log_error(company_id, "UNKNOWN_ERROR", error_msg)
            return self._handle_retry_or_fail(company_id, retry_count, error_msg)
    
    def _validate_response_data(self, data: Any, company_id: str) -> bool:
        """
        Validate API response data
        
        Args:
            data: Response data to validate
            company_id (str): Company identifier for logging
            
        Returns:
            bool: True if data is valid, False otherwise
        """
        if not isinstance(data, dict):
            self.logger.warning(f"Response for {company_id} is not a dictionary")
            return False
        
        if not data:
            self.logger.warning(f"Empty response for {company_id}")
            return False
        
        # Check for error messages in response
        if 'error' in data or 'Error' in data:
            self.logger.warning(f"API returned error for {company_id}: {data}")
            return False
        
        return True
    
    def _handle_retry_or_fail(self, company_id: str, retry_count: int, error_msg: str) -> Optional[Dict[str, Any]]:
        """
        Handle retry logic or final failure
        
        Args:
            company_id (str): Company identifier
            retry_count (int): Current retry count
            error_msg (str): Error message
            
        Returns:
            Dict or None: Result of retry attempt or None if max retries reached
        """
        if retry_count < self.max_retries:
            self.stats['retry_attempts'] += 1
            wait_time = (retry_count + 1) * 2  # Exponential backoff
            self.logger.info(f"Retrying {company_id} in {wait_time} seconds...")
            time.sleep(wait_time)
            return self.fetch_company_data(company_id, retry_count + 1)
        else:
            self.logger.error(f"Max retries exceeded for {company_id}")
            self.stats['failed_requests'] += 1
            return None
    
    def _log_error(self, company_id: str, error_type: str, error_msg: str):
        """Log error details for tracking"""
        error_entry = {
            'company_id': company_id,
            'error_type': error_type,
            'error_message': error_msg,
            'timestamp': datetime.now().isoformat()
        }
        self.stats['errors'].append(error_entry)
    
    def fetch_all_nifty100_companies(self, save_raw_data: bool = True) -> Dict[str, Any]:
        """
        Fetch data for all Nifty100 companies from Excel file
        
        Args:
            save_raw_data (bool): Whether to save raw API responses
            
        Returns:
            Dict with company results and processing statistics
        """
        self.logger.info("Starting Nifty100 companies data fetch")
        
        # Load companies from Excel
        companies = self.excel_reader.load_companies_from_excel()
        company_ids = [company['company_id'] for company in companies]
        
        self.logger.info(f"Loaded {len(company_ids)} companies from Excel")
        
        results = {}
        raw_responses = {}
        
        for i, company_id in enumerate(company_ids):
            self.logger.info(f"Processing {company_id} ({i+1}/{len(company_ids)})")
            
            # Fetch company data
            company_data = self.fetch_company_data(company_id)
            
            if company_data:
                results[company_id] = company_data
                self.stats['companies_processed'] += 1
                
                # Save raw response if requested
                if save_raw_data:
                    raw_responses[company_id] = company_data
                
                self.logger.info(f"✅ {company_id} processed successfully")
            else:
                self.logger.error(f"❌ {company_id} processing failed")
            
            # Rate limiting
            if i < len(company_ids) - 1:
                time.sleep(self.rate_limit_delay)
        
        # Save raw data if requested
        if save_raw_data and raw_responses:
            self._save_raw_data(raw_responses)
        
        # Generate final report
        final_stats = self._generate_processing_report(len(company_ids))
        
        return {
            'results': results,
            'statistics': final_stats,
            'companies_processed': len(results),
            'companies_failed': len(company_ids) - len(results),
            'processing_time': (datetime.now() - self.stats['start_time']).total_seconds()
        }
    
    def _save_raw_data(self, raw_responses: Dict[str, Any], filename: str = None):
        """
        Save raw API responses to JSON file for debugging
        
        Args:
            raw_responses (Dict): Raw API responses
            filename (str): Optional custom filename
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"raw_api_responses_{timestamp}.json"
        
        try:
            with open(filename, 'w') as f:
                json.dump(raw_responses, f, indent=2, default=str)
            
            self.logger.info(f"Raw API responses saved to {filename}")
            
        except Exception as e:
            self.logger.error(f"Error saving raw data: {str(e)}")
    
    def _generate_processing_report(self, total_companies: int) -> Dict[str, Any]:
        """
        Generate comprehensive processing report
        
        Args:
            total_companies (int): Total number of companies processed
            
        Returns:
            Dict: Processing statistics and report
        """
        processing_time = (datetime.now() - self.stats['start_time']).total_seconds()
        
        report = {
            'processing_summary': {
                'total_companies': total_companies,
                'successful_requests': self.stats['successful_requests'],
                'failed_requests': self.stats['failed_requests'],
                'retry_attempts': self.stats['retry_attempts'],
                'success_rate': (self.stats['successful_requests'] / self.stats['total_requests'] * 100) if self.stats['total_requests'] > 0 else 0,
                'processing_time_seconds': processing_time,
                'average_time_per_company': processing_time / total_companies if total_companies > 0 else 0
            },
            'error_summary': {
                'total_errors': len(self.stats['errors']),
                'error_types': self._categorize_errors(),
                'most_common_error': self._get_most_common_error()
            },
            'performance_metrics': {
                'requests_per_second': self.stats['total_requests'] / processing_time if processing_time > 0 else 0,
                'successful_companies_per_minute': (self.stats['companies_processed'] / processing_time) * 60 if processing_time > 0 else 0
            }
        }
        
        # Log summary
        self.logger.info("=== PROCESSING REPORT ===")
        self.logger.info(f"Total Companies: {total_companies}")
        self.logger.info(f"Successful: {self.stats['successful_requests']}")
        self.logger.info(f"Failed: {self.stats['failed_requests']}")
        self.logger.info(f"Success Rate: {report['processing_summary']['success_rate']:.1f}%")
        self.logger.info(f"Processing Time: {processing_time:.1f} seconds")
        
        return report
    
    def _categorize_errors(self) -> Dict[str, int]:
        """Categorize errors by type"""
        error_counts = {}
        for error in self.stats['errors']:
            error_type = error['error_type']
            error_counts[error_type] = error_counts.get(error_type, 0) + 1
        return error_counts
    
    def _get_most_common_error(self) -> str:
        """Get the most common error type"""
        error_counts = self._categorize_errors()
        if not error_counts:
            return "None"
        return max(error_counts.items(), key=lambda x: x[1])[0]
    
    def test_api_connection(self) -> Dict[str, Any]:
        """
        Test API connection with comprehensive diagnostics
        
        Returns:
            Dict: Test results and diagnostics
        """
        self.logger.info("Testing API connection...")
        
        test_results = {
            'connection_test': False,
            'response_time': None,
            'api_status': None,
            'sample_data_quality': None,
            'recommendations': []
        }
        
        try:
            start_time = time.time()
            
            # Test with a known company
            test_company = "TCS"
            test_data = self.fetch_company_data(test_company)
            
            response_time = time.time() - start_time
            test_results['response_time'] = response_time
            
            if test_data:
                test_results['connection_test'] = True
                test_results['api_status'] = "Connected"
                test_results['sample_data_quality'] = test_data.get('data_quality_score', 0)
                
                self.logger.info(f"✅ API connection successful (Response time: {response_time:.2f}s)")
                
                # Add recommendations based on performance
                if response_time > 10:
                    test_results['recommendations'].append("Consider increasing timeout values for slow connections")
                
                if test_data.get('data_quality_score', 0) < 50:
                    test_results['recommendations'].append("API data quality is low - consider data validation")
                
            else:
                test_results['api_status'] = "Connection failed"
                test_results['recommendations'].append("Check API key and endpoint URL")
                
        except Exception as e:
            test_results['api_status'] = f"Error: {str(e)}"
            test_results['recommendations'].append("Check network connection and API credentials")
            self.logger.error(f"❌ API connection test failed: {str(e)}")
        
        return test_results
    
    def get_processing_statistics(self) -> Dict[str, Any]:
        """Get current processing statistics"""
        return {
            'current_stats': self.stats,
            'session_duration': (datetime.now() - self.stats['start_time']).total_seconds(),
            'average_success_rate': (self.stats['successful_requests'] / max(1, self.stats['total_requests'])) * 100
        }

# CLI Interface for testing
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Enhanced Financial Data API Client')
    parser.add_argument('--test', action='store_true', help='Test API connection')
    parser.add_argument('--company', type=str, help='Fetch data for specific company')
    parser.add_argument('--all', action='store_true', help='Fetch all Nifty100 companies')
    parser.add_argument('--save-raw', action='store_true', help='Save raw API responses')
    
    args = parser.parse_args()
    
    # Initialize API client
    api_client = EnhancedFinancialDataAPI()
    
    if args.test:
        results = api_client.test_api_connection()
        print(json.dumps(results, indent=2))
    
    elif args.company:
        data = api_client.fetch_company_data(args.company)
        if data:
            print(f"Successfully fetched data for {args.company}")
            print(f"Data quality score: {data.get('data_quality_score', 'N/A')}")
        else:
            print(f"Failed to fetch data for {args.company}")
    
    elif args.all:
        results = api_client.fetch_all_nifty100_companies(save_raw_data=args.save_raw)
        print(f"Processed {results['companies_processed']} companies")
        print(f"Success rate: {results['statistics']['processing_summary']['success_rate']:.1f}%")