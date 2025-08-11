"""Setup script for the Multi-Agent Enterprise Support System."""

import os
import shutil
from pathlib import Path


def create_directory_structure():
    """Create necessary directory structure."""
    directories = [
        "knowledge_base",
        "logs",
        "dataset",
        "tests/fixtures"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created directory: {directory}")


def setup_environment_file():
    """Set up environment configuration file."""
    env_example = Path(".env.example")
    env_file = Path(".env")
    
    if env_example.exists() and not env_file.exists():
        shutil.copy(env_example, env_file)
        print("✅ Created .env file from template")
        print("⚠️  Please edit .env file with your configuration")
    elif env_file.exists():
        print("ℹ️  .env file already exists")
    else:
        print("❌ .env.example not found")


def create_sample_documents():
    """Create sample documents for testing."""
    dataset_dir = Path("dataset")
    
    # Create sample CSV data if no CSV files exist
    csv_files = list(dataset_dir.glob("*.csv"))
    if not csv_files:
        sample_csv_content = """subject,body,answer,type,queue,priority,language,tag_1,tag_2,tag_3,tag_4,tag_5,tag_6,tag_7,tag_8
Computer Won't Start,"My computer won't start when I press the power button. The screen stays black and I don't hear any fans running.","Please check if the power cable is properly connected and try holding the power button for 10 seconds, then press it again. If the issue persists, contact IT support.",Problem,IT Support,high,en,Hardware,Power,Troubleshooting,Computer,,,
Password Reset Request,"I forgot my password and can't log into the system. Can you help me reset it?","I'll send you a password reset link to your registered email address. Please check your inbox and follow the instructions to create a new password.",Request,IT Support,medium,en,Password,Login,Security,Account,,,
Payroll Question,"When will I receive my salary for this month? It's usually deposited by now.","Salaries are typically processed on the last working day of the month. If you haven't received it by then, please contact the payroll department directly.",Request,Payroll,medium,en,Salary,Payment,Payroll,Finance,,,
Vacation Request Help,"How do I submit a vacation request through the HR system?","You can submit vacation requests through the employee portal under 'Time Off Requests'. Make sure to submit at least 2 weeks in advance for approval.",Request,HR,low,en,Vacation,TimeOff,HR,Process,,,
Software Installation,"I need to install new software for my project. What's the approval process?","Please submit a software request through the IT portal with business justification. IT will review and approve based on security and licensing requirements.",Request,IT Support,low,en,Software,Installation,Approval,IT,,,"""
        
        sample_csv_file = dataset_dir / "sample_tickets.csv"
        with open(sample_csv_file, 'w', encoding='utf-8') as f:
            f.write(sample_csv_content)
        print(f"✅ Created sample ticket data: {sample_csv_file}")
    
    # Create sample manual content if no DOCX files exist
    docx_files = list(dataset_dir.glob("*.docx"))
    if not docx_files:
        print("ℹ️  No DOCX manual files found in dataset/")
        print("   Add your HR, IT, and Payroll manuals to dataset/ for full functionality")
        
        # Create a simple text file as placeholder
        sample_manual = dataset_dir / "sample_manual.txt"
        with open(sample_manual, 'w', encoding='utf-8') as f:
            f.write("""Sample IT Support Manual

Computer Troubleshooting:
1. Check power connections
2. Verify monitor cables
3. Test with different power outlet
4. Contact IT if issue persists

Password Management:
1. Use strong passwords with 8+ characters
2. Include uppercase, lowercase, numbers, and symbols
3. Don't share passwords with others
4. Change passwords every 90 days

Software Installation:
1. Submit request through IT portal
2. Provide business justification
3. Wait for approval
4. IT will install approved software
""")
        print(f"✅ Created sample manual: {sample_manual}")


def check_dependencies():
    """Check if required dependencies are available."""
    try:
        import google.adk
        print("✅ Google ADK is available")
    except ImportError:
        print("❌ Google ADK not found. Install with: pip install google-adk")
    
    try:
        import sentence_transformers
        print("✅ Sentence Transformers is available")
    except ImportError:
        print("❌ Sentence Transformers not found. Install with: pip install sentence-transformers")
    
    try:
        import faiss
        print("✅ FAISS is available")
    except ImportError:
        print("❌ FAISS not found. Install with: pip install faiss-cpu")


def main():
    """Main setup function."""
    print("🚀 Multi-Agent Enterprise Support System Setup")
    print("=" * 50)
    
    print("\n📁 Step 1: Creating directory structure...")
    create_directory_structure()
    
    print("\n⚙️  Step 2: Setting up environment configuration...")
    setup_environment_file()
    
    print("\n📄 Step 3: Creating sample documents...")
    create_sample_documents()
    
    print("\n🔍 Step 4: Checking dependencies...")
    check_dependencies()
    
    print("\n✅ Setup Complete!")
    print("=" * 50)
    
    print("\n📋 Next Steps:")
    print("1. Edit .env file with your Google Cloud and email configuration")
    print("2. Add your enterprise documents to the dataset/ folder:")
    print("   - HR manuals (.docx)")
    print("   - IT support manuals (.docx)")
    print("   - Payroll manuals (.docx)")
    print("   - Historical tickets (.csv)")
    print("3. Install dependencies: pip install -r requirements.txt")
    print("4. Run the demo: python demo.py")
    print("5. Try interactive mode: python main.py --mode interactive")
    
    print("\n🔧 Configuration Required:")
    print("- Google Cloud Project ID and credentials")
    print("- SMTP server settings for escalation emails")
    print("- Model preferences (default: gemini-2.0-flash)")
    
    print("\n📚 Documentation:")
    print("- README.md: Complete usage guide")
    print("- demo.py: Comprehensive demonstration")
    print("- tests/: Unit and integration tests")


if __name__ == "__main__":
    main()
