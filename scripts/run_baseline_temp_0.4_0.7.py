#!/usr/bin/env python3
"""
Script to run baseline experiments for temperatures 0.4 and 0.7.
This complements the existing 0.1 temperature baseline for comprehensive comparison.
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

def run_baseline_experiment(model_config, temperature, test_scenarios=20):
    """
    Run baseline experiment for specific model and temperature.

    Args:
        model_config (dict): Model configuration with provider and model name
        temperature (float): Temperature setting for LLM
        test_scenarios (int): Number of scenarios to test

    Returns:
        dict: Experiment results
    """

    print(f"\n{'='*80}")
    print(f"RUNNING BASELINE EXPERIMENT")
    print(f"Model: {model_config['provider']} - {model_config['model']}")
    print(f"Temperature: {temperature}")
    print(f"Scenarios: {test_scenarios}")
    print(f"{'='*80}")

    # Load the same IaC-Eval dataset used in other experiments
    print("Loading IaC-Eval dataset...")
    dataset = load_dataset("autoiac-project/iac-eval", split="test")
    print(f"Loaded {len(dataset)} scenarios from IaC-Eval dataset")

    # Initialize LLM client
    llm_client = LLMClient(
        provider=model_config['provider'],
        model=model_config['model'],
        temperature=temperature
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
    print(f"Initializing RAG pipeline with feedback DISABLED (max_retries=0)...")
    rag_pipeline = RAGPipeline(
        vector_store=vector_store,
        llm_client=llm_client,
        max_retries=0,  # This disables the feedback loop
        run_type=f"baseline_temp_{str(temperature).replace('.', '_')}"
    )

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

    # Create output filename
    temp_str = str(temperature).replace('.', '_')
    model_name = model_config['model'].replace('-', '_').replace('.', '_')
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_file = f"temp0.4_0.7/baseline_{model_name}_temp_{temp_str}_{timestamp}.json"

    experiment_summary = {
        'experiment_type': f'RAG Baseline (No Feedback) - Temperature {temperature}',
        'model': model_config['model'],
        'provider': model_config['provider'],
        'temperature': temperature,
        'max_retries': 0,
        'total_scenarios_tested': total_scenarios,
        'metrics': {
            'syntax_percentage': syntax_percentage,
            'cis_percentage': cis_percentage,
            'pass_percentage': pass_percentage,
            'syntax_pass_count': syntax_pass_count,
            'cis_pass_count': cis_pass_count,
            'overall_pass_count': overall_pass_count
        },
        'results': results,
        'timestamp': datetime.now().isoformat()
    }

    # Ensure output directory exists
    os.makedirs("temp0.4_0.7", exist_ok=True)

    # Save results
    with open(output_file, 'w') as f:
        json.dump(experiment_summary, f, indent=2)

    print("\n" + "=" * 60)
    print(f"BASELINE RESULTS SUMMARY - Temperature {temperature}")
    print("=" * 60)
    print(f"Model: {model_config['provider']} - {model_config['model']}")
    print(f"Total scenarios tested: {total_scenarios}")
    print(f"Syntax Pass Rate: {syntax_percentage:.1f}% ({syntax_pass_count}/{total_scenarios})")
    print(f"CIS Compliance Rate: {cis_percentage:.1f}% ({cis_pass_count}/{total_scenarios})")
    print(f"Overall Pass Rate: {pass_percentage:.1f}% ({overall_pass_count}/{total_scenarios})")
    print(f"Results saved to: {output_file}")
    print("=" * 60)

    return experiment_summary

def main():
    """Run baseline experiments for temperatures 0.4 and 0.7 on both models."""

    # Model configurations
    models = [
        {
            'provider': 'gemini',
            'model': 'gemini-2.5-pro-preview-0827'
        },
        {
            'provider': 'mistralai',
            'model': 'mistral-large-latest'
        }
    ]

    # Temperatures to test
    temperatures = [0.4, 0.7]

    # Number of scenarios (same as existing baseline)
    test_scenarios = 20

    all_results = {}

    print("Starting baseline experiments for temperatures 0.4 and 0.7...")
    print(f"Testing {len(models)} models × {len(temperatures)} temperatures = {len(models) * len(temperatures)} experiments")

    for model_config in models:
        for temperature in temperatures:
            experiment_key = f"{model_config['provider']}_{model_config['model']}_temp_{temperature}"

            try:
                result = run_baseline_experiment(model_config, temperature, test_scenarios)
                all_results[experiment_key] = result

                print(f"\n✅ Completed: {experiment_key}")

            except Exception as e:
                print(f"\n❌ Failed: {experiment_key} - Error: {str(e)}")
                all_results[experiment_key] = {'error': str(e)}

    # Save summary of all experiments
    summary_file = f"temp0.4_0.7/baseline_experiments_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(summary_file, 'w') as f:
        json.dump(all_results, f, indent=2)

    print(f"\n🎉 All experiments completed!")
    print(f"Summary saved to: {summary_file}")
    print(f"Individual results saved in temp0.4_0.7/ directory")

if __name__ == "__main__":
    main()