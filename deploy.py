#!/usr/bin/env python3
"""
Simple deployment script for CareCloud
"""

import os
import subprocess
import sys

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed:")
        print(f"Error: {e.stderr}")
        sys.exit(1)

def main():
    print("🚀 CareCloud Deployment Script")
    print("=" * 40)
    
    # Check if we're in the right directory
    if not os.path.exists("manage.py"):
        print("❌ Please run this script from the project root directory")
        sys.exit(1)
    
    # Install dependencies
    run_command("pip install -r requirements.txt", "Installing dependencies")
    
    # Run migrations
    run_command("python3 manage.py migrate", "Running database migrations")
    
    # Collect static files
    run_command("python3 manage.py collectstatic --noinput", "Collecting static files")
    
    # Create superuser if needed
    print("🔑 Do you want to create a superuser? (y/n): ", end="")
    create_superuser = input().lower().strip()
    if create_superuser == 'y':
        run_command("python3 manage.py createsuperuser", "Creating superuser")
    
    print("\n🎉 Deployment preparation completed!")
    print("\n📋 Next steps:")
    print("1. Push your code to GitHub")
    print("2. Choose a hosting platform (Railway, Render, etc.)")
    print("3. Follow the deployment guide in DEPLOYMENT.md")
    print("\n🌐 Your project is ready for deployment!")

if __name__ == "__main__":
    main()
