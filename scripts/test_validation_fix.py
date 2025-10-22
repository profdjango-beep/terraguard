#!/usr/bin/env python3
"""
Test script to verify the validation fix works for feedback experiments.
Tests with just one scenario to confirm validation is working.
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from app.benchmark_runner import BenchmarkRunner
from app.models import LLMClient
from app.vector_store import VectorStore, CHROMA_DB_NAME, CHROMA_COLLECTION_NAME
from app.prompt_loader import PromptingStrategy

def test_validation_fix():
    """Test that feedback experiments now properly validate."""
    print("Testing validation fix for feedback experiments...")
    
    # Create results directory
    results_dir = Path("our_new_analysis/validation_test")
    results_dir.mkdir(exist_ok=True)
    
    # Load one scenario from our extracted scenarios
    scenarios_file = Path("our_new_analysis/extracted_20_scenarios.json")
    with open(scenarios_file, 'r') as f:
        scenarios = json.load(f)
    
    # Use just the first scenario for testing
    test_scenario = [scenarios[0]]
    print(f"Testing with scenario: {test_scenario[0]['Prompt'][:50]}...")
    
    # Create LLM client (Gemini for faster testing)
    llm_client = LLMClient(
        provider="gemini",
        model="gemini-2.5-pro-preview-0827",
        temperature=0.1
    )
    
    # Create vector store
    vector_store = VectorStore(CHROMA_DB_NAME, CHROMA_COLLECTION_NAME)
    
    # Configure benchmark runner for feedback loop
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = results_dir / f"validation_test_feedback_{timestamp}.json"
    
    benchmark = BenchmarkRunner(
        output_file=str(output_file),
        llm_client=llm_client,
        checkov_output_dir=str(results_dir / "checkov_output"),
        test_mode=False,
        prompting_strategy=PromptingStrategy.RAG,
        vector_store=vector_store,
        use_feedback_loop=True,  # Test feedback with validation fix
        max_iterations=2,  # Keep it short for testing
        limit_scenarios=1
    )
    
    # Override dataset with our test scenario
    benchmark.dataset = test_scenario
    
    # Run the benchmark
    print("Running benchmark with validation fix...")
    benchmark.run()
    
    # Check results
    if output_file.exists():
        with open(output_file, 'r') as f:
            results = json.load(f)
        
        if len(results) > 0:
            result = results[0]
            val_summary = result.get('Validation Summary', {})
            
            print("\nValidation Test Results:")
            print(f"  Status: {val_summary.get('status', 'unknown')}")
            print(f"  Syntax valid: {val_summary.get('syntax_valid', False)}")
            print(f"  CIS compliant: {val_summary.get('cis_compliant', False)}")
            print(f"  Checkov file: {val_summary.get('checkov_output_file', 'none')}")
            
            # Check if validation is working
            has_checkov_file = bool(val_summary.get('checkov_output_file', ''))
            syntax_check_ran = val_summary.get('syntax_valid') is not None
            
            if has_checkov_file and syntax_check_ran:
                print("\n✅ VALIDATION FIX SUCCESSFUL!")
                print("  - Checkov validation file generated")
                print("  - Syntax validation completed")
                print("  - Ready for full experiment re-run")
                return True
            else:
                print("\n❌ VALIDATION STILL FAILING")
                print(f"  - Checkov file exists: {has_checkov_file}")
                print(f"  - Syntax check ran: {syntax_check_ran}")
                return False
        else:
            print("\n❌ No results generated")
            return False
    else:
        print(f"\n❌ Output file not created: {output_file}")
        return False

if __name__ == "__main__":
    success = test_validation_fix()
    print(f"\nValidation fix test: {'PASSED' if success else 'FAILED'}")
    exit(0 if success else 1)