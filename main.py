#!/usr/bin/env python3
"""
UHCI AWS Cost Analysis Main Script
Wipro - AWS Migration Project

This script provides comprehensive cost analysis for UHCI services across
Non-prod, Stage, and Production environments.
"""

import argparse
import sys
from datetime import datetime, timedelta
import pandas as pd

from aws_cost_analyzer import AWSCostAnalyzer
from cost_report_generator import CostReportGenerator

def main():
    parser = argparse.ArgumentParser(description='UHCI AWS Cost Analysis Tool')
    parser.add_argument('--profile', type=str, help='AWS profile name (for SSO or regular profiles)')
    parser.add_argument('--year', type=int, default=datetime.now().year, help='Year to analyze')
    parser.add_argument('--month', type=int, default=datetime.now().month, help='Month to analyze')
    parser.add_argument('--annual', action='store_true', help='Generate annual projection')
    parser.add_argument('--output-dir', type=str, default='reports', help='Output directory for reports')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("UHCI AWS Cost Analysis Tool")
    print("Wipro - AWS Migration Project")
    print("=" * 60)
    
    # Check if user needs to login to SSO
    if args.profile:
        print(f"Using AWS profile: {args.profile}")
        print("Note: If using SSO, ensure you're logged in:")
        print(f"  aws sso login --profile {args.profile}")
    else:
        print("Using default AWS profile")
        print("Note: If using SSO, ensure you're logged in:")
        print("  aws sso login")
    
    try:
        # Initialize analyzer
        analyzer = AWSCostAnalyzer(profile_name=args.profile)
        report_generator = CostReportGenerator(output_dir=args.output_dir)
        
        if args.annual:
            # Generate annual analysis
            print(f"\nGenerating annual cost analysis for {args.year}...")
            
            # Get year-to-date data
            ytd_data = analyzer.get_year_to_date_costs(args.year, args.month)
            
            if ytd_data.empty:
                print("No cost data found for year-to-date analysis")
                return
            
            # Generate annual projection
            estimation = analyzer.estimate_annual_cost(ytd_data, args.month)
            
            # Create reports
            report_generator.generate_annual_projection_report(estimation, args.year)
            report_generator.export_to_excel(ytd_data, estimation, args.year, args.month)
            
            # Print summary
            print(f"\nAnnual Cost Projection Summary:")
            print(f"Year-to-Date Total: ${estimation['ytd_total']:.2f}")
            print(f"Average Monthly Cost: ${estimation['avg_monthly_cost']:.2f}")
            print(f"Estimated Annual Cost: ${estimation['estimated_annual']:.2f}")
            print(f"Growth Rate: {estimation['growth_rate']*100:.1f}%")
            
        else:
            # Generate monthly analysis
            print(f"\nAnalyzing costs for {args.year}-{args.month:02d}...")
            
            # Get monthly data
            monthly_data = analyzer.get_uhci_monthly_costs(args.year, args.month)
            
            if monthly_data.empty:
                print("No cost data found for the specified month")
                return
            
            # Generate reports and visualizations
            report_generator.generate_monthly_summary_report(monthly_data, args.year, args.month)
            report_generator.create_cost_visualizations(monthly_data, args.year, args.month)
            report_generator.export_to_excel(monthly_data, {}, args.year, args.month)
            
            # Print summary
            print(f"\nMonthly Cost Summary:")
            print(f"Total Cost: ${monthly_data['blended_cost'].sum():.2f}")
            print(f"Number of Services: {monthly_data['service'].nunique()}")
            print(f"Cost Items: {len(monthly_data)}")
            
            # Top services
            top_services = monthly_data.groupby('service')['blended_cost'].sum().sort_values(ascending=False).head(5)
            print(f"\nTop 5 Services by Cost:")
            for service, cost in top_services.items():
                print(f"  {service}: ${cost:.2f}")
            
            # Environment breakdown
            env_costs = monthly_data.groupby('environment')['blended_cost'].sum()
            print(f"\nCost by Environment:")
            for env, cost in env_costs.items():
                print(f"  {env.upper()}: ${cost:.2f}")
        
        print(f"\nReports generated in: {args.output_dir}")
        print("Analysis complete!")
        
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)

def quick_monthly_analysis(year=None, month=None):
    """
    Quick function for monthly analysis without command line args
    """
    if year is None:
        year = datetime.now().year
    if month is None:
        month = datetime.now().month
    
    analyzer = AWSCostAnalyzer()
    report_generator = CostReportGenerator()
    
    print(f"Analyzing UHCI costs for {year}-{month:02d}...")
    
    monthly_data = analyzer.get_uhci_monthly_costs(year, month)
    
    if not monthly_data.empty:
        report_generator.generate_monthly_summary_report(monthly_data, year, month)
        report_generator.create_cost_visualizations(monthly_data, year, month)
        
        total_cost = monthly_data['blended_cost'].sum()
        print(f"Total monthly cost: ${total_cost:.2f}")
        
        return monthly_data
    else:
        print("No cost data found")
        return None

def quick_annual_projection(year=None, current_month=None):
    """
    Quick function for annual projection
    """
    if year is None:
        year = datetime.now().year
    if current_month is None:
        current_month = datetime.now().month
    
    analyzer = AWSCostAnalyzer()
    report_generator = CostReportGenerator()
    
    print(f"Generating annual projection for {year}...")
    
    ytd_data = analyzer.get_year_to_date_costs(year, current_month)
    
    if not ytd_data.empty:
        estimation = analyzer.estimate_annual_cost(ytd_data, current_month)
        report_generator.generate_annual_projection_report(estimation, year)
        
        print(f"Estimated annual cost: ${estimation['estimated_annual']:.2f}")
        
        return estimation
    else:
        print("No YTD data found")
        return None

if __name__ == "__main__":
    main()