"""
Create a ZIP file for assignment submission
Packages all necessary files excluding sensitive data
"""
import zipfile
import os
from pathlib import Path
from datetime import datetime

def create_submission_zip():
    """Create ZIP file with all project files"""
    
    # Files to include
    files_to_include = [
        # Core application
        'app.py',
        'config.py',
        
        # Agent components
        'agent/__init__.py',
        'agent/coordinator.py',
        'agent/tools.py',
        
        # Business logic
        'models/__init__.py',
        'models/validators.py',
        'models/matcher.py',
        
        # Integrations
        'integrations/__init__.py',
        'integrations/sheets_sync.py',
        
        # Configuration
        'requirements.txt',
        '.env.example',
        '.gitignore',
        '.streamlit/config.toml',
        
        # Data (samples)
        'pilot_roster.csv',
        'drone_fleet.csv',
        'missions.csv',
        
        # Documentation
        'README.md',
        'DECISION_LOG.md',
        'SETUP_GUIDE.md',
        'PROJECT_SUMMARY.md',
        
        # Testing
        'test_system.py',
        'create_submission.py'
    ]
    
    # Create timestamp for filename
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    zip_filename = f'skylark_drone_coordinator_{timestamp}.zip'
    
    print(f"📦 Creating submission package: {zip_filename}")
    print("=" * 60)
    
    # Create ZIP file
    with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for file_path in files_to_include:
            if os.path.exists(file_path):
                zipf.write(file_path)
                print(f"✅ Added: {file_path}")
            else:
                print(f"⚠️  Skipped (not found): {file_path}")
    
    # Get file size
    file_size = os.path.getsize(zip_filename) / 1024  # KB
    
    print("=" * 60)
    print(f"✅ Submission package created successfully!")
    print(f"📁 Filename: {zip_filename}")
    print(f"📊 Size: {file_size:.1f} KB")
    print("\n📋 Submission Checklist:")
    print("   [ ] Hosted prototype URL (HuggingFace Spaces)")
    print("   [ ] This ZIP file (source code)")
    print("   [ ] DECISION_LOG.md (included in ZIP)")
    print("   [ ] README.md (included in ZIP)")
    print("\n⚠️  Remember to exclude from submission:")
    print("   • credentials.json (sensitive)")
    print("   • .env file (contains API keys)")
    print("   • __pycache__ directories")
    
    return zip_filename


if __name__ == "__main__":
    try:
        zip_file = create_submission_zip()
        print(f"\n🎉 Ready to submit: {zip_file}")
    except Exception as e:
        print(f"\n❌ Error creating submission package: {e}")
        import traceback
        traceback.print_exc()
