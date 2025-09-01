"""
API Client for fetching financial data from StockTicker API
"""

import requests
import json
import time
from typing import Dict, Any, Optional
from config import API_BASE_URL, API_KEY

class FinancialDataAPI:
    def __init__(self):
        self.base_url = API_BASE_URL
        self.api_key = API_KEY
        
    def fetch_company_data(self, company_id: str) -> Optional[Dict[str, Any]]:
        """
        Fetch financial data for a specific company
        
        Args:
            company_id (str): Company identifier (e.g., 'TCS', 'HDFCBANK')
            
        Returns:
            Dict containing financial data or None if failed
        """
        try:
            params = {
                'id': company_id,
                'api_key': self.api_key
            }
            
            response = requests.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            # Add company_id to the response for tracking
            if isinstance(data, dict):
                data['company_id'] = company_id
                
            return data
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching data for {company_id}: {str(e)}")
            return None
        except json.JSONDecodeError as e:
            print(f"Error parsing JSON for {company_id}: {str(e)}")
            return None
        except Exception as e:
            print(f"Unexpected error for {company_id}: {str(e)}")
            return None
    
    def fetch_multiple_companies(self, company_ids: list, delay: float = 1.0) -> Dict[str, Any]:
        """
        Fetch data for multiple companies with rate limiting
        
        Args:
            company_ids (list): List of company identifiers
            delay (float): Delay between API calls in seconds
            
        Returns:
            Dict with company_id as key and financial data as value
        """
        results = {}
        
        for i, company_id in enumerate(company_ids):
            print(f"Fetching data for {company_id} ({i+1}/{len(company_ids)})")
            
            data = self.fetch_company_data(company_id)
            if data:
                results[company_id] = data
            
            # Rate limiting - avoid overwhelming the API
            if i < len(company_ids) - 1:
                time.sleep(delay)
                
        return results
    
    def test_api_connection(self) -> bool:
        """
        Test API connection with a sample company
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        test_data = self.fetch_company_data("TCS")
        return test_data is not None