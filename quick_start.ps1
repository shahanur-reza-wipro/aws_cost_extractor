# UHCI AWS Cost Analysis - Quick Start Script
# Wipro - AWS Migration Project

Write-Host "🚀 UHCI AWS Cost Analysis Tool - Quick Start" -ForegroundColor Green
Write-Host "=" * 55 -ForegroundColor Green

# Check if Python is available
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found. Please install Python 3.8+" -ForegroundColor Red
    exit 1
}

# Install dependencies
Write-Host "`n📦 Installing dependencies..." -ForegroundColor Yellow
try {
    pip install -r requirements.txt
    Write-Host "✅ Dependencies installed successfully" -ForegroundColor Green
} catch {
    Write-Host "❌ Failed to install dependencies" -ForegroundColor Red
    Write-Host "Try running: pip install boto3 pandas matplotlib seaborn plotly openpyxl python-dotenv" -ForegroundColor Yellow
}

# Check AWS CLI
Write-Host "`n🔧 Checking AWS configuration..." -ForegroundColor Yellow
try {
    $awsVersion = aws --version 2>&1
    Write-Host "✅ AWS CLI found: $awsVersion" -ForegroundColor Green
    
    # Test AWS credentials
    try {
        $identity = aws sts get-caller-identity 2>&1 | ConvertFrom-Json
        Write-Host "✅ AWS credentials configured for account: $($identity.Account)" -ForegroundColor Green
    } catch {
        Write-Host "⚠️  AWS CLI found but credentials not configured" -ForegroundColor Yellow
        Write-Host "Please run: aws configure" -ForegroundColor Yellow
    }
} catch {
    Write-Host "❌ AWS CLI not found" -ForegroundColor Red
    Write-Host "Please install AWS CLI: https://aws.amazon.com/cli/" -ForegroundColor Yellow
}

# Create .env file if it doesn't exist
if (-not (Test-Path ".env")) {
    if (Test-Path ".env.example") {
        Copy-Item ".env.example" ".env"
        Write-Host "✅ Created .env file from template" -ForegroundColor Green
        Write-Host "⚠️  Please update .env file with your actual AWS account IDs" -ForegroundColor Yellow
    }
}

# Create reports directory
if (-not (Test-Path "reports")) {
    New-Item -ItemType Directory -Name "reports" | Out-Null
    Write-Host "✅ Created reports directory" -ForegroundColor Green
}

Write-Host "`n" + "=" * 55 -ForegroundColor Green
Write-Host "🎉 Quick Setup Complete!" -ForegroundColor Green
Write-Host "=" * 55 -ForegroundColor Green

Write-Host "`n📋 Next Steps:" -ForegroundColor Cyan
Write-Host "1. Update .env file with your UHCI AWS account IDs" -ForegroundColor White
Write-Host "2. Test the tool: python main.py --year 2025 --month 9" -ForegroundColor White
Write-Host "3. Generate annual projection: python main.py --annual" -ForegroundColor White
Write-Host "4. Check the 'reports' directory for generated files" -ForegroundColor White

Write-Host "`n💡 Example Usage:" -ForegroundColor Cyan
Write-Host "# Monthly analysis for current month" -ForegroundColor Gray
Write-Host "python main.py" -ForegroundColor Yellow
Write-Host "`n# Specific month analysis" -ForegroundColor Gray
Write-Host "python main.py --year 2025 --month 8" -ForegroundColor Yellow
Write-Host "`n# Annual projection" -ForegroundColor Gray
Write-Host "python main.py --annual --year 2025 --month 9" -ForegroundColor Yellow

Write-Host "`n📚 For detailed instructions, see README.md" -ForegroundColor Cyan

Write-Host "`nPress any key to continue..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")