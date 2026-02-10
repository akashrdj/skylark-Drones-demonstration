"""
Test script to verify configuration and basic functionality
Run this before deploying to catch configuration issues early
"""
import sys
import os
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent))

def test_imports():
    """Test that all dependencies can be imported"""
    print("🔍 Testing imports...")
    try:
        import streamlit
        import langchain
        import langchain_google_genai
        import google.generativeai
        import gspread
        import oauth2client
        import pandas
        from dotenv import load_dotenv
        print("✅ All dependencies imported successfully")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("💡 Run: pip install -r requirements.txt")
        return False


def test_config():
    """Test configuration validity"""
    print("\n🔍 Testing configuration...")
    try:
        from config import Config
        errors = Config.validate()
        
        if errors:
            print("❌ Configuration errors found:")
            for error in errors:
                print(f"   - {error}")
            print("\n💡 Check SETUP_GUIDE.md for help")
            return False
        else:
            print("✅ Configuration valid")
            return True
            
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False


def test_sheets_connection():
    """Test Google Sheets connection"""
    print("\n🔍 Testing Google Sheets connection...")
    try:
        from integrations.sheets_sync import get_sheets_manager
        
        sheets = get_sheets_manager()
        print("   Attempting to read pilot roster...")
        pilots_df = sheets.read_pilots()
        print(f"   ✅ Read {len(pilots_df)} pilots")
        
        print("   Attempting to read drone fleet...")
        drones_df = sheets.read_drones()
        print(f"   ✅ Read {len(drones_df)} drones")
        
        print("   Attempting to read missions...")
        missions_df = sheets.read_missions()
        print(f"   ✅ Read {len(missions_df)} missions")
        
        print("✅ Google Sheets connection successful")
        return True
        
    except Exception as e:
        print(f"❌ Google Sheets connection error: {e}")
        print("\n💡 Troubleshooting:")
        print("   - Check credentials.json exists and is valid")
        print("   - Verify Google Sheets API is enabled")
        print("   - Ensure sheets are shared with service account")
        return False


def test_validator():
    """Test validator logic"""
    print("\n🔍 Testing validator logic...")
    try:
        from models.validators import dates_overlap, parse_date
        
        # Test date parsing
        date1 = parse_date("2024-02-15")
        assert date1 is not None, "Date parsing failed"
        
        # Test overlap detection
        overlap = dates_overlap("2024-02-15", "2024-02-20", "2024-02-18", "2024-02-25")
        assert overlap == True, "Overlap detection failed"
        
        no_overlap = dates_overlap("2024-02-15", "2024-02-20", "2024-02-21", "2024-02-25")
        assert no_overlap == False, "No overlap detection failed"
        
        print("✅ Validator logic working correctly")
        return True
        
    except Exception as e:
        print(f"❌ Validator test error: {e}")
        return False


def test_matcher():
    """Test matcher logic"""
    print("\n🔍 Testing matcher logic...")
    try:
        from models.matcher import calculate_skill_match_score, calculate_cert_match_score
        
        # Test skill matching
        score = calculate_skill_match_score("LiDAR, Mapping", "LiDAR")
        assert score >= 0.5, f"Skill match score too low: {score}"
        
        # Test cert matching
        score = calculate_cert_match_score("DGCA, Night Ops", "DGCA")
        assert score >= 0.5, f"Cert match score too low: {score}"
        
        print("✅ Matcher logic working correctly")
        return True
        
    except Exception as e:
        print(f"❌ Matcher test error: {e}")
        return False


def test_tools():
    """Test LangChain tools can be created"""
    print("\n🔍 Testing LangChain tools...")
    try:
        from agent.tools import get_coordinator_tools
        
        tools = get_coordinator_tools()
        assert len(tools) == 8, f"Expected 8 tools, got {len(tools)}"
        
        tool_names = [tool.name for tool in tools]
        expected_tools = [
            'query_pilots', 'query_drones', 'query_missions',
            'update_pilot_status', 'update_drone_status',
            'assign_resources', 'find_matches', 'propose_reassignment'
        ]
        
        for expected in expected_tools:
            assert expected in tool_names, f"Missing tool: {expected}"
        
        print(f"✅ All {len(tools)} tools created successfully")
        return True
        
    except Exception as e:
        print(f"❌ Tools test error: {e}")
        return False


def test_gemini_connection():
    """Test Gemini API connection"""
    print("\n🔍 Testing Gemini API connection...")
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI
        from config import Config
        
        llm = ChatGoogleGenerativeAI(
            model=Config.GEMINI_MODEL,
            google_api_key=Config.GEMINI_API_KEY,
            temperature=0.3
        )
        
        # Try a simple invoke
        response = llm.invoke("Say 'test successful' only")
        print(f"   ✅ Gemini responded: {response.content[:50]}...")
        print("✅ Gemini API connection successful")
        return True
        
    except Exception as e:
        print(f"❌ Gemini API connection error: {e}")
        print("\n💡 Troubleshooting:")
        print("   - Check GEMINI_API_KEY is set correctly")
        print("   - Verify API key at https://makersuite.google.com/app/apikey")
        print("   - Check API quota not exceeded")
        return False


def test_agent_creation():
    """Test agent can be created"""
    print("\n🔍 Testing agent creation...")
    try:
        from agent.coordinator import DroneCoordinator
        
        coordinator = DroneCoordinator()
        assert coordinator.agent is not None, "Agent not created"
        assert coordinator.agent_executor is not None, "Agent executor not created"
        
        print("✅ Agent created successfully")
        return True
        
    except Exception as e:
        print(f"❌ Agent creation error: {e}")
        return False


def main():
    """Run all tests"""
    print("=" * 60)
    print("🚁 Skylark Drone Operations Coordinator - System Test")
    print("=" * 60)
    
    results = []
    
    # Run tests in order
    results.append(("Imports", test_imports()))
    results.append(("Configuration", test_config()))
    results.append(("Google Sheets", test_sheets_connection()))
    results.append(("Validators", test_validator()))
    results.append(("Matcher", test_matcher()))
    results.append(("Tools", test_tools()))
    results.append(("Gemini API", test_gemini_connection()))
    results.append(("Agent", test_agent_creation()))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Test Summary")
    print("=" * 60)
    
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    total_passed = sum(1 for _, passed in results if passed)
    total_tests = len(results)
    
    print(f"\n{total_passed}/{total_tests} tests passed")
    
    if total_passed == total_tests:
        print("\n🎉 All tests passed! System ready for deployment.")
        print("   Run: streamlit run app.py")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please fix the issues before deploying.")
        print("   See SETUP_GUIDE.md for troubleshooting help.")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
