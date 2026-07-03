import sys
from database.seed_data import seed_db

def run_self_contained_tests():
    print("[SYSTEM] Running ProspectIQ Self-Contained Tests Suite...")
    
    # 1. Test Agent compilation
    try:
        from tests.test_agents import test_llm_router_resolution, test_planner_agent_compilation
        test_llm_router_resolution()
        test_planner_agent_compilation()
        print("[OK] Agent compilation & LLM routing checks passed.")
    except Exception as e:
        print(f"[FAIL] Agent / LLM routing tests failed: {str(e)}")
        return False
        
    # 2. Test Tools fallbacks
    try:
        from tests.test_tools import test_brave_search_fallback
        test_brave_search_fallback()
        print("[OK] Active tools dynamic fallbacks checks passed.")
    except Exception as e:
        print(f"[FAIL] Tools tests failed: {str(e)}")
        return False
        
    # 3. Test API health
    try:
        from tests.test_api import test_api_root
        test_api_root()
        print("[OK] REST API gateway base health checks passed.")
    except Exception as e:
        print(f"[FAIL] API endpoint tests failed: {str(e)}")
        return False
        
    # 4. Test Evaluations scores
    try:
        from tests.test_evals import test_evaluator_metrics
        test_evaluator_metrics()
        print("[OK] DeepEval metrics calculation engine checks passed.")
    except Exception as e:
        print(f"[FAIL] Evaluations tests failed: {str(e)}")
        return False
        
    return True

def verify_system():
    print("[SYSTEM] Initiating ProspectIQ v3.0 Verification Suite...")
    
    # 1. Execute DB Seeder
    print("[SYSTEM] Seeding database tables...")
    try:
        seed_db()
        print("[SYSTEM] [OK] Database seeded successfully.")
    except Exception as e:
        print(f"[SYSTEM ERROR] Database seeding failed: {str(e)}")
        sys.exit(1)
        
    # 2. Run Tests
    success = run_self_contained_tests()
    if success:
        print("\n[SYSTEM] [OK] Verification Suite Succeeded! All components ready.")
    else:
        print("\n[SYSTEM] [FAIL] Verification Suite Failed.")
        sys.exit(1)

if __name__ == "__main__":
    verify_system()
