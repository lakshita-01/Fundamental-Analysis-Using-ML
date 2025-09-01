"""
Data Cleaning & Preprocessing Module
Cleans and normalizes financial data for ML analysis
"""

import logging
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Union
import re
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('data_processing.log'),
        logging.StreamHandler()
    ]
)

class FinancialDataProcessor:
    def __init__(self):
        """Initialize the financial data processor"""
        self.logger = logging.getLogger(__name__)
        
        # Standard field mappings for different API response formats
        self.field_mappings = {
            # Balance Sheet mappings
            'total_assets': ['total_assets', 'totalAssets', 'assets_total', 'TotalAssets'],
            'total_liabilities': ['total_liabilities', 'totalLiabilities', 'liabilities_total', 'TotalLiabilities'],
            'shareholders_equity': ['shareholders_equity', 'shareholdersEquity', 'equity_total', 'ShareholdersEquity'],
            
            # P&L mappings
            'revenue': ['revenue', 'total_revenue', 'totalRevenue', 'sales', 'Revenue', 'TotalRevenue'],
            'net_profit': ['net_profit', 'netProfit', 'profit_after_tax', 'NetProfit', 'PAT'],
            'operating_profit': ['operating_profit', 'operatingProfit', 'EBIT', 'OperatingProfit'],
            
            # Cash Flow mappings
            'operating_cash_flow': ['operating_cash_flow', 'operatingCashFlow', 'cash_from_operations', 'OperatingCashFlow'],
            'investing_cash_flow': ['investing_cash_flow', 'investingCashFlow', 'cash_from_investing', 'InvestingCashFlow'],
            'financing_cash_flow': ['financing_cash_flow', 'financingCashFlow', 'cash_from_financing', 'FinancingCashFlow'],
            
            # Ratio mappings
            'roe': ['roe', 'ROE', 'return_on_equity', 'ReturnOnEquity'],
            'profit_growth': ['profit_growth', 'profitGrowth', 'net_profit_growth', 'ProfitGrowth'],
            'sales_growth': ['sales_growth', 'salesGrowth', 'revenue_growth', 'RevenueGrowth'],
            'dividend_yield': ['dividend_yield', 'dividendYield', 'dividend_payout', 'DividendYield'],
            'debt_to_equity': ['debt_to_equity', 'debtToEquity', 'debt_equity_ratio', 'DebtToEquity'],
            'current_ratio': ['current_ratio', 'currentRatio', 'liquidity_ratio', 'CurrentRatio']
        }
        
    def clean_and_preprocess(self, raw_data: Dict[str, Any], company_id: str) -> Dict[str, Any]:
        """
        Main preprocessing function to clean and normalize financial data
        
        Args:
            raw_data (Dict): Raw financial data from API
            company_id (str): Company identifier
            
        Returns:
            Dict: Cleaned and normalized data
        """
        self.logger.info(f"Processing data for company: {company_id}")
        
        try:
            # Initialize cleaned data structure
            cleaned_data = {
                'company_id': company_id,
                'processing_timestamp': datetime.now().isoformat(),
                'data_quality_score': 0,
                'balance_sheet': {},
                'profit_loss': {},
                'cash_flow': {},
                'ratios': {},
                'raw_data_size': len(str(raw_data)),
                'processing_notes': []
            }
            
            # Clean each section
            cleaned_data['balance_sheet'] = self._clean_balance_sheet(raw_data)
            cleaned_data['profit_loss'] = self._clean_profit_loss(raw_data)
            cleaned_data['cash_flow'] = self._clean_cash_flow(raw_data)
            cleaned_data['ratios'] = self._clean_ratios(raw_data)
            
            # Calculate data quality score
            cleaned_data['data_quality_score'] = self._calculate_data_quality_score(cleaned_data)
            
            # Add processing summary
            cleaned_data['processing_notes'] = self._generate_processing_notes(cleaned_data)
            
            self.logger.info(f"Successfully processed {company_id} - Quality Score: {cleaned_data['data_quality_score']:.1f}/100")
            
            return cleaned_data
            
        except Exception as e:
            self.logger.error(f"Error processing data for {company_id}: {str(e)}")
            return self._create_fallback_data(company_id, raw_data)
    
    def _clean_balance_sheet(self, raw_data: Dict[str, Any]) -> Dict[str, float]:
        """Clean balance sheet data"""
        balance_sheet = {}
        
        # Extract and clean balance sheet fields
        balance_sheet['total_assets'] = self._extract_and_clean_numeric(raw_data, self.field_mappings['total_assets'])
        balance_sheet['total_liabilities'] = self._extract_and_clean_numeric(raw_data, self.field_mappings['total_liabilities'])
        balance_sheet['shareholders_equity'] = self._extract_and_clean_numeric(raw_data, self.field_mappings['shareholders_equity'])
        
        # Calculate derived metrics if missing
        if balance_sheet['shareholders_equity'] == 0 and balance_sheet['total_assets'] > 0 and balance_sheet['total_liabilities'] > 0:
            balance_sheet['shareholders_equity'] = balance_sheet['total_assets'] - balance_sheet['total_liabilities']
        
        return balance_sheet
    
    def _clean_profit_loss(self, raw_data: Dict[str, Any]) -> Dict[str, float]:
        """Clean profit & loss data"""
        profit_loss = {}
        
        profit_loss['revenue'] = self._extract_and_clean_numeric(raw_data, self.field_mappings['revenue'])
        profit_loss['net_profit'] = self._extract_and_clean_numeric(raw_data, self.field_mappings['net_profit'])
        profit_loss['operating_profit'] = self._extract_and_clean_numeric(raw_data, self.field_mappings['operating_profit'])
        
        # Calculate profit margin if possible
        if profit_loss['revenue'] > 0 and profit_loss['net_profit'] > 0:
            profit_loss['profit_margin'] = (profit_loss['net_profit'] / profit_loss['revenue']) * 100
        else:
            profit_loss['profit_margin'] = 0
        
        return profit_loss
    
    def _clean_cash_flow(self, raw_data: Dict[str, Any]) -> Dict[str, float]:
        """Clean cash flow data"""
        cash_flow = {}
        
        cash_flow['operating_cash_flow'] = self._extract_and_clean_numeric(raw_data, self.field_mappings['operating_cash_flow'])
        cash_flow['investing_cash_flow'] = self._extract_and_clean_numeric(raw_data, self.field_mappings['investing_cash_flow'])
        cash_flow['financing_cash_flow'] = self._extract_and_clean_numeric(raw_data, self.field_mappings['financing_cash_flow'])
        
        # Calculate net cash flow
        cash_flow['net_cash_flow'] = (
            cash_flow['operating_cash_flow'] + 
            cash_flow['investing_cash_flow'] + 
            cash_flow['financing_cash_flow']
        )
        
        return cash_flow
    
    def _clean_ratios(self, raw_data: Dict[str, Any]) -> Dict[str, float]:
        """Clean financial ratios"""
        ratios = {}
        
        ratios['roe'] = self._extract_and_clean_numeric(raw_data, self.field_mappings['roe'])
        ratios['profit_growth'] = self._extract_and_clean_numeric(raw_data, self.field_mappings['profit_growth'])
        ratios['sales_growth'] = self._extract_and_clean_numeric(raw_data, self.field_mappings['sales_growth'])
        ratios['dividend_yield'] = self._extract_and_clean_numeric(raw_data, self.field_mappings['dividend_yield'])
        ratios['debt_to_equity'] = self._extract_and_clean_numeric(raw_data, self.field_mappings['debt_to_equity'])
        ratios['current_ratio'] = self._extract_and_clean_numeric(raw_data, self.field_mappings['current_ratio'])
        
        # Validate ratio ranges
        ratios = self._validate_ratio_ranges(ratios)
        
        return ratios
    
    def _extract_and_clean_numeric(self, data: Dict[str, Any], field_names: List[str]) -> float:
        """
        Extract and clean numeric value from various possible field names
        
        Args:
            data (Dict): Raw data dictionary
            field_names (List): List of possible field names
            
        Returns:
            float: Cleaned numeric value
        """
        for field_name in field_names:
            value = self._deep_get(data, field_name)
            if value is not None:
                cleaned_value = self._clean_numeric_value(value)
                if cleaned_value is not None:
                    return cleaned_value
        
        return 0.0
    
    def _deep_get(self, data: Dict[str, Any], key: str) -> Any:
        """
        Deep search for a key in nested dictionary
        
        Args:
            data (Dict): Dictionary to search
            key (str): Key to find
            
        Returns:
            Value if found, None otherwise
        """
        # Direct key lookup
        if key in data:
            return data[key]
        
        # Search in nested dictionaries
        for k, v in data.items():
            if isinstance(v, dict):
                result = self._deep_get(v, key)
                if result is not None:
                    return result
        
        return None
    
    def _clean_numeric_value(self, value: Any) -> Optional[float]:
        """
        Clean and convert value to float
        
        Args:
            value: Value to clean
            
        Returns:
            float or None if conversion fails
        """
        if value is None or value == '':
            return None
        
        try:
            # Handle different input types
            if isinstance(value, (int, float)):
                return float(value)
            
            if isinstance(value, str):
                # Remove common non-numeric characters
                cleaned = re.sub(r'[^\d.-]', '', value.strip())
                
                # Handle percentage values
                if '%' in str(value):
                    cleaned = re.sub(r'[^\d.-]', '', value.replace('%', ''))
                    return float(cleaned) if cleaned else 0.0
                
                # Handle currency values (crores, lakhs, etc.)
                if any(unit in value.lower() for unit in ['cr', 'crore', 'lakh', 'l', 'k', 'thousand']):
                    multiplier = 1
                    if 'crore' in value.lower() or 'cr' in value.lower():
                        multiplier = 10000000  # 1 crore = 10 million
                    elif 'lakh' in value.lower() or 'l' in value.lower():
                        multiplier = 100000  # 1 lakh = 100 thousand
                    elif 'k' in value.lower() or 'thousand' in value.lower():
                        multiplier = 1000
                    
                    cleaned = re.sub(r'[^\d.-]', '', value)
                    if cleaned:
                        return float(cleaned) * multiplier
                
                # Standard float conversion
                if cleaned:
                    return float(cleaned)
            
            return None
            
        except (ValueError, TypeError):
            return None
    
    def _validate_ratio_ranges(self, ratios: Dict[str, float]) -> Dict[str, float]:
        """
        Validate and cap ratio values to reasonable ranges
        
        Args:
            ratios (Dict): Dictionary of financial ratios
            
        Returns:
            Dict: Validated ratios
        """
        validation_rules = {
            'roe': (-100, 200),  # ROE can be negative but cap at 200%
            'profit_growth': (-100, 1000),  # Growth can be negative, cap at 1000%
            'sales_growth': (-100, 1000),
            'dividend_yield': (0, 50),  # Dividend yield typically 0-50%
            'debt_to_equity': (0, 20),  # D/E ratio typically 0-20
            'current_ratio': (0, 50)  # Current ratio typically 0-50
        }
        
        validated_ratios = {}
        
        for ratio_name, value in ratios.items():
            if ratio_name in validation_rules:
                min_val, max_val = validation_rules[ratio_name]
                
                if value < min_val:
                    self.logger.warning(f"Capping {ratio_name} from {value} to {min_val}")
                    validated_ratios[ratio_name] = min_val
                elif value > max_val:
                    self.logger.warning(f"Capping {ratio_name} from {value} to {max_val}")
                    validated_ratios[ratio_name] = max_val
                else:
                    validated_ratios[ratio_name] = value
            else:
                validated_ratios[ratio_name] = value
        
        return validated_ratios
    
    def _calculate_data_quality_score(self, cleaned_data: Dict[str, Any]) -> float:
        """
        Calculate data quality score based on completeness and validity
        
        Args:
            cleaned_data (Dict): Cleaned financial data
            
        Returns:
            float: Quality score (0-100)
        """
        total_fields = 0
        valid_fields = 0
        
        # Check each section
        sections = ['balance_sheet', 'profit_loss', 'cash_flow', 'ratios']
        
        for section in sections:
            section_data = cleaned_data.get(section, {})
            for key, value in section_data.items():
                total_fields += 1
                if isinstance(value, (int, float)) and value != 0:
                    valid_fields += 1
        
        if total_fields == 0:
            return 0.0
        
        completeness_score = (valid_fields / total_fields) * 100
        
        # Bonus points for having key ratios
        key_ratios = ['roe', 'profit_growth', 'sales_growth']
        ratio_data = cleaned_data.get('ratios', {})
        key_ratio_bonus = sum(5 for ratio in key_ratios if ratio_data.get(ratio, 0) != 0)
        
        final_score = min(100, completeness_score + key_ratio_bonus)
        return round(final_score, 1)
    
    def _generate_processing_notes(self, cleaned_data: Dict[str, Any]) -> List[str]:
        """
        Generate processing notes for the cleaned data
        
        Args:
            cleaned_data (Dict): Cleaned financial data
            
        Returns:
            List of processing notes
        """
        notes = []
        
        # Check data completeness
        quality_score = cleaned_data.get('data_quality_score', 0)
        
        if quality_score >= 80:
            notes.append("High quality data - most fields populated")
        elif quality_score >= 60:
            notes.append("Medium quality data - some fields missing")
        else:
            notes.append("Low quality data - many fields missing or zero")
        
        # Check for specific issues
        ratios = cleaned_data.get('ratios', {})
        
        if ratios.get('roe', 0) == 0:
            notes.append("ROE data missing or zero")
        
        if ratios.get('profit_growth', 0) == 0 and ratios.get('sales_growth', 0) == 0:
            notes.append("Growth metrics missing")
        
        balance_sheet = cleaned_data.get('balance_sheet', {})
        if all(v == 0 for v in balance_sheet.values()):
            notes.append("Balance sheet data missing")
        
        return notes
    
    def _create_fallback_data(self, company_id: str, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create fallback data structure when processing fails
        
        Args:
            company_id (str): Company identifier
            raw_data (Dict): Original raw data
            
        Returns:
            Dict: Fallback data structure
        """
        self.logger.warning(f"Creating fallback data for {company_id}")
        
        return {
            'company_id': company_id,
            'processing_timestamp': datetime.now().isoformat(),
            'data_quality_score': 0,
            'balance_sheet': {'total_assets': 0, 'total_liabilities': 0, 'shareholders_equity': 0},
            'profit_loss': {'revenue': 0, 'net_profit': 0, 'operating_profit': 0, 'profit_margin': 0},
            'cash_flow': {'operating_cash_flow': 0, 'investing_cash_flow': 0, 'financing_cash_flow': 0, 'net_cash_flow': 0},
            'ratios': {'roe': 0, 'profit_growth': 0, 'sales_growth': 0, 'dividend_yield': 0, 'debt_to_equity': 0, 'current_ratio': 0},
            'raw_data_size': len(str(raw_data)),
            'processing_notes': ['Processing failed - using fallback data', 'Manual review required']
        }
    
    def batch_process(self, raw_data_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Process multiple companies' data in batch
        
        Args:
            raw_data_list (List): List of raw data dictionaries
            
        Returns:
            List of processed data dictionaries
        """
        processed_data = []
        
        self.logger.info(f"Starting batch processing for {len(raw_data_list)} companies")
        
        for i, raw_data in enumerate(raw_data_list):
            company_id = raw_data.get('company_id', f'Company_{i+1}')
            
            try:
                processed = self.clean_and_preprocess(raw_data, company_id)
                processed_data.append(processed)
                
            except Exception as e:
                self.logger.error(f"Batch processing error for {company_id}: {str(e)}")
                fallback = self._create_fallback_data(company_id, raw_data)
                processed_data.append(fallback)
        
        self.logger.info(f"Batch processing completed. Processed {len(processed_data)} companies")
        
        return processed_data
    
    def export_processed_data(self, processed_data: List[Dict[str, Any]], output_file: str = "processed_financial_data.json") -> bool:
        """
        Export processed data to JSON file
        
        Args:
            processed_data (List): List of processed data dictionaries
            output_file (str): Output file path
            
        Returns:
            bool: True if successful
        """
        try:
            import json
            
            with open(output_file, 'w') as f:
                json.dump(processed_data, f, indent=2, default=str)
            
            self.logger.info(f"Exported processed data to {output_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error exporting processed data: {str(e)}")
            return False

# Example usage
if __name__ == "__main__":
    processor = FinancialDataProcessor()
    
    # Test with sample data
    sample_raw_data = {
        'company_id': 'TEST',
        'totalAssets': '1500 Cr',
        'Revenue': '2200.50 Cr',
        'ROE': '25.4%',
        'profit_growth': '18.2',
        'debt_to_equity': '0.2'
    }
    
    processed = processor.clean_and_preprocess(sample_raw_data, 'TEST')
    print(f"Processed data quality score: {processed['data_quality_score']}")