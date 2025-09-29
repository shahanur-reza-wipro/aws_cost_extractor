import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import os

class CostReportGenerator:
    """
    Generate comprehensive cost reports and visualizations for UHCI migration
    """
    
    def __init__(self, output_dir: str = "reports"):
        """
        Initialize report generator
        
        Args:
            output_dir: Directory to save reports
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        # Set style for matplotlib
        plt.style.use('seaborn-v0_8')
        sns.set_palette("husl")
    
    def generate_monthly_summary_report(self, df: pd.DataFrame, year: int, month: int) -> str:
        """
        Generate monthly summary report
        
        Args:
            df: Monthly cost data
            year: Year
            month: Month
        
        Returns:
            Path to generated report file
        """
        
        if df.empty:
            print("No data available for report generation")
            return None
        
        # Create summary statistics
        total_cost = df['blended_cost'].sum()
        service_costs = df.groupby('service')['blended_cost'].sum().sort_values(ascending=False)
        env_costs = df.groupby('environment')['blended_cost'].sum().sort_values(ascending=False)
        
        # Generate report
        report_date = datetime(year, month, 1).strftime('%B %Y')
        filename = f"UHCI_Monthly_Cost_Report_{year}_{month:02d}.html"
        filepath = os.path.join(self.output_dir, filename)
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>UHCI AWS Cost Report - {report_date}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                .header {{ background-color: #232F3E; color: white; padding: 20px; border-radius: 5px; }}
                .summary-box {{ background-color: #f8f9fa; padding: 15px; margin: 20px 0; border-radius: 5px; }}
                .cost-highlight {{ font-size: 24px; font-weight: bold; color: #FF9900; }}
                table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
                th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
                th {{ background-color: #232F3E; color: white; }}
                .environment-prod {{ background-color: #ffebee; }}
                .environment-stage {{ background-color: #fff3e0; }}
                .environment-non-prod {{ background-color: #e8f5e8; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>UHCI AWS Migration Cost Report</h1>
                <h2>{report_date}</h2>
                <p>Generated for Wipro - AWS Funded Migration Project</p>
            </div>
            
            <div class="summary-box">
                <h3>Executive Summary</h3>
                <p class="cost-highlight">Total Monthly Cost: ${total_cost:.2f}</p>
                <p>Number of Services: {len(service_costs)}</p>
                <p>Number of Environments: {len(env_costs)}</p>
                <p>Total Line Items: {len(df)}</p>
            </div>
            
            <h3>Cost by Environment</h3>
            <table>
                <tr><th>Environment</th><th>Cost (USD)</th><th>Percentage</th></tr>
        """
        
        for env, cost in env_costs.items():
            percentage = (cost / total_cost) * 100
            env_class = f"environment-{env.replace('-', '')}"
            html_content += f"""
                <tr class="{env_class}">
                    <td>{env.upper()}</td>
                    <td>${cost:.2f}</td>
                    <td>{percentage:.1f}%</td>
                </tr>
            """
        
        html_content += """
            </table>
            
            <h3>Top 10 Services by Cost</h3>
            <table>
                <tr><th>Service</th><th>Cost (USD)</th><th>Percentage</th></tr>
        """
        
        top_services = service_costs.head(10)
        for service, cost in top_services.items():
            percentage = (cost / total_cost) * 100
            html_content += f"""
                <tr>
                    <td>{service}</td>
                    <td>${cost:.2f}</td>
                    <td>{percentage:.1f}%</td>
                </tr>
            """
        
        html_content += """
            </table>
            
            <div class="summary-box">
                <h3>Key Insights</h3>
                <ul>
        """
        
        # Add insights
        if not env_costs.empty:
            highest_env = env_costs.index[0]
            highest_env_cost = env_costs.iloc[0]
            html_content += f"<li>Highest spending environment: {highest_env.upper()} (${highest_env_cost:.2f})</li>"
        
        if not service_costs.empty:
            highest_service = service_costs.index[0]
            highest_service_cost = service_costs.iloc[0]
            html_content += f"<li>Highest cost service: {highest_service} (${highest_service_cost:.2f})</li>"
        
        html_content += """
                </ul>
            </div>
            
            <div class="summary-box">
                <p><strong>Report generated on:</strong> {}</p>
                <p><strong>Project:</strong> UHCI Migration to AWS</p>
                <p><strong>Funding Source:</strong> AWS</p>
                <p><strong>Implementation Partner:</strong> Wipro</p>
            </div>
        </body>
        </html>
        """.format(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
        with open(filepath, 'w') as f:
            f.write(html_content)
        
        print(f"Monthly report generated: {filepath}")
        return filepath
    
    def create_cost_visualizations(self, df: pd.DataFrame, year: int, month: int):
        """
        Create comprehensive cost visualizations
        
        Args:
            df: Cost data
            year: Year
            month: Month
        """
        
        if df.empty:
            return
        
        # 1. Cost by Environment - Pie Chart
        env_costs = df.groupby('environment')['blended_cost'].sum()
        
        fig1, ax1 = plt.subplots(figsize=(10, 8))
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7']
        wedges, texts, autotexts = ax1.pie(env_costs.values, labels=env_costs.index, 
                                          autopct='%1.1f%%', startangle=90, colors=colors)
        ax1.set_title(f'UHCI AWS Costs by Environment - {datetime(year, month, 1).strftime("%B %Y")}', 
                     fontsize=16, fontweight='bold')
        
        # Add cost values to labels
        for i, (label, value) in enumerate(zip(env_costs.index, env_costs.values)):
            texts[i].set_text(f'{label.upper()}\n${value:.2f}')
        
        plt.tight_layout()
        pie_chart_path = os.path.join(self.output_dir, f'environment_costs_{year}_{month:02d}.png')
        plt.savefig(pie_chart_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        # 2. Top Services Bar Chart
        service_costs = df.groupby('service')['blended_cost'].sum().sort_values(ascending=False).head(10)
        
        fig2, ax2 = plt.subplots(figsize=(12, 8))
        bars = ax2.bar(range(len(service_costs)), service_costs.values, color='#FF9900')
        ax2.set_xlabel('AWS Services', fontsize=12)
        ax2.set_ylabel('Cost (USD)', fontsize=12)
        ax2.set_title(f'Top 10 AWS Services by Cost - {datetime(year, month, 1).strftime("%B %Y")}', 
                     fontsize=16, fontweight='bold')
        ax2.set_xticks(range(len(service_costs)))
        ax2.set_xticklabels(service_costs.index, rotation=45, ha='right')
        
        # Add value labels on bars
        for i, (bar, value) in enumerate(zip(bars, service_costs.values)):
            ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + value*0.01,
                    f'${value:.2f}', ha='center', va='bottom', fontsize=10)
        
        plt.tight_layout()
        bar_chart_path = os.path.join(self.output_dir, f'service_costs_{year}_{month:02d}.png')
        plt.savefig(bar_chart_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        # 3. Interactive Plotly visualization
        self._create_interactive_dashboard(df, year, month)
        
        print(f"Visualizations saved to {self.output_dir}")
    
    def _create_interactive_dashboard(self, df: pd.DataFrame, year: int, month: int):
        """
        Create interactive Plotly dashboard
        """
        
        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Cost by Environment', 'Cost by Service (Top 10)', 
                          'Cost Distribution', 'Usage Types'),
            specs=[[{"type": "pie"}, {"type": "bar"}],
                   [{"type": "histogram"}, {"type": "bar"}]]
        )
        
        # Environment pie chart
        env_costs = df.groupby('environment')['blended_cost'].sum()
        fig.add_trace(
            go.Pie(labels=env_costs.index, values=env_costs.values, name="Environment"),
            row=1, col=1
        )
        
        # Service bar chart
        service_costs = df.groupby('service')['blended_cost'].sum().sort_values(ascending=False).head(10)
        fig.add_trace(
            go.Bar(x=service_costs.index, y=service_costs.values, name="Services"),
            row=1, col=2
        )
        
        # Cost distribution histogram
        fig.add_trace(
            go.Histogram(x=df['blended_cost'], name="Cost Distribution"),
            row=2, col=1
        )
        
        # Usage types
        usage_costs = df.groupby('usage_type')['blended_cost'].sum().sort_values(ascending=False).head(10)
        fig.add_trace(
            go.Bar(x=usage_costs.values, y=usage_costs.index, orientation='h', name="Usage Types"),
            row=2, col=2
        )
        
        # Update layout
        fig.update_layout(
            title_text=f"UHCI AWS Cost Analysis Dashboard - {datetime(year, month, 1).strftime('%B %Y')}",
            title_x=0.5,
            height=800,
            showlegend=False
        )
        
        # Save interactive dashboard
        dashboard_path = os.path.join(self.output_dir, f'interactive_dashboard_{year}_{month:02d}.html')
        fig.write_html(dashboard_path)
        
        print(f"Interactive dashboard saved: {dashboard_path}")
    
    def generate_annual_projection_report(self, estimation_data: dict, year: int) -> str:
        """
        Generate annual cost projection report
        
        Args:
            estimation_data: Cost estimation data
            year: Year
        
        Returns:
            Path to generated report
        """
        
        filename = f"UHCI_Annual_Projection_{year}.html"
        filepath = os.path.join(self.output_dir, filename)
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>UHCI Annual Cost Projection - {year}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                .header {{ background-color: #232F3E; color: white; padding: 20px; border-radius: 5px; }}
                .projection-box {{ background-color: #e8f5e8; padding: 20px; margin: 20px 0; border-radius: 5px; border-left: 5px solid #4CAF50; }}
                .warning-box {{ background-color: #fff3cd; padding: 15px; margin: 20px 0; border-radius: 5px; border-left: 5px solid #ffc107; }}
                .cost-highlight {{ font-size: 28px; font-weight: bold; color: #FF9900; }}
                .metric {{ display: inline-block; margin: 10px 20px; }}
                .metric-value {{ font-size: 20px; font-weight: bold; color: #232F3E; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>UHCI Annual Cost Projection</h1>
                <h2>Year {year} - AWS Migration Project</h2>
                <p>Funding Analysis for Wipro-AWS Partnership</p>
            </div>
            
            <div class="projection-box">
                <h3>Annual Cost Estimate</h3>
                <p class="cost-highlight">${estimation_data.get('estimated_annual', 0):.2f}</p>
                
                <div class="metric">
                    <div>Year-to-Date Actual</div>
                    <div class="metric-value">${estimation_data.get('ytd_total', 0):.2f}</div>
                </div>
                
                <div class="metric">
                    <div>Average Monthly</div>
                    <div class="metric-value">${estimation_data.get('avg_monthly_cost', 0):.2f}</div>
                </div>
                
                <div class="metric">
                    <div>Projected Remaining</div>
                    <div class="metric-value">${estimation_data.get('estimated_remaining', 0):.2f}</div>
                </div>
            </div>
            
            <div class="warning-box">
                <h3>Important Notes</h3>
                <ul>
                    <li>Projection based on {estimation_data.get('months_analyzed', 0)} months of actual data</li>
                    <li>Growth rate: {estimation_data.get('growth_rate', 0)*100:.1f}% month-over-month</li>
                    <li>Remaining months to project: {estimation_data.get('remaining_months', 0)}</li>
                    <li>This estimate assumes current usage patterns continue</li>
                    <li>Actual costs may vary based on seasonal usage, scaling, and optimization efforts</li>
                </ul>
            </div>
            
            <h3>Funding Recommendation</h3>
            <p>Based on current spending patterns, the recommended AWS funding allocation for UHCI services should be:</p>
            <ul>
                <li><strong>Conservative Estimate:</strong> ${estimation_data.get('estimated_annual', 0) * 1.1:.2f} (10% buffer)</li>
                <li><strong>Growth-Adjusted:</strong> ${estimation_data.get('estimated_annual', 0) * (1 + max(0.1, estimation_data.get('growth_rate', 0) * 2)):.2f}</li>
            </ul>
            
            <div class="projection-box">
                <p><strong>Report generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                <p><strong>Next review recommended:</strong> Monthly basis for accuracy</p>
            </div>
        </body>
        </html>
        """
        
        with open(filepath, 'w') as f:
            f.write(html_content)
        
        print(f"Annual projection report generated: {filepath}")
        return filepath
    
    def export_to_excel(self, df: pd.DataFrame, estimation_data: dict, year: int, month: int) -> str:
        """
        Export detailed data to Excel for further analysis
        
        Args:
            df: Cost data
            estimation_data: Annual estimation data
            year: Year
            month: Month
        
        Returns:
            Path to Excel file
        """
        
        filename = f"UHCI_Cost_Analysis_{year}_{month:02d}.xlsx"
        filepath = os.path.join(self.output_dir, filename)
        
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            # Raw data
            df.to_excel(writer, sheet_name='Raw_Data', index=False)
            
            # Summary by environment
            env_summary = df.groupby('environment').agg({
                'blended_cost': ['sum', 'mean', 'count'],
                'usage_quantity': 'sum'
            }).round(2)
            env_summary.to_excel(writer, sheet_name='Environment_Summary')
            
            # Summary by service
            service_summary = df.groupby('service').agg({
                'blended_cost': ['sum', 'mean', 'count'],
                'usage_quantity': 'sum'
            }).round(2)
            service_summary.to_excel(writer, sheet_name='Service_Summary')
            
            # Annual projection
            if estimation_data:
                projection_df = pd.DataFrame([estimation_data])
                projection_df.to_excel(writer, sheet_name='Annual_Projection', index=False)
        
        print(f"Excel export saved: {filepath}")
        return filepath