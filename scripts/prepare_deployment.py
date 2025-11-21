"""
Script to prepare files for Hugging Face Spaces deployment
"""

import shutil
from pathlib import Path
import sys

def main():
    """Prepare deployment files"""
    print("Preparing files for Hugging Face Spaces deployment...")
    
    # Copy requirements_hf.txt to requirements.txt for deployment
    if Path("requirements_hf.txt").exists():
        shutil.copy("requirements_hf.txt", "requirements.txt")
        print("✓ Created requirements.txt from requirements_hf.txt")
    else:
        print("⚠ requirements_hf.txt not found")
    
    # Copy README_HF.md to README.md for deployment
    if Path("README_HF.md").exists():
        shutil.copy("README_HF.md", "README.md")
        print("✓ Created README.md from README_HF.md")
    else:
        print("⚠ README_HF.md not found")
    
    # Check required files
    required_files = [
        "app.py",
        "requirements.txt",
        "README.md",
        "config/settings.py",
        "src/agent/agent.py",
        "src/agent/rag.py",
        "src/database/models.py",
        "src/database/vector_store.py",
        "src/database/embeddings.py"
    ]
    
    print("\nChecking required files:")
    all_present = True
    for file in required_files:
        if Path(file).exists():
            print(f"  ✓ {file}")
        else:
            print(f"  ✗ {file} - MISSING")
            all_present = False
    
    # Check data files
    print("\nChecking data files:")
    data_files = [
        "data/database/products.db",
        "data/database/vector_db"
    ]
    
    for file in data_files:
        if Path(file).exists():
            print(f"  ✓ {file}")
        else:
            print(f"  ⚠ {file} - Not found (may need to upload separately)")
    
    if all_present:
        print("\n✓ All required files are present!")
        print("\nNext steps:")
        print("1. Ensure OPENAI_API_KEY is set in Hugging Face Space secrets")
        print("2. Upload all files to your Hugging Face Space")
        print("3. Deploy and test!")
    else:
        print("\n⚠ Some required files are missing. Please check above.")
        sys.exit(1)

if __name__ == "__main__":
    main()

