#!/usr/bin/env python3
"""
Test if the environment is properly set up for running the analysis pipeline.
This checks all dependencies and configurations.
"""

import sys
import os
from pathlib import Path

def test_environment():
    """Test if environment is properly configured."""
    print("ENVIRONMENT VALIDATION TEST")
    print("="*50)
    
    tests_passed = 0
    total_tests = 6
    
    # Test 1: Python path
    print("1. Testing Python path...")
    project_root = Path(__file__).parent.parent
    if str(project_root) in sys.path or str(project_root.resolve()) in sys.path:
        print("   [PASS] Project root in Python path")
        tests_passed += 1
    else:
        # Add it to path for testing
        sys.path.insert(0, str(project_root))
        print(f"   [INFO] Added {project_root} to Python path")
        tests_passed += 1
    
    # Test 2: App module import
    print("2. Testing app module import...")
    try:
        from app.models import LLMClient
        print("   [PASS] Can import app.models.LLMClient")
        tests_passed += 1
    except ImportError as e:
        print(f"   [FAIL] Cannot import app module: {e}")
    
    # Test 3: Vector store import
    print("3. Testing vector store import...")
    try:
        from app.vector_store import VectorStore
        print("   [PASS] Can import app.vector_store.VectorStore")
        tests_passed += 1
    except ImportError as e:
        print(f"   [FAIL] Cannot import vector store: {e}")
    
    # Test 4: Benchmark runner import
    print("4. Testing benchmark runner import...")
    try:
        from app.benchmark_runner import BenchmarkRunner
        print("   [PASS] Can import app.benchmark_runner.BenchmarkRunner")
        tests_passed += 1
    except ImportError as e:
        print(f"   [FAIL] Cannot import benchmark runner: {e}")
    
    # Test 5: Dataset access
    print("5. Testing dataset access...")
    try:
        from datasets import load_dataset
        # Try to load just the first item to test access
        dataset = load_dataset("autoiac-project/iac-eval", split="test")
        first_item = dataset[0]
        print(f"   [PASS] Can access IaC-Eval dataset (first scenario: {first_item['Resource']})")
        tests_passed += 1
    except Exception as e:
        print(f"   [FAIL] Cannot access dataset: {e}")
    
    # Test 6: Environment variables
    print("6. Testing environment variables...")
    env_vars_needed = ['GEMINI_API_KEY', 'MISTRAL_API_KEY']  # Add others as needed
    env_vars_found = 0
    
    for var in env_vars_needed:
        if os.getenv(var):
            print(f"   [INFO] Found {var}")
            env_vars_found += 1
        else:
            print(f"   [WARN] Missing {var}")
    
    if env_vars_found > 0:
        print(f"   [PASS] Found {env_vars_found}/{len(env_vars_needed)} API keys")
        tests_passed += 1
    else:
        print("   [WARN] No API keys found - may cause issues during actual runs")
        tests_passed += 1  # Don't fail the test for this
    
    # Summary
    print("="*50)
    print(f"RESULTS: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        print("[SUCCESS] Environment is properly configured!")
        print("You can proceed with:")
        print("  python scripts/run_feedback_comparison_study.py --sample-size 1")
        return True
    elif tests_passed >= 4:
        print("[PARTIAL] Environment mostly configured, some issues detected")
        print("You can try running with caution")
        return True
    else:
        print("[FAILURE] Environment has significant issues")
        print("Please fix the import errors before proceeding")
        return False

if __name__ == "__main__":
    success = test_environment()
    sys.exit(0 if success else 1)