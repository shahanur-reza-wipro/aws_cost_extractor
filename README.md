# UHCI AWS Cost Analysis Tool

This tool helps track and analyze AWS costs for the UHCI migration project across Non-prod, Stage, and Production environments. It's designed to provide detailed cost reporting for Wipro's AWS-funded migration project.

## Features

- **Monthly Cost Analysis**: Detailed breakdown of costs by service, environment, and usage type
- **Annual Cost Projection**: Estimates annual costs based on year-to-date data
- **Multiple Report Formats**: HTML reports, Excel exports, and interactive visualizations
- **Environment Tracking**: Separate analysis for Non-prod, Stage, and Production accounts
- **Service-Level Detail**: Identify which AWS services are driving costs

## Prerequisites

1. **AWS Access**: You need programmatic access to AWS with Cost Explorer permissions
2. **Python 3.8+**: Ensure Python is installed
3. **AWS CLI**: Configured with appropriate credentials
4. **AWS SSO**: If using SSO authentication (recommended for enterprise)

## Setup Instructions

### 1. Install Dependencies

```powershell
# Navigate to the project directory
cd "c:\Projects\UHG\AWS Cost"

# Install required Python packages
pip install -r requirements.txt
```

### 2. Configure AWS Authentication

#### Option A: AWS SSO (Recommended for Enterprise)
```powershell
# Configure SSO profile
aws configure sso --profile uhci-prod

# Login to SSO (required before each use)
aws sso login --profile uhci-prod

# Test authentication
aws sts get-caller-identity --profile uhci-prod
```

#### Option B: AWS CLI with Access Keys
```powershell
aws configure --profile uhci-prod
```

#### Option C: Environment Variables (not recommended for SSO)
Copy `.env.example` to `.env` and fill in your configuration:
```powershell
copy .env.example .env
# Edit .env file with your settings
```

### 3. Update Account Configuration

Edit the `.env` file and update the UHCI account IDs:
- `UHCI_NONPROD_ACCOUNT_ID`: Your Non-production AWS account ID
- `UHCI_STAGE_ACCOUNT_ID`: Your Staging AWS account ID  
- `UHCI_PROD_ACCOUNT_ID`: Your Production AWS account ID

## Usage

### Quick Start with SSO

```powershell
# Setup SSO (one-time)
.\sso_quick_start.ps1 -Setup

# Monthly analysis with SSO
.\sso_quick_start.ps1 -Profile uhci-prod

# Annual projection with SSO
.\sso_quick_start.ps1 -Profile uhci-prod -Annual
```

### Command Line Interface

#### Monthly Cost Analysis
```powershell
# Analyze current month with SSO
python main.py --profile uhci-prod

# Analyze specific month
python main.py --profile uhci-prod --year 2025 --month 9

# Use default profile (if SSO is default)
python main.py --year 2025 --month 9
```

#### Annual Cost Projection
```powershell
# Generate annual projection with SSO
python main.py --profile uhci-prod --annual --year 2025 --month 9
```

#### Custom Output Directory
```powershell
python main.py --profile uhci-prod --output-dir "C:\Reports\UHCI" --annual
```

### Python Script Usage

```python
from main import quick_monthly_analysis, quick_annual_projection

# Quick monthly analysis
monthly_data = quick_monthly_analysis(2025, 9)

# Quick annual projection
annual_estimate = quick_annual_projection(2025, 9)
```

## Generated Reports

The tool generates several types of reports:

### 1. HTML Summary Report
- Executive summary with total costs
- Cost breakdown by environment and service
- Key insights and recommendations
- Professional formatting for stakeholder presentations

### 2. Excel Detailed Report
- Raw cost data for analysis
- Summary sheets by environment and service
- Annual projection data
- Pivot-ready format for further analysis

### 3. Visual Charts
- Cost distribution pie charts
- Service cost bar charts
- Interactive Plotly dashboards
- PNG exports for presentations

### 4. Annual Projection Report
- Estimated annual costs based on current trends
- Growth rate analysis
- Funding recommendations for AWS
- Conservative and growth-adjusted estimates

## Report Structure

```
reports/
├── UHCI_Monthly_Cost_Report_2025_09.html      # Monthly summary
├── UHCI_Annual_Projection_2025.html           # Annual projection
├── UHCI_Cost_Analysis_2025_09.xlsx            # Detailed Excel data
├── environment_costs_2025_09.png              # Environment pie chart
├── service_costs_2025_09.png                  # Service bar chart
└── interactive_dashboard_2025_09.html         # Interactive dashboard
```

## Key Metrics Tracked

- **Blended Cost**: Cost after applying all discounts and credits
- **Unblended Cost**: On-demand cost without discounts
- **Usage Quantity**: Actual resource usage amounts
- **Cost by Environment**: Non-prod, Stage, Production breakdown
- **Cost by Service**: EC2, RDS, S3, Lambda, etc.
- **Usage Types**: Specific resource types within services

## Best Practices for UHCI Migration

1. **Monthly Reviews**: Run analysis monthly to track cost trends
2. **Environment Comparison**: Monitor if non-prod costs are proportional
3. **Service Optimization**: Identify high-cost services for optimization
4. **Growth Planning**: Use projections for capacity planning
5. **Funding Justification**: Use reports for AWS funding requests

## AWS Permissions Required

Your AWS credentials need the following permissions:

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "ce:GetCostAndUsage",
                "ce:GetUsage",
                "ce:GetReservationCoverage",
                "ce:GetReservationPurchaseRecommendation",
                "ce:GetReservationUtilization"
            ],
            "Resource": "*"
        }
    ]
}
```

## Troubleshooting

### Common Issues

1. **No data returned**: 
   - Verify account IDs in `.env` file
   - Check AWS credentials have Cost Explorer permissions
   - Ensure the accounts have some AWS usage

2. **Import errors**:
   - Run `pip install -r requirements.txt`
   - Verify Python version is 3.8+

3. **Permission denied**:
   - Check AWS credentials
   - Verify Cost Explorer permissions
   - Try a different AWS profile

### Getting Help

For UHCI migration project specific questions:
- Contact the Wipro AWS migration team
- Reference AWS Cost Explorer documentation
- Check AWS billing console for comparison

## Cost Optimization Recommendations

Based on typical migration patterns:

1. **Right-sizing**: Start with smaller instances and scale up
2. **Reserved Instances**: Consider RIs for predictable workloads
3. **Spot Instances**: Use for non-critical non-prod workloads
4. **Storage Optimization**: Lifecycle policies for S3, EBS optimization
5. **Monitoring**: Set up CloudWatch billing alarms

## Next Steps

1. Run initial analysis to establish baseline costs
2. Set up monthly reporting schedule
3. Share reports with AWS funding stakeholders
4. Implement cost optimization recommendations
5. Monitor trends and adjust projections quarterly

---

**Project**: UHCI Migration to AWS  
**Partner**: Wipro  
**Funding**: AWS  
**Generated**: September 2025