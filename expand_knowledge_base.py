#!/usr/bin/env python3
"""
Knowledge base expansion script for the Multi-Agent Enterprise Support System.
This script helps you add more documents and optimize the knowledge base.
"""

import sys
import json
from pathlib import Path

# Add src to path
sys.path.append('.')

def check_current_knowledge_base():
    """Check the current state of the knowledge base."""
    print("🔍 Checking Current Knowledge Base...")
    print("-" * 40)
    
    # Check processed documents
    processed_file = Path("knowledge_base/processed_documents.json")
    if processed_file.exists():
        with open(processed_file, 'r') as f:
            data = json.load(f)
        
        print(f"📄 Manual sections: {len(data['manuals'])}")
        print(f"🎫 Tickets: {len(data['tickets'])}")
        
        # Show manual sources
        if data['manuals']:
            sources = set(doc.get('source', 'Unknown') for doc in data['manuals'])
            print(f"📚 Manual sources: {', '.join(sources)}")
        
        # Show ticket languages
        if data['tickets']:
            languages = set(doc.get('language', 'unknown') for doc in data['tickets'])
            print(f"🌍 Ticket languages: {', '.join(languages)}")
        
        return data
    else:
        print("❌ No processed documents found")
        return None

def check_dataset_directory():
    """Check what documents are available in the dataset directory."""
    print("\n📁 Checking Dataset Directory...")
    print("-" * 35)
    
    dataset_dir = Path("dataset")
    if not dataset_dir.exists():
        print("❌ Dataset directory not found")
        return
    
    # Check for different file types
    docx_files = list(dataset_dir.glob("*.docx"))
    csv_files = list(dataset_dir.glob("*.csv"))
    txt_files = list(dataset_dir.glob("*.txt"))
    
    print(f"📄 DOCX files: {len(docx_files)}")
    for file in docx_files:
        print(f"   • {file.name}")
    
    print(f"📊 CSV files: {len(csv_files)}")
    for file in csv_files:
        print(f"   • {file.name}")
    
    if txt_files:
        print(f"📝 TXT files: {len(txt_files)}")
        for file in txt_files:
            print(f"   • {file.name}")

def process_documents():
    """Process all documents in the dataset directory."""
    print("\n🔄 Processing Documents...")
    print("-" * 25)
    
    try:
        from src.knowledge_base.document_processor import DocumentProcessor
        
        processor = DocumentProcessor()
        processed_data = processor.process_all_documents()
        
        print(f"✅ Processed {len(processed_data['manuals'])} manual sections")
        print(f"✅ Processed {len(processed_data['tickets'])} tickets")
        
        return processed_data
        
    except Exception as e:
        print(f"❌ Document processing failed: {e}")
        return None

def rebuild_vector_index(processed_data, max_documents=1000):
    """Rebuild the vector index with processed documents."""
    print(f"\n🔍 Rebuilding Vector Index (max {max_documents} documents)...")
    print("-" * 50)
    
    try:
        from src.knowledge_base.vector_store import VectorStore
        
        # Combine documents for indexing
        all_documents = processed_data["manuals"] + processed_data["tickets"][:max_documents]
        
        print(f"📊 Building index with {len(all_documents)} documents...")
        
        vector_store = VectorStore()
        vector_store.build_index(all_documents)
        
        print("✅ Vector index rebuilt successfully!")
        
        # Test search
        print("\n🧪 Testing search functionality...")
        results = vector_store.search("computer problem", k=3)
        print(f"✅ Search test returned {len(results)} results")
        
        if results:
            doc, score = results[0]
            title = doc.get('subject', doc.get('title', 'Unknown'))
            print(f"📋 Top result: {title[:60]}... (Score: {score:.3f})")
        
        return True
        
    except Exception as e:
        print(f"❌ Vector index rebuild failed: {e}")
        return False

