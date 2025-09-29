#!/usr/bin/env python3
"""
Sample usage and testing script for UHCI AWS Cost Analysis
"""

import os
import sys
from datetime import datetime
from pathlib import Path

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

def test_basic_functionality():
    """Test basic functionality without AWS credentials"""
    print("🧪 Testing basic functionality...")
    
    try:
        # Test imports
        from aws_cost_analyzer import AWSCostAnalyzer
        from cost_report_generator import CostReportGenerator
        print("✅ Imports successful")
        
        # Test report generator (doesn't need AWS)
        report_gen = CostReportGenerator("test_reports")
        print("✅ Report generator initialized")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Please install dependencies: pip install -r requirements.txt")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def create_sample_data():
    """Create sample data for testing reports"""
    import pandas as pd
    
    # Sample cost data
    sample_data = [
        {
            'period': '2025-09-01',
            'environment': 'prod',
            'account_id': '123456789014',
            'service': 'Amazon Elastic Compute Cloud',
            'usage_type': 'US-East-1-BoxUsage:t3.medium',
            'blended_cost': 1250.50,
            'unblended_cost': 1250.50,
            'usage_quantity': 744.0,
            'currency': 'USD'
        },
        {
            'period': '2025-09-01',
            'environment': 'stage',
            'account_id': '123456789013',
            'service': 'Amazon Relational Database Service',
            'usage_type': 'US-East-1-InstanceUsage:db.t3.small',
            'blended_cost': 425.75,
            'unblended_cost': 425.75,
            'usage_quantity': 744.0,
            'currency': 'USD'
        },
        {
            'period': '2025-09-01',
            'environment': 'non-prod',
            'account_id': '123456789012',
            'service': 'Amazon Simple Storage Service',
            'usage_type': 'US-East-1-TimedStorage-ByteHrs',
            'blended_cost': 89.25,
            'unblended_cost': 89.25,
            'usage_quantity': 1000000.0,
            'currency': 'USD'
        },
        {
            'period': '2025-09-01',
            'environment': 'prod',
            'account_id': '123456789014',
            'service': 'AWS Lambda',
            'usage_type': 'US-East-1-Request',
            'blended_cost': 15.50,
            'unblended_cost': 15.50,
            'usage_quantity': 5000000.0,
            'currency': 'USD'
        },
        {
            'period': '2025-09-01',
            'environment': 'stage',
            'account_id': '123456789013',
            'service': 'Amazon CloudWatch',
            'usage_type': 'US-East-1-MetricMonitorUsage',
            'blended_cost': 45.30,
            'unblended_cost': 45.30,
            'usage_quantity': 1500.0,
            'currency': 'USD'
        }
    ]
    
    return pd.DataFrame(sample_data)

def test_report_generation():
    """Test report generation with sample data"""
    print("\n📊 Testing report generation...")
    
    try:
        from cost_report_generator import CostReportGenerator
        import pandas as pd
        
        # Create sample data
        sample_df = create_sample_data()
        
        # Initialize report generator
        report_gen = CostReportGenerator("sample_reports")
        
        # Generate monthly report
        report_path = report_gen.generate_monthly_summary_report(sample_df, 2025, 9)
        if report_path and os.path.exists(report_path):
            print(f"✅ Monthly report generated: {report_path}")
        
        # Generate Excel export
        excel_path = report_gen.export_to_excel(sample_df, {}, 2025, 9)
        if excel_path and os.path.exists(excel_path):
            print(f"✅ Excel export generated: {excel_path}")
        
        # Test annual projection
        estimation_data = {
            'ytd_total': 2500.0,
            'avg_monthly_cost': 1825.30,
            'estimated_remaining': 5475.90,
            'estimated_annual': 21903.60,
            'growth_rate': 0.05,
            'months_analyzed': 9,
            'remaining_months': 3
        }
        
        annual_path = report_gen.generate_annual_projection_report(estimation_data, 2025)
        if annual_path and os.path.exists(annual_path):
            print(f"✅ Annual projection generated: {annual_path}")
        
        return True
        
    except Exception as e:
        print(f"❌ Report generation failed: {e}")
        return False

def display_sample_usage():
    """Display sample usage examples"""
    print("\n" + "="*60)
    print("📚 Sample Usage Examples")
    print("="*60)
    
    print("""
# Basic monthly analysis
python main.py

# Specific month analysis  
python main.py --year 2025 --month 8

# Annual projection
python main.py --annual --year 2025 --month 9

# Custom output directory
python main.py --output-dir "C:\\Reports\\UHCI" --annual

# Using specific AWS profile
python main.py --profile uhci-prod --year 2025 --month 9
""")

def main():
    """Main test function"""
    print("🧪 UHCI AWS Cost Analysis - Test & Sample Script")
    print("="*55)
    
    # Test basic functionality
    if not test_basic_functionality():
        print("\n❌ Basic functionality test failed")
        return
    
    # Test report generation
    if test_report_generation():
        print("\n✅ All tests passed!")
        print("\n📁 Sample reports generated in 'sample_reports' directory")
        print("   Open the HTML files in your browser to see the format")
    else:
        print("\n⚠️  Some tests failed")
    
    # Display usage examples
    display_sample_usage()
    
    print("\n" + "="*55)
    print("🎯 Ready for Production Use!")
    print("="*55)
    print("1. Update .env file with real AWS account IDs")
    print("2. Configure AWS credentials (aws configure)")
    print("3. Run: python main.py --year 2025 --month 9")
    print("4. Share reports with AWS funding team")

if __name__ == "__main__":
    main()