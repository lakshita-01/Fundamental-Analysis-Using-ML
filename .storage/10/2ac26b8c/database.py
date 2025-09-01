"""
Database operations for storing ML analysis results
For MVP: Using local JSON storage instead of MySQL
"""

import json
import os
from typing import Dict, List, Any, Optional
from datetime import datetime

class DatabaseManager:
    def __init__(self, storage_file: str = "analysis_results.json"):
        self.storage_file = storage_file
        self.ensure_storage_exists()
    
    def ensure_storage_exists(self):
        """Create storage file if it doesn't exist"""
        if not os.path.exists(self.storage_file):
            with open(self.storage_file, 'w') as f:
                json.dump([], f)
    
    def store_analysis(self, analysis_result: Dict[str, Any]) -> bool:
        """
        Store analysis result in local JSON storage
        
        Args:
            analysis_result (Dict): ML analysis result
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Read existing data
            existing_data = self.load_all_analyses()
            
            # Add timestamp if not present
            if 'stored_at' not in analysis_result:
                analysis_result['stored_at'] = datetime.now().isoformat()
            
            # Remove existing entry for same company if exists
            existing_data = [item for item in existing_data 
                           if item.get('company_id') != analysis_result.get('company_id')]
            
            # Add new analysis
            existing_data.append(analysis_result)
            
            # Save back to file
            with open(self.storage_file, 'w') as f:
                json.dump(existing_data, f, indent=2)
            
            return True
            
        except Exception as e:
            print(f"Error storing analysis: {str(e)}")
            return False
    
    def store_batch_analyses(self, analyses: Dict[str, Any]) -> int:
        """
        Store multiple analysis results
        
        Args:
            analyses (Dict): Dictionary of analysis results
            
        Returns:
            int: Number of successfully stored analyses
        """
        stored_count = 0
        
        for company_id, analysis in analyses.items():
            if self.store_analysis(analysis):
                stored_count += 1
        
        return stored_count
    
    def load_all_analyses(self) -> List[Dict[str, Any]]:
        """
        Load all stored analysis results
        
        Returns:
            List of analysis results
        """
        try:
            with open(self.storage_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading analyses: {str(e)}")
            return []
    
    def get_analysis_by_company(self, company_id: str) -> Optional[Dict[str, Any]]:
        """
        Get analysis result for specific company
        
        Args:
            company_id (str): Company identifier
            
        Returns:
            Analysis result or None if not found
        """
        analyses = self.load_all_analyses()
        
        for analysis in analyses:
            if analysis.get('company_id') == company_id:
                return analysis
        
        return None
    
    def get_companies_summary(self) -> Dict[str, Any]:
        """
        Get summary statistics of all analyzed companies
        
        Returns:
            Summary statistics
        """
        analyses = self.load_all_analyses()
        
        if not analyses:
            return {
                'total_companies': 0,
                'avg_score': 0,
                'top_performers': [],
                'last_updated': None
            }
        
        scores = [analysis.get('overall_score', 0) for analysis in analyses]
        
        # Sort by score for top performers
        sorted_analyses = sorted(analyses, 
                               key=lambda x: x.get('overall_score', 0), 
                               reverse=True)
        
        summary = {
            'total_companies': len(analyses),
            'avg_score': round(sum(scores) / len(scores), 2) if scores else 0,
            'top_performers': [
                {
                    'company_id': analysis['company_id'],
                    'score': analysis.get('overall_score', 0)
                }
                for analysis in sorted_analyses[:5]
            ],
            'last_updated': max([analysis.get('stored_at', '') for analysis in analyses])
        }
        
        return summary
    
    def clear_all_data(self) -> bool:
        """
        Clear all stored analysis data
        
        Returns:
            bool: True if successful
        """
        try:
            with open(self.storage_file, 'w') as f:
                json.dump([], f)
            return True
        except Exception as e:
            print(f"Error clearing data: {str(e)}")
            return False
    
    def export_to_csv(self, filename: str = "financial_analysis_export.csv") -> bool:
        """
        Export analysis results to CSV format
        
        Args:
            filename (str): Output CSV filename
            
        Returns:
            bool: True if successful
        """
        try:
            import pandas as pd
            
            analyses = self.load_all_analyses()
            if not analyses:
                return False
            
            # Flatten the data for CSV export
            flattened_data = []
            
            for analysis in analyses:
                row = {
                    'company_id': analysis.get('company_id', ''),
                    'overall_score': analysis.get('overall_score', 0),
                    'roe': analysis.get('metrics', {}).get('roe', 0),
                    'profit_growth': analysis.get('metrics', {}).get('profit_growth', 0),
                    'sales_growth': analysis.get('metrics', {}).get('sales_growth', 0),
                    'dividend_yield': analysis.get('metrics', {}).get('dividend_yield', 0),
                    'debt_to_equity': analysis.get('metrics', {}).get('debt_to_equity', 0),
                    'pros_count': len(analysis.get('pros', [])),
                    'cons_count': len(analysis.get('cons', [])),
                    'analysis_timestamp': analysis.get('analysis_timestamp', ''),
                    'stored_at': analysis.get('stored_at', '')
                }
                flattened_data.append(row)
            
            df = pd.DataFrame(flattened_data)
            df.to_csv(filename, index=False)
            
            return True
            
        except Exception as e:
            print(f"Error exporting to CSV: {str(e)}")
            return False

# Future MySQL implementation placeholder
class MySQLManager:
    """
    Future implementation for MySQL database integration
    This will replace the JSON storage when MySQL is available
    """
    
    def __init__(self, config: Dict[str, str]):
        self.config = config
        # TODO: Implement MySQL connection
        pass
    
    def connect(self):
        """Establish MySQL connection"""
        # TODO: Implement MySQL connection
        pass
    
    def create_tables(self):
        """Create necessary tables if they don't exist"""
        # TODO: Implement table creation
        pass
    
    def store_analysis(self, analysis_result: Dict[str, Any]) -> bool:
        """Store analysis in MySQL database"""
        # TODO: Implement MySQL storage
        pass