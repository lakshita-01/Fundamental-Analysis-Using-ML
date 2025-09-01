"""
Terminal CLI Interface with Real-time Logging and Color Coding
Provides command-line interface for the ML Financial Analysis system
"""

import sys
import time
import json
import argparse
from typing import Dict, Any, List, Optional
from datetime import datetime
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

# Import our modules
from enhanced_api_client import EnhancedFinancialDataAPI
from ml_analyzer import FinancialMLAnalyzer
from mysql_manager import MySQLManager
from database import DatabaseManager
from excel_reader import Nifty100ExcelReader

# Color coding for terminal output
class Colors:
    """ANSI color codes for terminal output"""
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'  # End color

class ProgressBar:
    """Simple progress bar for terminal"""
    def __init__(self, total: int, width: int = 50):
        self.total = total
        self.current = 0
        self.width = width
        
    def update(self, increment: int = 1):
        """Update progress bar"""
        self.current += increment
        self._display()
    
    def _display(self):
        """Display current progress"""
        if self.total == 0:
            return
            
        progress = self.current / self.total
        filled = int(self.width * progress)
        bar = '█' * filled + '░' * (self.width - filled)
        percentage = progress * 100
        
        print(f'\r{Colors.CYAN}Progress: [{bar}] {percentage:.1f}% ({self.current}/{self.total}){Colors.END}', end='', flush=True)
        
        if self.current >= self.total:
            print()  # New line when complete

