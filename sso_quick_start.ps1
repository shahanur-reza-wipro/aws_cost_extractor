# UHCI AWS Cost Analysis - SSO Quick Start
# Wipro - AWS Migration Project

param(
    [string]$Profile = "",
    [int]$Year = (Get-Date).Year,
    [int]$Month = (Get-Date).Month,
    [switch]$Annual,
    [switch]$Setup
)

Write-Host "🚀 UHCI AWS Cost Analysis Tool - SSO Edition" -ForegroundColor Green
Write-Host "=" * 60 -ForegroundColor Green

if ($Setup) {
    Write-Host "`n🔧 SSO Setup Mode" -ForegroundColor Cyan
    Write-Host "=" * 30 -ForegroundColor Cyan
    
    # Check AWS CLI
    try {
        $awsVersion = aws --version 2>&1
        Write-Host "✅ AWS CLI found: $awsVersion" -ForegroundColor Green
    } catch {
        Write-Host "❌ AWS CLI not found. Please install from: https://aws.amazon.com/cli/" -ForegroundColor Red
        exit 1
    }
    
    # Guide user through SSO setup
    Write-Host "`n📋 SSO Configuration Steps:" -ForegroundColor Yellow
    Write-Host "1. Configure SSO profile (run this command):" -ForegroundColor White
    Write-Host "   aws configure sso --profile uhci-prod" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "2. When prompted, enter:" -ForegroundColor White
    Write-Host "   - SSO session name: uhci-sso" -ForegroundColor Gray
    Write-Host "   - SSO start URL: https://your-org.awsapps.com/start" -ForegroundColor Gray
    Write-Host "   - SSO region: us-east-1 (or your SSO region)" -ForegroundColor Gray
    Write-Host "   - Account ID: your-uhci-account-id" -ForegroundColor Gray
    Write-Host "   - Role name: your-role-name" -ForegroundColor Gray
    Write-Host "   - Profile name: uhci-prod" -ForegroundColor Gray
    Write-Host ""
    Write-Host "3. Login to SSO:" -ForegroundColor White
    Write-Host "   aws sso login --profile uhci-prod" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "4. Test the setup:" -ForegroundColor White
    Write-Host "   aws sts get-caller-identity --profile uhci-prod" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "5. Run this script again without --Setup flag" -ForegroundColor White
    
    Write-Host "`n💡 Multiple Accounts?" -ForegroundColor Yellow
    Write-Host "If you have separate non-prod, stage, and prod accounts:" -ForegroundColor White
    Write-Host "   aws configure sso --profile uhci-nonprod" -ForegroundColor Cyan
    Write-Host "   aws configure sso --profile uhci-stage" -ForegroundColor Cyan
    Write-Host "   aws configure sso --profile uhci-prod" -ForegroundColor Cyan
    
    exit 0
}

# Check if profile is provided
if ($Profile -eq "") {
    Write-Host "⚠️  No profile specified. Using default profile." -ForegroundColor Yellow
    Write-Host "   For SSO users, recommend using: --Profile uhci-prod" -ForegroundColor Yellow
    $profileArg = ""
} else {
    Write-Host "Using AWS profile: $Profile" -ForegroundColor Green
    $profileArg = "--profile $Profile"
}

# Check if user is logged in
Write-Host "`n🔍 Checking AWS authentication..." -ForegroundColor Yellow
try {
    if ($Profile -ne "") {
        $identity = aws sts get-caller-identity --profile $Profile 2>&1 | ConvertFrom-Json
    } else {
        $identity = aws sts get-caller-identity 2>&1 | ConvertFrom-Json
    }
    
    Write-Host "✅ Authenticated successfully" -ForegroundColor Green
    Write-Host "   Account: $($identity.Account)" -ForegroundColor Gray
    Write-Host "   User: $($identity.Arn.Split('/')[-1])" -ForegroundColor Gray
    
    if ($identity.Arn -like "*assumed-role*") {
        Write-Host "   Authentication type: SSO" -ForegroundColor Gray
    } else {
        Write-Host "   Authentication type: Access Keys" -ForegroundColor Gray
    }
} catch {
    Write-Host "❌ AWS authentication failed" -ForegroundColor Red
    
    if ($Profile -ne "") {
        Write-Host "Please login to SSO:" -ForegroundColor Yellow
        Write-Host "   aws sso login --profile $Profile" -ForegroundColor Cyan
    } else {
        Write-Host "Please login to SSO or configure credentials:" -ForegroundColor Yellow
        Write-Host "   aws sso login" -ForegroundColor Cyan
        Write-Host "   OR" -ForegroundColor Yellow
        Write-Host "   aws configure" -ForegroundColor Cyan
    }
    exit 1
}

# Install dependencies if needed
if (-not (Test-Path "reports")) {
    New-Item -ItemType Directory -Name "reports" | Out-Null
    Write-Host "✅ Created reports directory" -ForegroundColor Green
}

# Check if .env file exists and create if needed
if (-not (Test-Path ".env")) {
    if (Test-Path ".env.example") {
        Copy-Item ".env.example" ".env"
        Write-Host "✅ Created .env file from template" -ForegroundColor Green
        Write-Host "⚠️  Please update .env file with your actual UHCI account IDs" -ForegroundColor Yellow
    }
}

# Build command
$command = "python main.py"
if ($profileArg -ne "") {
    $command += " $profileArg"
}
$command += " --year $Year --month $Month"
if ($Annual) {
    $command += " --annual"
}

Write-Host "`n🚀 Running UHCI Cost Analysis..." -ForegroundColor Green
Write-Host "Command: $command" -ForegroundColor Gray
Write-Host ""

# Execute the analysis
try {
    Invoke-Expression $command
    
    Write-Host "`n🎉 Analysis completed successfully!" -ForegroundColor Green
    Write-Host "📁 Check the 'reports' directory for generated files" -ForegroundColor Cyan
    
    # List generated files
    $reportFiles = Get-ChildItem "reports" -File | Where-Object { $_.LastWriteTime -gt (Get-Date).AddMinutes(-5) }
    if ($reportFiles) {
        Write-Host "`n📊 Generated reports:" -ForegroundColor Cyan
        foreach ($file in $reportFiles) {
            Write-Host "   $($file.Name)" -ForegroundColor White
        }
    }
    
} catch {
    Write-Host "`n❌ Analysis failed: $_" -ForegroundColor Red
    Write-Host "`n🔧 Troubleshooting:" -ForegroundColor Yellow
    Write-Host "1. Ensure you're logged in to SSO" -ForegroundColor White
    Write-Host "2. Check your .env file has correct account IDs" -ForegroundColor White
    Write-Host "3. Verify Cost Explorer permissions" -ForegroundColor White
    Write-Host "4. Run setup mode: .\sso_quick_start.ps1 -Setup" -ForegroundColor White
}

Write-Host "`n💡 Quick Commands:" -ForegroundColor Cyan
Write-Host "# Setup SSO" -ForegroundColor Gray
Write-Host ".\sso_quick_start.ps1 -Setup" -ForegroundColor Yellow
Write-Host "`n# Monthly analysis" -ForegroundColor Gray
Write-Host ".\sso_quick_start.ps1 -Profile uhci-prod" -ForegroundColor Yellow
Write-Host "`n# Annual projection" -ForegroundColor Gray
Write-Host ".\sso_quick_start.ps1 -Profile uhci-prod -Annual" -ForegroundColor Yellow
Write-Host "`n# Specific month" -ForegroundColor Gray
Write-Host ".\sso_quick_start.ps1 -Profile uhci-prod -Year 2025 -Month 8" -ForegroundColor Yellow