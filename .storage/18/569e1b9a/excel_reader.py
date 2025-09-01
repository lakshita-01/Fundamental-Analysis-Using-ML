"""
Excel Reader Module for Nifty100 Companies
Reads company IDs from Excel sheet and manages company data
"""

import pandas as pd
import logging
from typing import List, Dict, Any, Optional
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('nifty100_processing.log'),
        logging.StreamHandler()
    ]
)

class Nifty100ExcelReader:
    def __init__(self, excel_file_path: str = "Nifty100Companies.xlsx"):
        """
        Initialize Excel reader for Nifty100 companies
        
        Args:
            excel_file_path (str): Path to the Excel file containing company data
        """
        self.excel_file_path = excel_file_path
        self.logger = logging.getLogger(__name__)
        
    def load_companies_from_excel(self) -> List[Dict[str, Any]]:
        """
        Load company data from Excel file
        
        Returns:
            List of dictionaries containing company information
        """
        try:
            if not os.path.exists(self.excel_file_path):
                self.logger.warning(f"Excel file {self.excel_file_path} not found. Using sample data.")
                return self._get_sample_companies()
            
            # Read Excel file
            df = pd.read_excel(self.excel_file_path)
            
            # Log file info
            self.logger.info(f"Loaded Excel file: {self.excel_file_path}")
            self.logger.info(f"Total rows: {len(df)}")
            self.logger.info(f"Columns: {list(df.columns)}")
            
            # Extract company data
            companies = []
            
            for index, row in df.iterrows():
                company_data = self._extract_company_info(row, index)
                if company_data:
                    companies.append(company_data)
            
            self.logger.info(f"Successfully extracted {len(companies)} companies from Excel")
            return companies
            
        except Exception as e:
            self.logger.error(f"Error loading Excel file: {str(e)}")
            self.logger.info("Falling back to sample companies")
            return self._get_sample_companies()
    
    def _extract_company_info(self, row: pd.Series, index: int) -> Optional[Dict[str, Any]]:
        """
        Extract company information from Excel row
        
        Args:
            row (pd.Series): Excel row data
            index (int): Row index
            
        Returns:
            Dictionary with company information or None if invalid
        """
        try:
            # Common column names that might contain company ID/symbol
            possible_id_columns = ['Symbol', 'Company Symbol', 'Stock Symbol', 'ID', 'Code', 'Ticker']
            possible_name_columns = ['Company Name', 'Name', 'Company', 'Full Name']
            
            company_id = None
            company_name = None
            
            # Try to find company ID
            for col in possible_id_columns:
                if col in row.index and pd.notna(row[col]):
                    company_id = str(row[col]).strip().upper()
                    break
            
            # Try to find company name
            for col in possible_name_columns:
                if col in row.index and pd.notna(row[col]):
                    company_name = str(row[col]).strip()
                    break
            
            # If no specific columns found, use first two columns
            if not company_id and len(row) > 0:
                company_id = str(row.iloc[0]).strip().upper() if pd.notna(row.iloc[0]) else None
            
            if not company_name and len(row) > 1:
                company_name = str(row.iloc[1]).strip() if pd.notna(row.iloc[1]) else None
            
            # Validate company ID
            if not company_id or len(company_id) < 2:
                self.logger.warning(f"Invalid company ID at row {index + 1}: {company_id}")
                return None
            
            company_data = {
                'company_id': company_id,
                'company_name': company_name or company_id,
                'row_index': index + 1,
                'source': 'excel'
            }
            
            # Add any additional columns as metadata
            for col in row.index:
                if col not in possible_id_columns + possible_name_columns and pd.notna(row[col]):
                    company_data[col.lower().replace(' ', '_')] = row[col]
            
            return company_data
            
        except Exception as e:
            self.logger.error(f"Error extracting company info from row {index + 1}: {str(e)}")
            return None
    
    def _get_sample_companies(self) -> List[Dict[str, Any]]:
        """
        Get sample Nifty100 companies when Excel file is not available
        
        Returns:
            List of sample company dictionaries
        """
        from config import SAMPLE_COMPANIES
        
        sample_data = []
        for i, company_id in enumerate(SAMPLE_COMPANIES):
            sample_data.append({
                'company_id': company_id,
                'company_name': f"{company_id} Limited",
                'row_index': i + 1,
                'source': 'sample'
            })
        
        self.logger.info(f"Using {len(sample_data)} sample companies")
        return sample_data
    
    def get_company_ids(self) -> List[str]:
        """
        Get list of company IDs only
        
        Returns:
            List of company ID strings
        """
        companies = self.load_companies_from_excel()
        return [company['company_id'] for company in companies]
    
    def validate_company_list(self, companies: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Validate the loaded company list
        
        Args:
            companies (List): List of company dictionaries
            
        Returns:
            Validation report dictionary
        """
        validation_report = {
            'total_companies': len(companies),
            'valid_companies': 0,
            'invalid_companies': 0,
            'duplicate_ids': [],
            'missing_names': 0,
            'validation_errors': []
        }
        
        seen_ids = set()
        
        for company in companies:
            company_id = company.get('company_id', '')
            company_name = company.get('company_name', '')
            
            # Check for valid ID
            if company_id and len(company_id) >= 2:
                validation_report['valid_companies'] += 1
                
                # Check for duplicates
                if company_id in seen_ids:
                    validation_report['duplicate_ids'].append(company_id)
                else:
                    seen_ids.add(company_id)
                
                # Check for missing names
                if not company_name or company_name == company_id:
                    validation_report['missing_names'] += 1
            else:
                validation_report['invalid_companies'] += 1
                validation_report['validation_errors'].append(f"Invalid ID: {company_id}")
        
        # Log validation results
        self.logger.info(f"Validation Report:")
        self.logger.info(f"  Total: {validation_report['total_companies']}")
        self.logger.info(f"  Valid: {validation_report['valid_companies']}")
        self.logger.info(f"  Invalid: {validation_report['invalid_companies']}")
        self.logger.info(f"  Duplicates: {len(validation_report['duplicate_ids'])}")
        self.logger.info(f"  Missing Names: {validation_report['missing_names']}")
        
        return validation_report
    
    def export_company_list(self, companies: List[Dict[str, Any]], output_file: str = "processed_companies.json") -> bool:
        """
        Export processed company list to JSON file
        
        Args:
            companies (List): List of company dictionaries
            output_file (str): Output JSON file path
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            import json
            
            with open(output_file, 'w') as f:
                json.dump(companies, f, indent=2, default=str)
            
            self.logger.info(f"Exported {len(companies)} companies to {output_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error exporting company list: {str(e)}")
            return False

# Example usage and testing
if __name__ == "__main__":
    reader = Nifty100ExcelReader()
    companies = reader.load_companies_from_excel()
    validation_report = reader.validate_company_list(companies)
    reader.export_company_list(companies)