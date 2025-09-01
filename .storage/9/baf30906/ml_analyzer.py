"""
Machine Learning Analyzer for Financial Data
"""

import random
from typing import Dict, List, Any, Tuple
from config import PROS_THRESHOLD, CONS_THRESHOLD, PROS_TEMPLATES, CONS_TEMPLATES

class FinancialMLAnalyzer:
    def __init__(self):
        self.pros_threshold = PROS_THRESHOLD
        self.cons_threshold = CONS_THRESHOLD
        
    def extract_financial_metrics(self, company_data: Dict[str, Any]) -> Dict[str, float]:
        """
        Extract key financial metrics from company data
        
        Args:
            company_data (Dict): Raw financial data from API
            
        Returns:
            Dict with extracted metrics
        """
        metrics = {}
        
        try:
            # Try to extract common financial metrics
            # Note: Actual structure depends on API response format
            
            # Mock extraction - in real implementation, parse actual API response
            if isinstance(company_data, dict):
                # Extract ROE, profit growth, sales growth, dividend yield, debt ratios
                metrics['roe'] = self._safe_extract_number(company_data, ['roe', 'return_on_equity', 'ROE'])
                metrics['profit_growth'] = self._safe_extract_number(company_data, ['profit_growth', 'net_profit_growth'])
                metrics['sales_growth'] = self._safe_extract_number(company_data, ['sales_growth', 'revenue_growth'])
                metrics['dividend_yield'] = self._safe_extract_number(company_data, ['dividend_yield', 'dividend_payout'])
                metrics['debt_to_equity'] = self._safe_extract_number(company_data, ['debt_to_equity', 'debt_equity_ratio'])
                metrics['current_ratio'] = self._safe_extract_number(company_data, ['current_ratio', 'liquidity_ratio'])
                
                # Generate realistic mock values if not found in data
                if not any(metrics.values()):
                    metrics = self._generate_mock_metrics()
                    
        except Exception as e:
            print(f"Error extracting metrics: {str(e)}")
            metrics = self._generate_mock_metrics()
            
        return metrics
    
    def _safe_extract_number(self, data: Dict, keys: List[str]) -> float:
        """Safely extract numeric value from nested dict"""
        for key in keys:
            if key in data:
                try:
                    value = float(data[key])
                    return value
                except (ValueError, TypeError):
                    continue
        return 0.0
    
    def _generate_mock_metrics(self) -> Dict[str, float]:
        """Generate realistic mock financial metrics for demonstration"""
        return {
            'roe': round(random.uniform(5.0, 50.0), 2),
            'profit_growth': round(random.uniform(-5.0, 30.0), 2),
            'sales_growth': round(random.uniform(0.0, 35.0), 2),
            'dividend_yield': round(random.uniform(0.0, 8.0), 2),
            'debt_to_equity': round(random.uniform(0.0, 2.0), 2),
            'current_ratio': round(random.uniform(0.5, 3.0), 2)
        }
    
    def analyze_company(self, company_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform ML analysis on company financial data
        
        Args:
            company_data (Dict): Company financial data
            
        Returns:
            Dict containing analysis results with pros and cons
        """
        company_id = company_data.get('company_id', 'Unknown')
        metrics = self.extract_financial_metrics(company_data)
        
        pros, cons = self._categorize_insights(metrics, company_id)
        
        analysis_result = {
            'company_id': company_id,
            'metrics': metrics,
            'pros': pros[:3],  # Top 3 pros
            'cons': cons[:3],  # Top 3 cons
            'overall_score': self._calculate_overall_score(metrics),
            'analysis_timestamp': self._get_timestamp()
        }
        
        return analysis_result
    
    def _categorize_insights(self, metrics: Dict[str, float], company_id: str) -> Tuple[List[str], List[str]]:
        """
        Categorize financial metrics into pros and cons
        
        Args:
            metrics (Dict): Financial metrics
            company_id (str): Company identifier
            
        Returns:
            Tuple of (pros_list, cons_list)
        """
        pros = []
        cons = []
        
        # ROE Analysis
        roe = metrics.get('roe', 0)
        if roe > 15:
            pros.append(f"Company has a good return on equity (ROE) track record: {roe}% ROE")
        elif roe < 8:
            cons.append(f"Company has a low return on equity of {roe}% over last 3 years.")
        
        # Sales Growth Analysis
        sales_growth = metrics.get('sales_growth', 0)
        if sales_growth > self.pros_threshold:
            pros.append(f"Company's median sales growth is {sales_growth}% of last 10 years")
        elif sales_growth < self.cons_threshold:
            cons.append(f"The company has delivered a poor sales growth of {sales_growth}% over past five years.")
        
        # Profit Growth Analysis
        profit_growth = metrics.get('profit_growth', 0)
        if profit_growth > self.pros_threshold:
            pros.append(f"Company has delivered good profit growth of {profit_growth}%")
        
        # Dividend Analysis
        dividend_yield = metrics.get('dividend_yield', 0)
        if dividend_yield > 3:
            pros.append(f"Company has been maintaining a healthy dividend payout of {dividend_yield}%")
        elif dividend_yield == 0:
            cons.append("Company is not paying out dividend.")
        
        # Debt Analysis
        debt_to_equity = metrics.get('debt_to_equity', 0)
        if debt_to_equity < 0.3:
            pros.append("Company is almost debt-free.")
        elif debt_to_equity > 1.5:
            cons.append("Company has high debt levels affecting financial stability.")
        
        # Add some randomization to make it more realistic
        if not pros:
            pros.append(random.choice(PROS_TEMPLATES).format(
                roe=roe, profit_growth=profit_growth, sales_growth=sales_growth, dividend=dividend_yield
            ))
        
        if not cons:
            cons.append(random.choice(CONS_TEMPLATES).format(
                roe=roe, profit_growth=profit_growth, sales_growth=sales_growth
            ))
        
        return pros, cons
    
    def _calculate_overall_score(self, metrics: Dict[str, float]) -> float:
        """Calculate overall financial health score (0-100)"""
        weights = {
            'roe': 0.25,
            'profit_growth': 0.20,
            'sales_growth': 0.20,
            'dividend_yield': 0.15,
            'debt_to_equity': -0.10,  # Negative weight (lower is better)
            'current_ratio': 0.10
        }
        
        score = 50  # Base score
        
        for metric, value in metrics.items():
            weight = weights.get(metric, 0)
            if metric == 'debt_to_equity':
                # For debt, lower is better
                score += weight * max(0, (2.0 - value)) * 25
            else:
                score += weight * min(value, 50)  # Cap at 50 for calculation
        
        return max(0, min(100, round(score, 2)))
    
    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def batch_analyze(self, companies_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze multiple companies
        
        Args:
            companies_data (Dict): Dictionary with company_id as key and data as value
            
        Returns:
            Dict with analysis results for all companies
        """
        results = {}
        
        for company_id, company_data in companies_data.items():
            try:
                analysis = self.analyze_company(company_data)
                results[company_id] = analysis
                print(f"✓ Analyzed {company_id}")
            except Exception as e:
                print(f"✗ Error analyzing {company_id}: {str(e)}")
                
        return results