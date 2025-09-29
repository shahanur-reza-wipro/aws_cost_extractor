#!/usr/bin/env python3
"""
Setup and Configuration Helper for UHCI AWS Cost Analysis Tool
"""

import os
import sys
import subprocess
import json
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    else:
        print(f"✅ Python version: {sys.version}")
        return True

def install_dependencies():
    """Install required Python packages"""
    print("\n📦 Installing Python dependencies...")
    
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def check_aws_cli():
    """Check if AWS CLI is installed and configured"""
    try:
        result = subprocess.run(["aws", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ AWS CLI installed: {result.stdout.strip()}")
            
            # Check if credentials are configured (works for both SSO and regular)
            try:
                result = subprocess.run(["aws", "sts", "get-caller-identity"], 
                                      capture_output=True, text=True)
                if result.returncode == 0:
                    identity = json.loads(result.stdout)
                    print(f"✅ AWS authenticated for account: {identity['Account']}")
                    
                    # Check if it's SSO
                    if 'assumed-role' in identity.get('Arn', ''):
                        print("✅ Using AWS SSO authentication")
                    else:
                        print("✅ Using AWS access key authentication")
                    
                    return True
                else:
                    print("⚠️  AWS CLI installed but not authenticated")
                    print("   For SSO: aws sso login --profile your-profile")
                    print("   For access keys: aws configure")
                    return False
            except:
                print("⚠️  AWS CLI installed but authentication failed")
                print("   Please run: aws sso login --profile your-profile")
                print("   Or configure access keys: aws configure")
                return False
        else:
            print("❌ AWS CLI not found")
            return False
    except FileNotFoundError:
        print("❌ AWS CLI not installed")
        print("   Download from: https://aws.amazon.com/cli/")
        return False

def create_env_file():
    """Create .env file from template"""
    env_example = Path(".env.example")
    env_file = Path(".env")
    
    if env_file.exists():
        print("✅ .env file already exists")
        return True
    
    if env_example.exists():
        # Copy example to .env
        with open(env_example, 'r') as f:
            content = f.read()
        
        with open(env_file, 'w') as f:
            f.write(content)
        
        print("✅ Created .env file from template")
        print("⚠️  Please update .env file with your actual AWS account IDs")
        return True
    else:
        print("❌ .env.example file not found")
        return False

def create_reports_directory():
    """Create reports directory"""
    reports_dir = Path("reports")
    reports_dir.mkdir(exist_ok=True)
    print("✅ Reports directory created")

def validate_configuration():
    """Validate the configuration"""
    print("\n🔍 Validating configuration...")
    
    # Check if .env file has been updated
    env_file = Path(".env")
    if env_file.exists():
        with open(env_file, 'r') as f:
            content = f.read()
        
        if "123456789012" in content:
            print("⚠️  Please update the account IDs in .env file")
            print("   Current values are placeholders")
            return False
        else:
            print("✅ Configuration appears to be updated")
            return True
    else:
        print("❌ .env file not found")
        return False

def test_cost_explorer_access():
    """Test access to AWS Cost Explorer"""
    print("\n🧪 Testing AWS Cost Explorer access...")
    
    try:
        import boto3
        from datetime import datetime, timedelta
        
        # Test basic access
        session = boto3.Session()
        ce_client = session.client('ce')
        
        # Try a simple query
        end_date = datetime.now()
        start_date = end_date - timedelta(days=7)
        
        response = ce_client.get_cost_and_usage(
            TimePeriod={
                'Start': start_date.strftime('%Y-%m-%d'),
                'End': end_date.strftime('%Y-%m-%d')
            },
            Granularity='DAILY',
            Metrics=['BlendedCost']
        )
        
        print("✅ Cost Explorer access confirmed")
        return True
        
    except Exception as e:
        print(f"❌ Cost Explorer access failed: {str(e)}")
        print("   Please check your AWS permissions")
        return False

def display_next_steps():
    """Display next steps for the user"""
    print("\n" + "="*60)
    print("🎉 Setup Complete! Next Steps:")
    print("="*60)
    print()
    print("1. Update Configuration:")
    print("   - Edit .env file with your actual AWS account IDs")
    print("   - Verify AWS credentials are configured")
    print()
    print("2. Test the Tool:")
    print("   python main.py --year 2025 --month 9")
    print()
    print("3. Generate Annual Projection:")
    print("   python main.py --annual --year 2025 --month 9")
    print()
    print("4. Review Generated Reports:")
    print("   - Check the 'reports' directory")
    print("   - Open HTML files in your browser")
    print("   - Review Excel files for detailed data")
    print()
    print("5. Schedule Regular Analysis:")
    print("   - Run monthly for cost tracking")
    print("   - Share reports with AWS funding team")
    print()
    print("📚 For detailed usage instructions, see README.md")
    print()

def main():
    """Main setup function"""
    print("🚀 UHCI AWS Cost Analysis Tool - Setup")
    print("=" * 50)
    
    # Check prerequisites
    if not check_python_version():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("\n❌ Setup failed during dependency installation")
        sys.exit(1)
    
    # Check AWS CLI
    aws_configured = check_aws_cli()
    
    # Create configuration files
    create_env_file()
    create_reports_directory()
    
    # Validate configuration
    config_valid = validate_configuration()
    
    # Test AWS access (only if AWS is configured)
    if aws_configured and config_valid:
        cost_explorer_ok = test_cost_explorer_access()
    else:
        cost_explorer_ok = False
        print("⚠️  Skipping Cost Explorer test - please configure AWS first")
    
    # Display results
    print("\n" + "="*50)
    print("Setup Summary:")
    print("="*50)
    print(f"Python Version: {'✅' if check_python_version() else '❌'}")
    print(f"Dependencies: ✅")
    print(f"AWS CLI: {'✅' if aws_configured else '❌'}")
    print(f"Configuration: {'✅' if config_valid else '⚠️'}")
    print(f"Cost Explorer: {'✅' if cost_explorer_ok else '❌'}")
    
    if aws_configured and config_valid and cost_explorer_ok:
        print("\n🎉 All checks passed! Tool is ready to use.")
        display_next_steps()
    else:
        print("\n⚠️  Some issues found. Please address them before using the tool.")
        
        if not aws_configured:
            print("\n📋 To configure AWS CLI:")
            print("   aws configure")
            print("   # Enter your Access Key ID, Secret Key, and Region")
        
        if not config_valid:
            print("\n📋 To update configuration:")
            print("   # Edit .env file with your actual account IDs")
            print("   # Replace placeholder values (123456789012, etc.)")

if __name__ == "__main__":
    main()