class TerminalLogger:
    """Enhanced terminal logger with color coding and file output"""
    
    def __init__(self, log_file: str = "terminal_analysis.log"):
        self.log_file = log_file
        self.start_time = datetime.now()
        
        # Initialize log file
        with open(self.log_file, 'w') as f:
            f.write(f"ML Financial Analysis - Terminal Session Started at {self.start_time.isoformat()}\n")
            f.write("=" * 80 + "\n\n")
    
    def info(self, message: str, company_id: str = None):
        """Log info message with blue color"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        if company_id:
            console_msg = f"{Colors.BLUE}[{timestamp}] INFO: {company_id} - {message}{Colors.END}"
            file_msg = f"[{timestamp}] INFO: {company_id} - {message}"
        else:
            console_msg = f"{Colors.BLUE}[{timestamp}] INFO: {message}{Colors.END}"
            file_msg = f"[{timestamp}] INFO: {message}"
        
        print(console_msg)
        self._write_to_file(file_msg)
    
    def success(self, message: str, company_id: str = None):
        """Log success message with green color"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        if company_id:
            console_msg = f"{Colors.GREEN}[{timestamp}] ✅ SUCCESS: {company_id} - {message}{Colors.END}"
            file_msg = f"[{timestamp}] SUCCESS: {company_id} - {message}"
        else:
            console_msg = f"{Colors.GREEN}[{timestamp}] ✅ SUCCESS: {message}{Colors.END}"
            file_msg = f"[{timestamp}] SUCCESS: {message}"
        
        print(console_msg)
        self._write_to_file(file_msg)
    
    def error(self, message: str, company_id: str = None):
        """Log error message with red color"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        if company_id:
            console_msg = f"{Colors.RED}[{timestamp}] ❌ ERROR: {company_id} - {message}{Colors.END}"
            file_msg = f"[{timestamp}] ERROR: {company_id} - {message}"
        else:
            console_msg = f"{Colors.RED}[{timestamp}] ❌ ERROR: {message}{Colors.END}"
            file_msg = f"[{timestamp}] ERROR: {message}"
        
        print(console_msg)
        self._write_to_file(file_msg)
    
    def warning(self, message: str, company_id: str = None):
        """Log warning message with yellow color"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        if company_id:
            console_msg = f"{Colors.YELLOW}[{timestamp}] ⚠️  WARNING: {company_id} - {message}{Colors.END}"
            file_msg = f"[{timestamp}] WARNING: {company_id} - {message}"
        else:
            console_msg = f"{Colors.YELLOW}[{timestamp}] ⚠️  WARNING: {message}{Colors.END}"
            file_msg = f"[{timestamp}] WARNING: {message}"
        
        print(console_msg)
        self._write_to_file(file_msg)
    
    def analysis_result(self, company_id: str, analysis_data: Dict[str, Any]):
        """Display formatted analysis results"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Header
        header = f"\n{Colors.BOLD}{Colors.CYAN}{'='*60}{Colors.END}"
        company_header = f"{Colors.BOLD}{Colors.WHITE}📊 ANALYSIS RESULT: {company_id}{Colors.END}"
        
        print(header)
        print(company_header)
        print(f"{Colors.CYAN}{'='*60}{Colors.END}")
        
        # Overall Score
        score = analysis_data.get('overall_score', 0)
        score_color = Colors.GREEN if score >= 80 else Colors.YELLOW if score >= 60 else Colors.RED
        print(f"{Colors.BOLD}Overall Score: {score_color}{score:.1f}/100{Colors.END}")
        
        # Key Metrics
        metrics = analysis_data.get('metrics', {})
        if metrics:
            print(f"\n{Colors.BOLD}{Colors.BLUE}📈 Key Metrics:{Colors.END}")
            for metric, value in metrics.items():
                if isinstance(value, (int, float)) and value != 0:
                    metric_name = metric.replace('_', ' ').title()
                    if 'growth' in metric.lower() or 'roe' in metric.lower():
                        print(f"  • {metric_name}: {Colors.CYAN}{value:.2f}%{Colors.END}")
                    else:
                        print(f"  • {metric_name}: {Colors.CYAN}{value:.2f}{Colors.END}")
        
        # Pros
        pros = analysis_data.get('pros', [])
        if pros:
            print(f"\n{Colors.BOLD}{Colors.GREEN}✅ Strengths (Pros):{Colors.END}")
            for i, pro in enumerate(pros[:3], 1):
                print(f"  {i}. {Colors.GREEN}{pro}{Colors.END}")
        
        # Cons
        cons = analysis_data.get('cons', [])
        if cons:
            print(f"\n{Colors.BOLD}{Colors.RED}❌ Areas of Concern (Cons):{Colors.END}")
            for i, con in enumerate(cons[:3], 1):
                print(f"  {i}. {Colors.RED}{con}{Colors.END}")
        
        # Data Quality
        quality_score = analysis_data.get('data_quality_score', 0)
        quality_color = Colors.GREEN if quality_score >= 80 else Colors.YELLOW if quality_score >= 60 else Colors.RED
        print(f"\n{Colors.BOLD}Data Quality: {quality_color}{quality_score:.1f}/100{Colors.END}")
        
        print(f"{Colors.CYAN}{'='*60}{Colors.END}\n")
        
        # Log to file
        file_msg = f"[{timestamp}] ANALYSIS: {company_id} - Score: {score:.1f}, Quality: {quality_score:.1f}"
        self._write_to_file(file_msg)
    
    def _write_to_file(self, message: str):
        """Write message to log file"""
        try:
            with open(self.log_file, 'a') as f:
                f.write(message + "\n")
        except Exception as e:
            print(f"{Colors.RED}Error writing to log file: {str(e)}{Colors.END}")

class FinancialAnalysisCLI:
    """Main CLI application class"""
    
    def __init__(self):
        """Initialize CLI application"""
        self.logger = TerminalLogger()
        self.api_client = EnhancialDataAPI()
        self.ml_analyzer = FinancialMLAnalyzer()
        self.excel_reader = Nifty100ExcelReader()
        
        # Initialize database managers
        try:
            self.mysql_manager = MySQLManager()
            self.use_mysql = True
            self.logger.info("MySQL database connected successfully")
        except Exception as e:
            self.logger.warning(f"MySQL connection failed: {str(e)}")
            self.logger.info("Falling back to local JSON storage")
            self.db_manager = DatabaseManager()
            self.use_mysql = False
        
        self.stats = {
            'companies_processed': 0,
            'successful_analyses': 0,
            'failed_analyses': 0,
            'start_time': datetime.now()
        }
    
    def display_banner(self):
        """Display application banner"""
        banner = f"""
{Colors.BOLD}{Colors.CYAN}
╔══════════════════════════════════════════════════════════════════════════════╗
║                     ML FINANCIAL ANALYSIS SYSTEM                             ║
║                          Terminal Interface v1.0                             ║
╚══════════════════════════════════════════════════════════════════════════════╝
{Colors.END}

