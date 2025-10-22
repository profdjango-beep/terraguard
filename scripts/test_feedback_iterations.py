#!/usr/bin/env python3
"""
Test script to verify the feedback loop iteration fix works.
Tests with a known difficult scenario to see if it triggers multiple iterations.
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

def test_feedback_iterations():
    """Test that feedback loop now properly iterates multiple times."""
    print("Testing feedback loop iteration fix...")
    
    # Create results directory
    results_dir = Path("our_new_analysis/iteration_test")
    results_dir.mkdir(exist_ok=True)
    
    # Use a known difficult scenario that often fails
    test_scenario = [{
        "Prompt ID": 999,
        "Resource": "aws_db_instance",
        "Prompt": "create an aws database restored from s3 with encryption and proper IAM roles",
        "Rego intent": "complex validation requiring s3_import block",
        "Difficulty": 6,
        "Reference output": "reference code",
        "Intent": "Complex scenario designed to fail and trigger feedback"
    }]
    
    print(f"Testing with complex scenario: {test_scenario[0]['Prompt'][:50]}...")
    
    # Create LLM client (Gemini for testing)
    llm_client = LLMClient(
        provider="gemini",
        model="gemini-2.5-pro-preview-0827",
        temperature=0.1
    )
    
    # Create vector store
    vector_store = VectorStore(CHROMA_DB_NAME, CHROMA_COLLECTION_NAME)
    
    # Configure benchmark runner for feedback loop with iterations fix
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = results_dir / f"iteration_test_feedback_{timestamp}.json"
    
    benchmark = BenchmarkRunner(
        output_file=str(output_file),
        llm_client=llm_client,
        checkov_output_dir=str(results_dir / "checkov_output"),
        test_mode=False,
        prompting_strategy=PromptingStrategy.RAG,
        vector_store=vector_store,
        use_feedback_loop=True,  # Test feedback with iteration fix
        max_iterations=4,  # Should now pass this to RAG pipeline
        limit_scenarios=1
    )
    
    # Override dataset with our test scenario
    benchmark.dataset = test_scenario
    
    # Run the benchmark
    print("Running benchmark with iteration fix...")
    benchmark.run()
    
    # Check results
    if output_file.exists():
        with open(output_file, 'r') as f:
            results = json.load(f)
        
        if len(results) > 0:
            result = results[0]
            val_summary = result.get('Validation Summary', {})
            total_iterations = result.get('Total Iterations', 1)
            iterations_data = result.get('Iterations', [])
            improved = result.get('Improved', False)
            
            print("\\nIteration Test Results:")
            print(f"  Total Iterations: {total_iterations}")
            print(f"  Iterations data length: {len(iterations_data)}")
            print(f"  Final status: {val_summary.get('status', 'unknown')}")
            print(f"  Syntax valid: {val_summary.get('syntax_valid', False)}")
            print(f"  CIS compliant: {val_summary.get('cis_compliant', False)}")
            print(f"  Improved: {improved}")
            
            # Check if iteration fix is working
            if total_iterations > 1:
                print("\\n[PASS] ITERATION FIX SUCCESSFUL!")
                print(f"  - Feedback loop ran {total_iterations} iterations")
                print("  - Multiple attempts to improve code")
                return True
            elif total_iterations == 1 and val_summary.get('status') == 'passed':
                print("\\n[INFO] Code passed on first try")
                print("  - No iterations needed (code was already good)")
                return True
            else:
                print("\\n[FAIL] ITERATION FIX NOT WORKING")
                print(f"  - Only {total_iterations} iteration despite potential failures")
                print("  - Feedback loop may still not be configured properly")
                return False
        else:
            print("\\n[FAIL] No results generated")
            return False
    else:
        print(f"\\n[FAIL] Output file not created: {output_file}")
        return False

if __name__ == "__main__":
    success = test_feedback_iterations()
    print(f"\\nIteration fix test: {'PASSED' if success else 'FAILED'}")
    exit(0 if success else 1)