"""
Comprehensive test script for NeuroManifest features
Tests all frontend interactions and backend APIs
"""
import requests
import json
import sys
import io

# Fix encoding for Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

BASE_URL = "http://localhost:5000"

def test_api(endpoint, method="GET", data=None, description=""):
    """Test an API endpoint"""
    try:
        url = f"{BASE_URL}{endpoint}"
        print(f"\n{'='*60}")
        print(f"Testing: {description or endpoint}")
        print(f"{'='*60}")
        
        if method == "GET":
            response = requests.get(url, timeout=10)
        elif method == "POST":
            response = requests.post(url, json=data, timeout=30)
        else:
            print(f"❌ Unknown method: {method}")
            return False
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            try:
                result = response.json()
                print(f"✅ Success!")
                if isinstance(result, dict) and 'error' in result:
                    print(f"⚠️  API returned error: {result['error']}")
                    return False
                return True
            except:
                print(f"✅ Success (non-JSON response)")
                return True
        else:
            print(f"❌ Failed with status {response.status_code}")
            try:
                error = response.json()
                print(f"Error: {error}")
            except:
                print(f"Response: {response.text[:200]}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"❌ Connection Error: Is the server running at {BASE_URL}?")
        return False
    except Exception as e:
        print(f"❌ Exception: {str(e)}")
        return False

def main():
    print("🧠 NeuroManifest Feature Testing Suite")
    print("=" * 60)
    
    results = []
    
    # Test basic connectivity
    print("\n1. Testing Server Connectivity...")
    results.append(("Server", test_api("/", "GET", description="Homepage")))
    
    # Test Core APIs
    print("\n2. Testing Core APIs...")
    results.append(("Neuro Potion", test_api("/api/neuro-potion", "POST", 
        {"type": "Dopamine", "language": "en"}, "Neuro Potion (Dopamine)")))
    
    results.append(("Neuro Library", test_api("/api/neuro-library", "POST",
        {"topic": "memory", "language": "en"}, "Neuro Library")))
    
    results.append(("Goal Setting", test_api("/api/goal", "POST",
        {"goal": "Test goal: Learn Python", "language": "en"}, "Goal Setting")))
    
    results.append(("Soothe/Amygdala SOS", test_api("/api/soothe", "POST",
        {"message": "I feel anxious", "language": "en"}, "Soothe Mode")))
    
    # Test Power Tools
    print("\n3. Testing Power Tools...")
    results.append(("Vision Board", test_api("/api/vision-board", "POST",
        {"goals": ["Success", "Happiness"]}, "Vision Board")))
    
    results.append(("Imposter Shield", test_api("/api/imposter-shield", "POST",
        {"text": "Just wondering if this is okay", "language": "en"}, "Imposter Shield")))
    
    results.append(("Future Letter", test_api("/api/future-letter", "POST",
        {"language": "en"}, "Future Letter")))
    
    results.append(("Fear Setting", test_api("/api/fear-setting", "POST",
        {"fear": "I'm afraid of failing", "language": "en"}, "Fear Setting")))
    
    results.append(("Board of Directors", test_api("/api/board-of-directors", "POST",
        {"problem": "I need to make a difficult decision", "language": "en"}, "Board of Directors")))
    
    # Test Science Tools
    print("\n4. Testing Science Tools...")
    results.append(("Mindfulness", test_api("/api/mindfulness", "POST",
        {"duration": 5, "focus_area": "breathing", "language": "en"}, "Mindfulness")))
    
    results.append(("Thought Visualization", test_api("/api/thought-visualization", "POST",
        {"problem": "How to solve this problem?", "type": "flowchart", "language": "en"}, "Thought Visualization")))
    
    results.append(("Habit Design", test_api("/api/habit-design", "POST",
        {"habit": "Exercise daily", "current_behavior": "Sedentary", "language": "en"}, "Habit Design")))
    
    results.append(("Action Hypothesis", test_api("/api/action-hypothesis", "POST",
        {"goal": "Learn a new skill", "current_situation": "No time", "language": "en"}, "Action Hypothesis")))
    
    results.append(("Behavior Analysis", test_api("/api/behavior-analysis", "POST",
        {"pattern": "Procrastination", "context": "Work tasks", "language": "en"}, "Behavior Analysis")))
    
    results.append(("Cognitive Training", test_api("/api/cognitive-training", "POST",
        {"type": "attention", "difficulty": "beginner", "language": "en"}, "Cognitive Training")))
    
    results.append(("Skill Learning", test_api("/api/skill-learning", "POST",
        {"skill_type": "language", "skill_name": "Spanish", "current_level": "beginner", 
         "time_available": "30 minutes daily", "language": "en"}, "Skill Learning")))
    
    results.append(("Health Tracker", test_api("/api/health-tracker", "POST",
        {"category": "sleep", "data": {"hours": 7, "quality": "good"}, "language": "en"}, "Health Tracker")))
    
    # Test Advanced AI
    print("\n5. Testing Advanced AI...")
    results.append(("Multi-Agent", test_api("/api/multi-agent", "POST",
        {"task_type": "goal_coach", "input": "I want to achieve my goals", "language": "en"}, "Multi-Agent (Goal Coach)")))
    
    results.append(("Multi-Model", test_api("/api/multi-model", "POST",
        {"task_type": "creative", "input": "Create something inspiring", "language": "en"}, "Multi-Model")))
    
    # Test Utility APIs
    print("\n6. Testing Utility APIs...")
    results.append(("User Stats", test_api("/api/user-stats", "GET", description="User Stats")))
    
    results.append(("Collective Resonance", test_api("/api/collective-resonance", "GET", description="Collective Resonance")))
    
    results.append(("Achievements", test_api("/api/achievements", "POST",
        {"goals_count": 5, "chat_sessions": 10, "energy_used": 20, "knowledge_read": 10}, "Achievements")))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    print(f"\nTotal Tests: {total}")
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {total - passed}")
    print(f"Success Rate: {passed/total*100:.1f}%")
    
    print("\nDetailed Results:")
    for name, result in results:
        status = "✅" if result else "❌"
        print(f"  {status} {name}")
    
    if passed == total:
        print("\n🎉 All tests passed!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
