import boto3
import pandas as pd
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
import json
from typing import Dict, List, Optional

class AWSCostAnalyzer:
    """
    AWS Cost Analyzer for UHCI Migration Project
    Extracts detailed cost data from AWS Cost Explorer API
    """
    
    def __init__(self, profile_name: Optional[str] = None, sso_session: Optional[str] = None):
        """
        Initialize AWS Cost Analyzer
        
        Args:
            profile_name: AWS profile name (for SSO or regular profiles)
            sso_session: SSO session name (optional)
        """
        load_dotenv()
        
        # Initialize AWS session (supports SSO)
        try:
            if profile_name:
                self.session = boto3.Session(profile_name=profile_name)
                print(f"Using AWS profile: {profile_name}")
            else:
                self.session = boto3.Session()
                print("Using default AWS profile")
            
            # Test the session by getting caller identity
            sts_client = self.session.client('sts')
            identity = sts_client.get_caller_identity()
            print(f"Authenticated as: {identity.get('Arn', 'Unknown')}")
            print(f"Account ID: {identity.get('Account', 'Unknown')}")
            
        except Exception as e:
            print(f"AWS authentication failed: {e}")
            print("Please ensure you're logged in with AWS SSO or have valid credentials")
            raise
        
        self.cost_explorer = self.session.client('ce')
        
        # Account mappings for UHCI environments
        self.accounts = {
            'non-prod': os.getenv('UHCI_NONPROD_ACCOUNT_ID'),
            'stage': os.getenv('UHCI_STAGE_ACCOUNT_ID'),
            'prod': os.getenv('UHCI_PROD_ACCOUNT_ID')
        }
        
        print(f"Initialized AWS Cost Analyzer for UHCI Migration")
        print(f"Configured accounts: {list(self.accounts.keys())}")
    
    def get_cost_and_usage(self, 
                          start_date: str, 
                          end_date: str, 
                          granularity: str = 'MONTHLY',
                          metrics: List[str] = None,
                          group_by: List[Dict] = None,
                          filter_expression: Dict = None) -> Dict:
        """
        Get cost and usage data from AWS Cost Explorer
        
        Args:
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            granularity: DAILY, MONTHLY, or HOURLY
            metrics: List of metrics to retrieve
            group_by: Group by dimensions
            filter_expression: Filter expression for the query
        
        Returns:
            Cost and usage data
        """
        
        if metrics is None:
            metrics = ['BlendedCost', 'UnblendedCost', 'UsageQuantity']
        
        if group_by is None:
            group_by = [
                {'Type': 'DIMENSION', 'Key': 'SERVICE'},
                {'Type': 'DIMENSION', 'Key': 'LINKED_ACCOUNT'}
            ]
        
        try:
            response = self.cost_explorer.get_cost_and_usage(
                TimePeriod={
                    'Start': start_date,
                    'End': end_date
                },
                Granularity=granularity,
                Metrics=metrics,
                GroupBy=group_by,
                Filter=filter_expression
            )
            
            return response
        
        except Exception as e:
            print(f"Error retrieving cost data: {str(e)}")
            return None
    
    def get_uhci_monthly_costs(self, year: int, month: int) -> pd.DataFrame:
        """
        Get monthly costs for all UHCI accounts
        
        Args:
            year: Year (e.g., 2025)
            month: Month (1-12)
        
        Returns:
            DataFrame with detailed cost breakdown
        """
        
        # Calculate date range for the month
        start_date = datetime(year, month, 1)
        if month == 12:
            end_date = datetime(year + 1, 1, 1)
        else:
            end_date = datetime(year, month + 1, 1)
        
        start_str = start_date.strftime('%Y-%m-%d')
        end_str = end_date.strftime('%Y-%m-%d')
        
        print(f"Fetching UHCI costs for {start_str} to {end_str}")
        
        # Create filter for UHCI accounts
        account_filter = {
            'Dimensions': {
                'Key': 'LINKED_ACCOUNT',
                'Values': [acc_id for acc_id in self.accounts.values() if acc_id]
            }
        }
        
        # Get detailed cost data
        cost_data = self.get_cost_and_usage(
            start_date=start_str,
            end_date=end_str,
            granularity='MONTHLY',
            group_by=[
                {'Type': 'DIMENSION', 'Key': 'SERVICE'},
                {'Type': 'DIMENSION', 'Key': 'LINKED_ACCOUNT'},
                {'Type': 'DIMENSION', 'Key': 'USAGE_TYPE'}
            ],
            filter_expression=account_filter
        )
        
        if not cost_data:
            return pd.DataFrame()
        
        # Parse response into DataFrame
        rows = []
        
        for result_by_time in cost_data['ResultsByTime']:
            period_start = result_by_time['TimePeriod']['Start']
            
            for group in result_by_time['Groups']:
                # Extract dimensions
                service = group['Keys'][0] if len(group['Keys']) > 0 else 'Unknown'
                account_id = group['Keys'][1] if len(group['Keys']) > 1 else 'Unknown'
                usage_type = group['Keys'][2] if len(group['Keys']) > 2 else 'Unknown'
                
                # Map account ID to environment
                environment = 'unknown'
                for env, acc_id in self.accounts.items():
                    if acc_id == account_id:
                        environment = env
                        break
                
                # Extract metrics
                blended_cost = float(group['Metrics']['BlendedCost']['Amount'])
                unblended_cost = float(group['Metrics']['UnblendedCost']['Amount'])
                usage_quantity = float(group['Metrics']['UsageQuantity']['Amount'])
                
                rows.append({
                    'period': period_start,
                    'environment': environment,
                    'account_id': account_id,
                    'service': service,
                    'usage_type': usage_type,
                    'blended_cost': blended_cost,
                    'unblended_cost': unblended_cost,
                    'usage_quantity': usage_quantity,
                    'currency': group['Metrics']['BlendedCost']['Unit']
                })
        
        df = pd.DataFrame(rows)
        
        if not df.empty:
            # Sort by cost descending
            df = df.sort_values('blended_cost', ascending=False)
            
            print(f"Retrieved {len(df)} cost items")
            print(f"Total monthly cost: ${df['blended_cost'].sum():.2f}")
        
        return df
    
    def get_year_to_date_costs(self, year: int, current_month: int) -> pd.DataFrame:
        """
        Get year-to-date costs for UHCI accounts
        
        Args:
            year: Year to analyze
            current_month: Current month (1-12)
        
        Returns:
            DataFrame with YTD cost data
        """
        
        all_months_data = []
        
        for month in range(1, current_month + 1):
            monthly_data = self.get_uhci_monthly_costs(year, month)
            if not monthly_data.empty:
                monthly_data['month'] = month
                all_months_data.append(monthly_data)
        
        if all_months_data:
            return pd.concat(all_months_data, ignore_index=True)
        else:
            return pd.DataFrame()
    
    def estimate_annual_cost(self, ytd_data: pd.DataFrame, current_month: int) -> Dict:
        """
        Estimate annual cost based on year-to-date data
        
        Args:
            ytd_data: Year-to-date cost data
            current_month: Current month
        
        Returns:
            Dictionary with cost estimates
        """
        
        if ytd_data.empty:
            return {}
        
        # Calculate monthly averages
        monthly_totals = ytd_data.groupby('month')['blended_cost'].sum()
        avg_monthly_cost = monthly_totals.mean()
        
        # Calculate YTD total
        ytd_total = ytd_data['blended_cost'].sum()
        
        # Estimate remaining months
        remaining_months = 12 - current_month
        estimated_remaining = avg_monthly_cost * remaining_months
        
        # Annual estimate
        estimated_annual = ytd_total + estimated_remaining
        
        # Calculate growth trend
        if len(monthly_totals) > 1:
            growth_rate = (monthly_totals.iloc[-1] - monthly_totals.iloc[0]) / monthly_totals.iloc[0]
        else:
            growth_rate = 0
        
        return {
            'ytd_total': ytd_total,
            'avg_monthly_cost': avg_monthly_cost,
            'estimated_remaining': estimated_remaining,
            'estimated_annual': estimated_annual,
            'growth_rate': growth_rate,
            'months_analyzed': current_month,
            'remaining_months': remaining_months
        }