{Colors.YELLOW}🏦 Automated Financial Analysis for Nifty100 Companies{Colors.END}
{Colors.BLUE}📊 Real-time API Integration • ML-based Insights • Database Storage{Colors.END}

"""
        print(banner)
    
    def analyze_single_company(self, company_id: str) -> bool:
        """
        Analyze a single company
        
        Args:
            company_id (str): Company identifier
            
        Returns:
            bool: True if successful
        """
        self.logger.info(f"Starting analysis", company_id)
        
        try:
            # Fetch data
            self.logger.info("Fetching financial data from API", company_id)
            company_data = self.api_client.fetch_company_data(company_id)
            
            if not company_data:
                self.logger.error("Failed to fetch data from API", company_id)
                self.stats['failed_analyses'] += 1
                return False
            
            # Perform ML analysis
            self.logger.info("Performing ML analysis", company_id)
            analysis_result = self.ml_analyzer.analyze_company(company_data)
            
            # Store results
            self.logger.info("Storing analysis results", company_id)
            if self.use_mysql:
                storage_success = self.mysql_manager.store_analysis_result(analysis_result)
            else:
                storage_success = self.db_manager.store_analysis(analysis_result)
            
            if not storage_success:
                self.logger.warning("Failed to store results in database", company_id)
            
            # Display results
            self.logger.analysis_result(company_id, analysis_result)
            
            self.stats['successful_analyses'] += 1
            self.stats['companies_processed'] += 1
            
            return True
            
        except Exception as e:
            self.logger.error(f"Analysis failed: {str(e)}", company_id)
            self.stats['failed_analyses'] += 1
            return False
    
    def analyze_batch_companies(self, company_ids: List[str], max_workers: int = 3) -> Dict[str, Any]:
        """
        Analyze multiple companies in batch
        
        Args:
            company_ids (List[str]): List of company identifiers
            max_workers (int): Maximum concurrent workers
            
        Returns:
            Dict: Batch processing results
        """
        self.logger.info(f"Starting batch analysis for {len(company_ids)} companies")
        
        progress_bar = ProgressBar(len(company_ids))
        results = {
            'successful': [],
            'failed': [],
            'total_processed': 0
        }
        
        # Sequential processing to avoid overwhelming the API
        for i, company_id in enumerate(company_ids):
            self.logger.info(f"Processing company {i+1}/{len(company_ids)}", company_id)
            
            if self.analyze_single_company(company_id):
                results['successful'].append(company_id)
            else:
                results['failed'].append(company_id)
            
            results['total_processed'] += 1
            progress_bar.update()
            
            # Rate limiting
            if i < len(company_ids) - 1:
                time.sleep(1)  # 1 second delay between requests
        
        # Display batch results
        self._display_batch_summary(results)
        
        return results
    
    def analyze_all_nifty100(self) -> Dict[str, Any]:
        """
        Analyze all Nifty100 companies from Excel file
        
        Returns:
            Dict: Processing results
        """
        self.logger.info("Loading Nifty100 companies from Excel file")
        
        try:
            companies = self.excel_reader.load_companies_from_excel()
            company_ids = [company['company_id'] for company in companies]
            
            self.logger.info(f"Loaded {len(company_ids)} companies from Excel")
            
            return self.analyze_batch_companies(company_ids)
            
        except Exception as e:
            self.logger.error(f"Failed to load companies from Excel: {str(e)}")
            return {'successful': [], 'failed': [], 'total_processed': 0}
    
    def _display_batch_summary(self, results: Dict[str, Any]):
        """Display batch processing summary"""
        total = results['total_processed']
        successful = len(results['successful'])
        failed = len(results['failed'])
        success_rate = (successful / total * 100) if total > 0 else 0
        
        print(f"\n{Colors.BOLD}{Colors.CYAN}{'='*60}{Colors.END}")
        print(f"{Colors.BOLD}{Colors.WHITE}📊 BATCH PROCESSING SUMMARY{Colors.END}")
        print(f"{Colors.CYAN}{'='*60}{Colors.END}")
        
        print(f"{Colors.BOLD}Total Companies Processed: {Colors.WHITE}{total}{Colors.END}")
        print(f"{Colors.GREEN}Successful Analyses: {successful}{Colors.END}")
        print(f"{Colors.RED}Failed Analyses: {failed}{Colors.END}")
        print(f"{Colors.YELLOW}Success Rate: {success_rate:.1f}%{Colors.END}")
        
        if results['failed']:
            print(f"\n{Colors.RED}Failed Companies:{Colors.END}")
            for company in results['failed']:
                print(f"  • {Colors.RED}{company}{Colors.END}")
        
        print(f"{Colors.CYAN}{'='*60}{Colors.END}\n")
    
    def display_portfolio_summary(self):
        """Display portfolio analysis summary"""
        self.logger.info("Generating portfolio summary")
        
        try:
            if self.use_mysql:
                stats = self.mysql_manager.get_portfolio_statistics()
                top_performers = self.mysql_manager.get_top_performers(10)
            else:
                summary = self.db_manager.get_companies_summary()
                analyses = self.db_manager.load_all_analyses()
                
                # Convert to expected format
                stats = {
                    'summary': {
                        'total_companies': summary.get('total_companies', 0),
                        'avg_score': summary.get('avg_score', 0)
                    }
                }
                
                top_performers = sorted(analyses, 
                                      key=lambda x: x.get('overall_score', 0), 
                                      reverse=True)[:10]
            
            # Display portfolio overview
            print(f"\n{Colors.BOLD}{Colors.CYAN}{'='*60}{Colors.END}")
            print(f"{Colors.BOLD}{Colors.WHITE}📈 PORTFOLIO ANALYSIS SUMMARY{Colors.END}")
            print(f"{Colors.CYAN}{'='*60}{Colors.END}")
            
            summary_data = stats.get('summary', {})
            total_companies = summary_data.get('total_companies', 0)
            avg_score = summary_data.get('avg_score', 0)
            
            print(f"{Colors.BOLD}Total Companies Analyzed: {Colors.WHITE}{total_companies}{Colors.END}")
            print(f"{Colors.BOLD}Average Portfolio Score: {Colors.YELLOW}{avg_score:.1f}/100{Colors.END}")
            
            # Display top performers
            if top_performers:
                print(f"\n{Colors.BOLD}{Colors.GREEN}🏆 TOP 10 PERFORMERS:{Colors.END}")
                print(f"{Colors.CYAN}{'─'*60}{Colors.END}")
                
                for i, performer in enumerate(top_performers[:10], 1):
                    company_id = performer.get('company_id', 'Unknown')
                    score = performer.get('overall_score', 0)
                    score_color = Colors.GREEN if score >= 80 else Colors.YELLOW if score >= 60 else Colors.RED
                    
                    print(f"{Colors.WHITE}{i:2d}. {company_id:<15} {score_color}{score:6.1f}/100{Colors.END}")
            
            print(f"{Colors.CYAN}{'='*60}{Colors.END}\n")
            
        except Exception as e:
            self.logger.error(f"Failed to generate portfolio summary: {str(e)}")
    
    def test_system_components(self):
        """Test all system components"""
        print(f"\n{Colors.BOLD}{Colors.CYAN}🔧 SYSTEM COMPONENT TESTS{Colors.END}\n")
        
        # Test API connection
        print(f"{Colors.BLUE}Testing API connection...{Colors.END}")
        api_test = self.api_client.test_api_connection()
        if api_test.get('connection_test', False):
            print(f"{Colors.GREEN}✅ API connection successful{Colors.END}")
        else:
            print(f"{Colors.RED}❌ API connection failed{Colors.END}")
        
        # Test database connection
        print(f"{Colors.BLUE}Testing database connection...{Colors.END}")
        if self.use_mysql:
            db_test = self.mysql_manager.test_connection()
            if db_test.get('connection_successful', False):
                print(f"{Colors.GREEN}✅ MySQL database connected{Colors.END}")
                print(f"  Records in database: {db_test.get('record_count', 0)}")
            else:
                print(f"{Colors.RED}❌ MySQL database connection failed{Colors.END}")
        else:
            print(f"{Colors.YELLOW}⚠️  Using local JSON storage (MySQL not available){Colors.END}")
        
        # Test Excel reader
        print(f"{Colors.BLUE}Testing Excel file reader...{Colors.END}")
        try:
            companies = self.excel_reader.load_companies_from_excel()
            print(f"{Colors.GREEN}✅ Excel reader working - {len(companies)} companies loaded{Colors.END}")
        except Exception as e:
            print(f"{Colors.RED}❌ Excel reader failed: {str(e)}{Colors.END}")
        
        print(f"\n{Colors.CYAN}System test completed{Colors.END}\n")

def main():
    """Main CLI function"""
    parser = argparse.ArgumentParser(
        description='ML Financial Analysis System - Terminal Interface',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python terminal_cli.py --company TCS                    # Analyze single company
  python terminal_cli.py --batch TCS HDFCBANK DMART      # Analyze multiple companies
  python terminal_cli.py --all                           # Analyze all Nifty100 companies
  python terminal_cli.py --portfolio                     # Show portfolio summary
  python terminal_cli.py --test                          # Test system components
        """
    )
    
    parser.add_argument('--company', type=str, help='Analyze single company by ID')
    parser.add_argument('--batch', nargs='+', help='Analyze multiple companies')
    parser.add_argument('--all', action='store_true', help='Analyze all Nifty100 companies')
    parser.add_argument('--portfolio', action='store_true', help='Display portfolio summary')
    parser.add_argument('--test', action='store_true', help='Test system components')
    parser.add_argument('--workers', type=int, default=3, help='Number of concurrent workers for batch processing')
    
    args = parser.parse_args()
    
    # Initialize CLI application
    cli = FinancialAnalysisCLI()
    cli.display_banner()
    
    try:
        if args.test:
            cli.test_system_components()
        
        elif args.company:
            cli.analyze_single_company(args.company.upper())
        
        elif args.batch:
            company_ids = [company.upper() for company in args.batch]
            cli.analyze_batch_companies(company_ids, args.workers)
        
        elif args.all:
            cli.analyze_all_nifty100()
        
        elif args.portfolio:
            cli.display_portfolio_summary()
        
        else:
            parser.print_help()
            
            # Interactive mode
            print(f"\n{Colors.YELLOW}No arguments provided. Entering interactive mode...{Colors.END}")
            
            while True:
                print(f"\n{Colors.BOLD}Available options:{Colors.END}")
                print(f"1. Analyze single company")
                print(f"2. Analyze multiple companies")
                print(f"3. Analyze all Nifty100 companies")
                print(f"4. Show portfolio summary")
                print(f"5. Test system components")
                print(f"6. Exit")
                
                choice = input(f"\n{Colors.CYAN}Enter your choice (1-6): {Colors.END}").strip()
                
                if choice == '1':
                    company_id = input(f"{Colors.CYAN}Enter company ID: {Colors.END}").strip().upper()
                    if company_id:
                        cli.analyze_single_company(company_id)
                
                elif choice == '2':
                    companies_input = input(f"{Colors.CYAN}Enter company IDs (comma-separated): {Colors.END}").strip()
                    if companies_input:
                        company_ids = [c.strip().upper() for c in companies_input.split(',')]
                        cli.analyze_batch_companies(company_ids)
                
                elif choice == '3':
                    confirm = input(f"{Colors.YELLOW}This will process all Nifty100 companies. Continue? (y/N): {Colors.END}")
                    if confirm.lower() == 'y':
                        cli.analyze_all_nifty100()
                
                elif choice == '4':
                    cli.display_portfolio_summary()
                
                elif choice == '5':
                    cli.test_system_components()
                
                elif choice == '6':
                    print(f"{Colors.GREEN}Goodbye!{Colors.END}")
                    break
                
                else:
                    print(f"{Colors.RED}Invalid choice. Please try again.{Colors.END}")
    
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Process interrupted by user{Colors.END}")
        sys.exit(1)
    
    except Exception as e:
        cli.logger.error(f"Unexpected error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()