# UHCI AWS Cost Analysis - SSO Setup Guide

## AWS SSO Authentication Setup

Since you're using AWS SSO instead of access keys, follow these steps:

### 1. Configure AWS CLI with SSO

```powershell
# Configure your SSO profile (one-time setup)
aws configure sso

# Follow the prompts:
# SSO session name: uhci-sso
# SSO start URL: https://your-org.awsapps.com/start
# SSO region: us-east-1 (or your SSO region)
# Account ID: <your-uhci-account-id>
# Role name: <your-role-name>
# CLI default client region: us-east-1
# CLI default output format: json
# CLI profile name: uhci-prod (or any name you prefer)
```

### 2. Login to AWS SSO

```powershell
# Login before using the tool (session expires)
aws sso login --profile uhci-prod

# Or if you want to login to the default profile
aws sso login
```

### 3. Verify SSO Setup

```powershell
# Test your SSO login
aws sts get-caller-identity --profile uhci-prod

# Should return something like:
# {
#     "UserId": "AIDACKEXAMPLE",
#     "Account": "123456789012",
#     "Arn": "arn:aws:sts::123456789012:assumed-role/YourRole/your-user"
# }
```

### 4. Update Account Configuration

Edit your `.env` file with the actual UHCI account IDs:

```env
# UHCI Account Configuration
UHCI_NONPROD_ACCOUNT_ID=111111111111
UHCI_STAGE_ACCOUNT_ID=222222222222  
UHCI_PROD_ACCOUNT_ID=333333333333

# Project Information
COMPANY_NAME=Wipro
PROJECT_NAME=UHCI Migration
FUNDING_SOURCE=AWS
```

### 5. Run the Cost Analysis Tool

```powershell
# Using your SSO profile
python main.py --profile uhci-prod --year 2025 --month 9

# If uhci-prod is your default profile, you can omit --profile
python main.py --year 2025 --month 9

# Generate annual projection
python main.py --profile uhci-prod --annual --year 2025 --month 9
```

## Multiple Account Access

If you need to access multiple UHCI accounts (non-prod, stage, prod), you have a few options:

### Option 1: Multiple SSO Profiles

```powershell
# Configure separate profiles for each environment
aws configure sso --profile uhci-nonprod
aws configure sso --profile uhci-stage  
aws configure sso --profile uhci-prod

# Login to all profiles
aws sso login --profile uhci-nonprod
aws sso login --profile uhci-stage
aws sso login --profile uhci-prod
```

### Option 2: Cross-Account Role (Recommended)

If you have a role that can assume roles across accounts:

```powershell
# Use one profile with cross-account access
python main.py --profile uhci-cross-account --year 2025 --month 9
```

### Option 3: Switch Between Profiles

```powershell
# Analyze each environment separately
python main.py --profile uhci-nonprod --year 2025 --month 9
python main.py --profile uhci-stage --year 2025 --month 9  
python main.py --profile uhci-prod --year 2025 --month 9
```

## Common SSO Issues and Solutions

### Issue: "SSO session has expired"

```powershell
# Solution: Re-login
aws sso login --profile your-profile-name
```

### Issue: "Unable to locate credentials"

```powershell
# Check your profile configuration
aws configure list --profile your-profile-name

# Reconfigure if needed
aws configure sso --profile your-profile-name
```

### Issue: "Access denied to Cost Explorer"

- Ensure your SSO role has Cost Explorer permissions
- Required permissions:
  - `ce:GetCostAndUsage`
  - `ce:GetUsage`
  - `ce:GetReservationCoverage`
  - `ce:GetReservationUtilization`

### Issue: "No data returned"

- Verify the account IDs in your `.env` file are correct
- Ensure the accounts have some AWS usage/costs
- Check if you're querying the right time period

## Quick Test Commands

```powershell
# Test SSO login
aws sts get-caller-identity --profile your-profile-name

# Test Cost Explorer access
aws ce get-cost-and-usage --time-period Start=2025-09-01,End=2025-09-30 --granularity MONTHLY --metrics BlendedCost --profile your-profile-name

# Run the analysis tool
python main.py --profile your-profile-name --year 2025 --month 9
```

## Best Practices for SSO

1. **Keep Sessions Active**: SSO sessions expire, so login before running analyses
2. **Use Descriptive Profile Names**: `uhci-prod`, `uhci-stage`, etc.
3. **Set Environment Variables**: Export `AWS_PROFILE` to avoid typing `--profile` repeatedly
4. **Regular Re-authentication**: Setup automation to refresh SSO tokens

```powershell
# Set default profile for session
$env:AWS_PROFILE = "uhci-prod"
python main.py --year 2025 --month 9
```

## Automation with SSO

For automated/scheduled runs, consider:

1. **AWS CLI SSO with refresh tokens**
2. **Service account with IAM user** (for automation only)
3. **Lambda function** with execution role
4. **GitHub Actions** with OIDC provider

Remember: SSO is great for interactive use, but automation might need different approaches.