#!/usr/bin/env python3
"""
Script to test RAG baseline performance WITHOUT feedback loop.
This ensures we use the same scenarios as the feedback experiments for fair comparison.
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from app.models import LLMClient
from app.vector_store import VectorStore, CHROMA_DB_NAME, CHROMA_COLLECTION_NAME
from app.rag_pipeline import RAGPipeline
from app.prompt_loader import PromptingStrategy
from datasets import load_dataset

def test_rag_baseline_scenarios():
    """
    Test RAG baseline performance on the same scenarios used in feedback experiments.
    This ensures fair comparison between baseline and feedback-enhanced results.
    """

    # Load the same IaC-Eval dataset used in benchmark experiments
    print("Loading IaC-Eval dataset...")
    dataset = load_dataset("autoiac-project/iac-eval", split="test")
    print(f"Loaded {len(dataset)} scenarios from IaC-Eval dataset")

    # Initialize LLM client (using Gemini for consistency with paper results)
    llm_client = LLMClient(
        provider="gemini",
        model="gemini-2.5-pro-preview-03-25",
        temperature=0.1  # Use deterministic temperature like in paper
    )

    # Initialize vector store
    print("Initializing vector store...")
    vector_store = VectorStore(CHROMA_DB_NAME, CHROMA_COLLECTION_NAME)

    # Load CIS benchmark data
    cis_benchmark_file = "scripts/cis_benchmark_enhanced.json"
    if os.path.exists(cis_benchmark_file):
        vector_store.load_cis_benchmark_data(cis_benchmark_file)
        print("Loaded CIS benchmark data")
    else:
        print(f"Warning: CIS benchmark file not found at {cis_benchmark_file}")

    # Initialize RAG pipeline with max_retries=0 to disable feedback
    print("Initializing RAG pipeline with feedback DISABLED (max_retries=0)...")
    rag_pipeline = RAGPipeline(
        vector_store=vector_store,
        llm_client=llm_client,
        max_retries=0,  # This disables the feedback loop
        run_type="baseline_test"
    )

    # Test on first few scenarios for baseline comparison
    test_scenarios = 10  # Test first 10 scenarios for baseline
    results = []

    print(f"\nTesting RAG baseline on first {test_scenarios} scenarios...")
    print("=" * 60)

    for i in range(min(test_scenarios, len(dataset))):
        scenario = dataset[i]
        prompt = scenario['Prompt']

        print(f"\n[{i+1}/{test_scenarios}] Testing scenario {i+1}:")
        print(f"Difficulty: {scenario['Difficulty']}")
        print(f"Prompt: {prompt[:100]}...")

        try:
            # Run RAG without feedback (baseline)
            result = rag_pipeline.run(prompt)

            # Extract key metrics for comparison
            validation_results = result.get('validation_results', {})
            syntax_valid = validation_results.get('syntax_valid', False)
            cis_compliant = validation_results.get('cis_compliant', False)

            scenario_result = {
                'scenario_id': i+1,
                'difficulty': scenario['Difficulty'],
                'prompt': prompt,
                'generated_code': result.get('answer', ''),
                'syntax_valid': syntax_valid,
                'cis_compliant': cis_compliant,
                'pass': syntax_valid and cis_compliant,
                'total_iterations': result.get('total_iterations', 1),  # Should be 1 for baseline
                'validation_summary': result.get('validation_summary', {}),
                'timestamp': datetime.now().isoformat()
            }

            results.append(scenario_result)

            print(f"✓ Syntax Valid: {syntax_valid}")
            print(f"✓ CIS Compliant: {cis_compliant}")
            print(f"✓ Overall Pass: {scenario_result['pass']}")
            print(f"✓ Iterations: {scenario_result['total_iterations']}")

        except Exception as e:
            print(f"✗ Error processing scenario: {str(e)}")
            results.append({
                'scenario_id': i+1,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            })

    # Calculate baseline metrics
    total_scenarios = len([r for r in results if 'error' not in r])
    syntax_pass_count = sum(1 for r in results if r.get('syntax_valid', False))
    cis_pass_count = sum(1 for r in results if r.get('cis_compliant', False))
    overall_pass_count = sum(1 for r in results if r.get('pass', False))

    syntax_percentage = (syntax_pass_count / total_scenarios) * 100 if total_scenarios > 0 else 0
    cis_percentage = (cis_pass_count / total_scenarios) * 100 if total_scenarios > 0 else 0
    pass_percentage = (overall_pass_count / total_scenarios) * 100 if total_scenarios > 0 else 0

    # Save results
    output_file = f"benchmarking_results/gemini_rag_baseline_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

    baseline_summary = {
        'experiment_type': 'RAG Baseline (No Feedback)',
        'model': 'gemini-2.5-pro-preview-03-25',
        'temperature': 0.1,
        'max_retries': 0,
        'total_scenarios_tested': total_scenarios,
        'metrics': {
            'syntax_percentage': syntax_percentage,
            'cis_percentage': cis_percentage,
            'pass_percentage': pass_percentage
        },
        'results': results,
        'timestamp': datetime.now().isoformat()
    }

    os.makedirs("benchmarking_results", exist_ok=True)
    with open(output_file, 'w') as f:
        json.dump(baseline_summary, f, indent=2)

    print("\n" + "=" * 60)
    print("RAG BASELINE RESULTS SUMMARY")
    print("=" * 60)
    print(f"Total scenarios tested: {total_scenarios}")
    print(f"Syntax Pass Rate: {syntax_percentage:.1f}%")
    print(f"CIS Compliance Rate: {cis_percentage:.1f}%")
    print(f"Overall Pass Rate: {pass_percentage:.1f}%")
    print(f"Results saved to: {output_file}")
    print("=" * 60)

    return baseline_summary

if __name__ == "__main__":
    test_rag_baseline_scenarios()
