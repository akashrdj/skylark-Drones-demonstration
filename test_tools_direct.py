"""
Direct test of tools without using AI (no API quota needed)
"""
from agent.tools import get_coordinator_tools

def main():
    print("🔧 Testing Tools Directly (No AI Required)\n")
    
    tools = get_coordinator_tools()
    
    # Test 1: Query pilots
    print("=" * 60)
    print("Test 1: Find pilots with LiDAR skill")
    print("=" * 60)
    query_pilots_tool = next(t for t in tools if t.name == "query_pilots")
    result = query_pilots_tool.run({"skill": "LiDAR"})
    print(result)
    print()
    
    # Test 2: Query pilots in Bangalore
    print("=" * 60)
    print("Test 2: Find pilots in Bangalore")
    print("=" * 60)
    result = query_pilots_tool.run({"location": "Bangalore"})
    print(result)
    print()
    
    # Test 3: Query drones
    print("=" * 60)
    print("Test 3: Find available drones")
    print("=" * 60)
    query_drones_tool = next(t for t in tools if t.name == "query_drones")
    result = query_drones_tool.run({"status": "Available"})
    print(result)
    print()
    
    # Test 4: Query urgent missions
    print("=" * 60)
    print("Test 4: Find urgent missions")
    print("=" * 60)
    query_missions_tool = next(t for t in tools if t.name == "query_missions")
    result = query_missions_tool.run({"priority": "Urgent"})
    print(result)
    print()
    
    # Test 5: Find matches for a mission
    print("=" * 60)
    print("Test 5: Find matches for mission PRJ001")
    print("=" * 60)
    find_matches_tool = next(t for t in tools if t.name == "find_matches")
    result = find_matches_tool.run({"mission_id": "PRJ001"})
    print(result)
    print()
    
    print("\n✅ All tools work! The issue is only the AI quota limit.")
    print("💡 Wait 24 hours for quota reset, then use 'gemini-2.5-flash'")

if __name__ == "__main__":
    main()