def create_sample_documents():
    """Create sample enterprise documents for testing."""
    print("\n📝 Creating Sample Enterprise Documents...")
    print("-" * 45)
    
    dataset_dir = Path("dataset")
    
    # Sample IT manual content
    it_manual = """
    IT Support Manual - Computer Troubleshooting
    
    Chapter 1: Hardware Issues
    
    Computer Won't Start:
    1. Check power connections - ensure power cable is firmly connected
    2. Verify power outlet is working - test with another device
    3. Check power button - ensure it's not stuck or damaged
    4. Listen for fans or beeps - indicates partial power
    5. Try different power cable if available
    6. If no response, escalate to hardware team
    
    Slow Computer Performance:
    1. Check available disk space - should have at least 15% free
    2. Review running programs - close unnecessary applications
    3. Check for malware - run full system scan
    4. Clear temporary files and browser cache
    5. Restart computer to clear memory
    6. If still slow, check for hardware issues
    
    Chapter 2: Software Issues
    
    Application Crashes:
    1. Note error messages - screenshot if possible
    2. Check for software updates
    3. Restart the application
    4. Restart the computer
    5. Reinstall the application if necessary
    6. Contact software vendor if issue persists
    
    Network Connectivity:
    1. Check network cable connections
    2. Verify WiFi is connected
    3. Test with other devices on same network
    4. Restart network adapter
    5. Contact network team if widespread issue
    """
    
    # Sample HR manual content
    hr_manual = """
    HR Policies and Procedures Manual
    
    Chapter 1: Time Off Requests
    
    Vacation Time:
    - Submit requests at least 2 weeks in advance
    - Use employee portal for all requests
    - Manager approval required
    - Maximum 2 weeks consecutive time off
    - Blackout periods: December 15-31, fiscal year end
    
    Sick Leave:
    - No advance notice required for illness
    - Notify manager within 2 hours of start time
    - Doctor's note required for absences over 3 days
    - FMLA available for extended medical leave
    
    Chapter 2: Benefits
    
    Health Insurance:
    - Open enrollment: November 1-30
    - Coverage begins January 1
    - Dependent coverage available
    - HSA contributions matched up to $1000
    
    Retirement Plan:
    - 401k with company match up to 6%
    - Immediate vesting
    - Online portal for account management
    - Financial planning resources available
    """
    
    # Sample Payroll manual content
    payroll_manual = """
    Payroll Procedures Manual
    
    Chapter 1: Pay Schedule
    
    Regular Payroll:
    - Bi-weekly pay periods
    - Pay dates: Every other Friday
    - Direct deposit by 6 AM on pay date
    - Paper checks available upon request
    
    Overtime Policy:
    - Time and half for hours over 40 per week
    - Double time for holidays (if applicable)
    - Manager approval required for overtime
    - Submit timesheets by Tuesday after pay period
    
    Chapter 2: Deductions
    
    Standard Deductions:
    - Federal and state taxes
    - Social Security and Medicare
    - Health insurance premiums
    - 401k contributions
    - Parking fees (if applicable)
    
    Chapter 3: Issues and Corrections
    
    Missing Pay:
    - Contact payroll immediately
    - Provide employee ID and pay period
    - Emergency pay available for hardship cases
    - Direct deposit issues resolved within 24 hours
    
    Tax Document Requests:
    - W2 forms available by January 31
    - Previous year documents available online
    - Contact HR for replacement documents
    """
    
    # Write sample documents
    samples = [
        ("sample_it_manual.txt", it_manual),
        ("sample_hr_manual.txt", hr_manual),
        ("sample_payroll_manual.txt", payroll_manual)
    ]
    
    for filename, content in samples:
        file_path = dataset_dir / filename
        if not file_path.exists():
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✅ Created {filename}")
        else:
            print(f"ℹ️  {filename} already exists")
    
    print(f"\n💡 Sample documents created in dataset/ directory")
    print("   Add your own enterprise documents for better coverage!")

def main():
    """Main knowledge base expansion function."""
    print("📚 Multi-Agent System - Knowledge Base Expansion")
    print("=" * 55)
    
    # Check current state
    current_data = check_current_knowledge_base()
    check_dataset_directory()
    
    print(f"\n🎯 What would you like to do?")
    print("1. Process all documents in dataset/ directory")
    print("2. Create sample enterprise documents")
    print("3. Rebuild vector index")
    print("4. Full knowledge base refresh")
    
    choice = input("\nEnter choice (1-4): ").strip()
    
    if choice == "1":
        processed_data = process_documents()
        if processed_data:
            print("\n✅ Document processing complete!")
            
            # Ask about vector index
            rebuild = input("\nRebuild vector index? (y/n): ").strip().lower()
            if rebuild == 'y':
                rebuild_vector_index(processed_data)
    
    elif choice == "2":
        create_sample_documents()
        print("\n💡 Now run option 1 to process the new documents!")
    
    elif choice == "3":
        if current_data:
            rebuild_vector_index(current_data)
        else:
            print("❌ No processed documents found. Run option 1 first.")
    
    elif choice == "4":
        print("\n🔄 Full knowledge base refresh...")
        
        # Create samples if needed
        create_sample_documents()
        
        # Process documents
        processed_data = process_documents()
        
        if processed_data:
            # Rebuild vector index
            rebuild_vector_index(processed_data)
            
            print("\n🎉 Knowledge base refresh complete!")
            print("=" * 40)
            print(f"✅ Manual sections: {len(processed_data['manuals'])}")
            print(f"✅ Tickets: {len(processed_data['tickets'])}")
            print("✅ Vector index rebuilt")
            print("✅ Search functionality ready")
            
            print(f"\n🚀 Your knowledge base is now optimized!")
            print("   Test it with: python3 working_demo.py")
    
    else:
        print("Invalid choice. Please run again and choose 1-4.")

if __name__ == "__main__":
    main()
