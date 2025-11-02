"""
Quick test script to verify AI Improver setup
"""

import os
from dotenv import load_dotenv
from openai import OpenAI

def test_setup():
    print("="*60)
    print("TESTING AI IMPROVER SETUP")
    print("="*60 + "\n")
    
    # Test 1: Environment variables
    print("1. Checking environment variables...")
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")
    
    if api_key:
        print("   ✓ OPENAI_API_KEY found")
        print(f"   ✓ Key length: {len(api_key)} characters")
        print(f"   ✓ Key starts with: {api_key[:7]}...")
    else:
        print("   ✗ OPENAI_API_KEY not found!")
        print("   Please check your .env file")
        return False
    
    # Test 2: OpenAI client
    print("\n2. Testing OpenAI client initialization...")
    try:
        client = OpenAI(api_key=api_key)
        print("   ✓ OpenAI client initialized successfully")
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False
    
    # Test 3: File existence
    print("\n3. Checking required files...")
    files = [
        "CU-RO-Membrane-Cartridge-Change-out_iom.pdf",
        "CU-RO-Membrane-Cartridge-Change-out_iom.html",
        "ai_html_improver.py"
    ]
    
    for file in files:
        if os.path.exists(file):
            size = os.path.getsize(file) / 1024  # KB
            print(f"   ✓ {file} ({size:.1f} KB)")
        else:
            print(f"   ✗ {file} not found!")
    
    # Test 4: Dependencies
    print("\n4. Checking Python dependencies...")
    deps = {
        "openai": "openai",
        "dotenv": "python-dotenv",
        "fitz": "PyMuPDF",
        "PIL": "Pillow"
    }
    
    for module, package in deps.items():
        try:
            __import__(module)
            print(f"   ✓ {package}")
        except ImportError:
            print(f"   ✗ {package} not installed")
            print(f"      Install with: pip install {package}")
    
    # Test 5: Simple API call (optional)
    print("\n5. Testing OpenAI API connection...")
    test_api = input("   Do you want to test the API with a simple call? (yes/no): ").strip().lower()
    
    if test_api in ['yes', 'y']:
        try:
            print("   Making test API call...")
            response = client.chat.completions.create(
                model="gpt-4o-mini",  # Use cheaper model for testing
                messages=[
                    {"role": "user", "content": "Say 'API connection successful!' in one sentence."}
                ],
                max_tokens=50
            )
            result = response.choices[0].message.content
            print(f"   ✓ API Response: {result}")
            print(f"   ✓ Tokens used: {response.usage.total_tokens}")
        except Exception as e:
            print(f"   ✗ API Error: {e}")
            return False
    else:
        print("   ⊘ Skipped API test")
    
    print("\n" + "="*60)
    print("✅ SETUP COMPLETE - Ready to run ai_html_improver.py!")
    print("="*60)
    
    return True

if __name__ == "__main__":
    success = test_setup()
    
    if success:
        print("\n📝 Next steps:")
        print("   1. Run: python3 ai_html_improver.py")
        print("   2. Wait for AI analysis (may take 30-60 seconds)")
        print("   3. Review ai_analysis.json")
        print("   4. Apply improvements when prompted")
    else:
        print("\n❌ Setup incomplete. Please fix errors above.")

