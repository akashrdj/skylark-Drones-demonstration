"""
Automated Functionality Test Script (No User Interaction)
Quick validation of core features
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from agent.coordinator import get_coordinator
from integrations.sheets_sync import get_sheets_manager
from config import Config

def test_feature(name, test_func):
    """Run a test and report result"""
    try:
        test_func()
        print(f"✅ {name}")
        return True
    except Exception as e:
        print(f"❌ {name}: {str(e)}")
        return False

def main():
    print("="*70)
    print("🚁 Skylark Automated Functionality Tests")
    print("="*70)
    
    results = []
    
    # Test 1: Configuration
    def test_config():
        errors = Config.validate()
        assert not errors, f"Config errors: {errors}"
    results.append(test_feature("Configuration Validation", test_config))
    
    # Test 2: Sheets Connection
    def test_sheets():
        sheets = get_sheets_manager()
        pilots = sheets.read_pilots()
        drones = sheets.read_drones()
        missions = sheets.read_missions()
        assert len(pilots) > 0, "No pilots found"
        assert len(drones) > 0, "No drones found"
        assert len(missions) > 0, "No missions found"
    results.append(test_feature("Google Sheets Connection", test_sheets))
    
    # Test 3: Coordinator Initialization
    def test_coordinator_init():
        coordinator = get_coordinator()
        assert coordinator.agent is not None
        assert coordinator.agent_executor is not None
    results.append(test_feature("AI Coordinator Initialization", test_coordinator_init))
    
    # Test 4: Pilot Query
    def test_pilot_query():
        coordinator = get_coordinator()
        response = coordinator.process_message("List all available pilots")
        assert len(response) > 0
        assert "pilot" in response.lower() or "available" in response.lower()
    results.append(test_feature("Pilot Query", test_pilot_query))
    
    # Test 5: Drone Query
    def test_drone_query():
        coordinator = get_coordinator()
        response = coordinator.process_message("Show available drones")
        assert len(response) > 0
        assert "drone" in response.lower() or "available" in response.lower()
    results.append(test_feature("Drone Query", test_drone_query))
    
    # Test 6: Mission Query
    def test_mission_query():
        coordinator = get_coordinator()
        response = coordinator.process_message("What missions do we have?")
        assert len(response) > 0
    results.append(test_feature("Mission Query", test_mission_query))
    
    # Test 7: Dashboard Stats
    def test_stats():
        coordinator = get_coordinator()
        stats = coordinator.get_summary_stats()
        assert 'error' not in stats
        assert 'total_pilots' in stats
        assert 'total_drones' in stats
        assert 'total_missions' in stats
    results.append(test_feature("Dashboard Statistics", test_stats))
    
    # Test 8: Match Finding
    def test_match_finding():
        coordinator = get_coordinator()
        sheets = get_sheets_manager()
        missions = sheets.read_missions()
        if len(missions) > 0:
            mission_id = missions.iloc[0]['project_id']
            response = coordinator.process_message(
                f"Find best matches for mission {mission_id}"
            )
            assert len(response) > 0
    results.append(test_feature("Match Finding", test_match_finding))
    
    # Summary
    print("\n" + "="*70)
    passed = sum(results)
    total = len(results)
    print(f"📊 Results: {passed}/{total} tests passed")
    print("="*70)
    
    if passed == total:
        print("\n🎉 All automated tests passed!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
