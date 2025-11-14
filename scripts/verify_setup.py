"""
Script to verify project setup is complete
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

def verify_setup():
    """Verify that the project setup is complete"""
    print("=" * 60)
    print("Verifying Project Setup")
    print("=" * 60)
    
    checks = []
    
    # Check 1: Configuration
    try:
        from config.settings import settings
        print("✅ Configuration module loaded successfully")
        checks.append(True)
    except Exception as e:
        print(f"❌ Configuration module failed: {e}")
        checks.append(False)
    
    # Check 2: Directories
    directories = [
        "config",
        "src",
        "src/scraping",
        "src/database",
        "src/agent",
        "src/frontend",
        "data/raw",
        "data/processed",
        "data/database",
        "scripts",
        "tests",
    ]
    
    all_dirs_exist = True
    for directory in directories:
        if Path(directory).exists():
            print(f"✅ Directory exists: {directory}")
        else:
            print(f"❌ Directory missing: {directory}")
            all_dirs_exist = False
    
    checks.append(all_dirs_exist)
    
    # Check 3: Required files
    required_files = [
        ".env.example",
        ".gitignore",
        "README.md",
        "requirements.txt",
        "config/settings.py",
        "src/__init__.py",
    ]
    
    all_files_exist = True
    for file in required_files:
        if Path(file).exists():
            print(f"✅ File exists: {file}")
        else:
            print(f"❌ File missing: {file}")
            all_files_exist = False
    
    checks.append(all_files_exist)
    
    # Check 4: Environment file
    env_file = Path(".env")
    if env_file.exists():
        print("✅ .env file exists")
        checks.append(True)
    else:
        print("⚠️  .env file does not exist (create from .env.example)")
        checks.append(False)
    
    # Summary
    print("=" * 60)
    if all(checks):
        print("✅ All checks passed! Project setup is complete.")
    else:
        print("⚠️  Some checks failed. Please review the output above.")
    print("=" * 60)
    
    return all(checks)

if __name__ == "__main__":
    success = verify_setup()
    sys.exit(0 if success else 1)

