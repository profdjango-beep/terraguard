#!/usr/bin/env python3
"""
TEST Script to run ONLY 2 scenarios for temperature 0.4 experiments 
across all four prompting strategies. This verifies the pipeline works 
before running the full dataset.
"""

import os
import sys
import time
from datetime import datetime
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from app.llm_benchmarking import (
    MISTRALAI_MODEL, 
    MISTRAL_MODEL_PROVIDER,
    GEMINI_MODEL,
    GEMINI_MODEL_PROVIDER
)
from app.prompt_loader import PromptingStrategy
from app.models import LLMClient
from app.benchmark_runner import BenchmarkRunner
from datasets import load_dataset

def run_mini_test_experiment(model_provider, model, strategy, temperature, num_scenarios=2):
    """
    Run a mini test with exactly num_scenarios scenarios for verification.
    
    Args:
        model_provider: The LLM provider (gemini, mistralai)
        model: The specific model to use
        strategy: Prompting strategy (PromptingStrategy enum)
        temperature: Temperature setting for generation
        num_scenarios: Number of scenarios to test (default: 2)
    """
    print(f"Mini Test: temp={temperature}, strategy={strategy}, model={model}")
    print(f"Running {num_scenarios} scenarios only")
    
    # Create output dirs
    os.makedirs("benchmarking_results", exist_ok=True)
    os.makedirs(f"benchmarking_results/{model_provider}", exist_ok=True)
    
    # Special test filename
    OUTPUT_FILE = (
        f"benchmarking_results/{model_provider}/{model}_{temperature}_{strategy}_TEST_{num_scenarios}scenarios.json"
    )
    CHECKOV_OUTPUT_DIR = "checkov_output"
    os.makedirs(CHECKOV_OUTPUT_DIR, exist_ok=True)

    llm_client = LLMClient(
        provider=model_provider,
        model=model,
        temperature=temperature,
    )
    
    # Set up vector store for RAG strategy
    vector_store = None
    if strategy == PromptingStrategy.RAG:
        from app.vector_store import VectorStore, CHROMA_DB_NAME, CHROMA_COLLECTION_NAME
        
        vector_store = VectorStore(CHROMA_DB_NAME, CHROMA_COLLECTION_NAME)
        
        cis_benchmark_locations = [
            "scripts/cis_benchmark_enhanced.json",
            "../scripts/cis_benchmark_enhanced.json",
            os.path.join(os.getcwd(), "scripts/cis_benchmark_enhanced.json")
        ]
        
        cis_loaded = False
        for benchmark_file in cis_benchmark_locations:
            if os.path.exists(benchmark_file):
                cis_loaded = vector_store.load_cis_benchmark_data(benchmark_file)
                if cis_loaded:
                    print(f"✅ CIS benchmark data loaded from {benchmark_file}")
                    break
        
        if not cis_loaded:
            print("⚠️  WARNING: Failed to load CIS benchmark data")

    # Create a custom mini benchmark runner
    dataset = load_dataset("autoiac-project/iac-eval", split="test")
    
    # Run only the first num_scenarios
    results = []
    from app.prompt_loader import PromptLoader
    from tqdm import tqdm
    import json
    
    prompt_loader = PromptLoader()
    
    print(f"Processing first {num_scenarios} scenarios...")
    
    for idx, item in enumerate(tqdm(dataset.take(num_scenarios), desc=f"Testing {strategy.value}", total=num_scenarios)):
        try:
            # Process the prompt using the same logic as BenchmarkRunner
            benchmark_runner = BenchmarkRunner(
                output_file=OUTPUT_FILE,
                llm_client=llm_client,
                checkov_output_dir=CHECKOV_OUTPUT_DIR,
                test_mode=False,  # We handle the limit ourselves
                prompting_strategy=strategy,
                vector_store=vector_store,
                use_feedback_loop=False,  # Disable for test
                max_iterations=1
            )
            
            # Process single prompt
            result = benchmark_runner.process_prompt(item["Prompt"], idx + 1)
            
            # Create the benchmark result entry
            benchmark_result = {
                "Prompt ID": result["prompt_id"],
                "Resource": item["Resource"],
                "Prompt": item["Prompt"],
                "Rego Intent": item["Rego intent"],
                "Difficulty": item["Difficulty"],
                "Reference Output": item["Reference output"],
                "Intent": item["Intent"],
                "Generated Code": result["generated_code"],
                "Validation Summary": result["validation_summary"],
                "Compliance Report": result["compliance_report"],
                "Timestamp": result["timestamp"],
                "Strategy": result["strategy"],
            }
            
            results.append(benchmark_result)
            print(f"  ✅ Scenario {idx+1}: {item['Prompt'][:50]}...")
            
        except Exception as e:
            print(f"  ❌ Scenario {idx+1} failed: {str(e)}")
            results.append({
                "Prompt ID": idx + 1,
                "Resource": item.get("Resource", "Unknown"),
                "Prompt": item["Prompt"],
                "Error": str(e),
                "Strategy": strategy.value,
                "Timestamp": datetime.now().isoformat()
            })
    
    # Save results
    with open(OUTPUT_FILE, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"✅ Mini test completed. Results saved to: {OUTPUT_FILE}")
    return results

def run_temperature_04_mini_test():
    """
    Run mini tests (2 scenarios each) for temperature 0.4 across all models and strategies.
    """
    
    models_config = [
        (MISTRAL_MODEL_PROVIDER, MISTRALAI_MODEL),
        (GEMINI_MODEL_PROVIDER, GEMINI_MODEL)
    ]
    
    strategies = [
        PromptingStrategy.ZERO_SHOT,
        PromptingStrategy.FEW_SHOT,
        PromptingStrategy.CHAIN_OF_THOUGHT,
        PromptingStrategy.RAG
    ]
    
    temperature = 0.4
    num_scenarios = 2
    
    total_tests = len(models_config) * len(strategies)
    current_test = 0
    
    print("🧪 Temperature 0.4 Mini Test (2 scenarios per strategy)")
    print("=" * 60)
    print(f"Models: {len(models_config)} ({[model for _, model in models_config]})")
    print(f"Strategies: {len(strategies)} ({[s.value for s in strategies]})")
    print(f"Temperature: {temperature}")
    print(f"Scenarios per test: {num_scenarios}")
    print(f"Total mini tests: {total_tests}")
    print("-" * 60)
    
    start_time = datetime.now()
    results_summary = []
    
    for model_provider, model in models_config:
        for strategy in strategies:
            current_test += 1
            test_start = datetime.now()
            
            print(f"\n[{current_test}/{total_tests}] Running mini test:")
            print(f"  Model: {model} ({model_provider})")
            print(f"  Strategy: {strategy.value}")
            print(f"  Temperature: {temperature}")
            print(f"  Scenarios: {num_scenarios}")
            
            try:
                results = run_mini_test_experiment(
                    model_provider=model_provider,
                    model=model,
                    strategy=strategy,
                    temperature=temperature,
                    num_scenarios=num_scenarios
                )
                
                test_end = datetime.now()
                duration = test_end - test_start
                
                # Quick analysis
                syntax_valid = sum(1 for r in results if r.get('Validation Summary', {}).get('syntax_valid', False))
                cis_compliant = sum(1 for r in results if r.get('Validation Summary', {}).get('cis_compliant', False))
                
                result_summary = {
                    'model_provider': model_provider,
                    'model': model,
                    'strategy': strategy.value,
                    'temperature': temperature,
                    'scenarios_tested': len(results),
                    'syntax_valid': syntax_valid,
                    'cis_compliant': cis_compliant,
                    'syntax_rate': f"{syntax_valid/len(results)*100:.1f}%" if results else "0%",
                    'pass_rate': f"{cis_compliant/len(results)*100:.1f}%" if results else "0%",
                    'status': 'SUCCESS',
                    'duration': str(duration),
                    'started_at': test_start.strftime('%Y-%m-%d %H:%M:%S'),
                    'completed_at': test_end.strftime('%Y-%m-%d %H:%M:%S')
                }
                
                results_summary.append(result_summary)
                
                print(f"  ✅ Mini test completed in {duration}")
                print(f"     Syntax: {syntax_valid}/{len(results)} ({syntax_valid/len(results)*100:.1f}%)")
                print(f"     CIS: {cis_compliant}/{len(results)} ({cis_compliant/len(results)*100:.1f}%)")
                
            except Exception as e:
                test_end = datetime.now()
                duration = test_end - test_start
                
                result_summary = {
                    'model_provider': model_provider,
                    'model': model,
                    'strategy': strategy.value,
                    'temperature': temperature,
                    'scenarios_tested': 0,
                    'status': 'FAILED',
                    'error': str(e),
                    'duration': str(duration),
                    'started_at': test_start.strftime('%Y-%m-%d %H:%M:%S'),
                    'completed_at': test_end.strftime('%Y-%m-%d %H:%M:%S')
                }
                
                results_summary.append(result_summary)
                print(f"  ❌ Mini test failed in {duration}: {str(e)}")
            
            # Small delay between tests
            if current_test < total_tests:
                print("  ⏳ Waiting 10 seconds before next test...")
                time.sleep(10)
    
    total_duration = datetime.now() - start_time
    
    print("\n" + "=" * 60)
    print("🎯 MINI TEST SUMMARY")
    print("=" * 60)
    print(f"Total duration: {total_duration}")
    print(f"Tests completed: {len([r for r in results_summary if r['status'] == 'SUCCESS'])}/{total_tests}")
    print(f"Tests failed: {len([r for r in results_summary if r['status'] == 'FAILED'])}")
    
    print("\nDetailed Results:")
    print("-" * 60)
    for result in results_summary:
        status_icon = "✅" if result['status'] == 'SUCCESS' else "❌"
        if result['status'] == 'SUCCESS':
            print(f"{status_icon} {result['model']} | {result['strategy']} | Syntax: {result['syntax_rate']} | Pass: {result['pass_rate']}")
        else:
            print(f"{status_icon} {result['model']} | {result['strategy']} | ERROR: {result.get('error', 'Unknown')}")
    
    # Save summary
    summary_file = f"temperature_04_mini_test_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(summary_file, 'w') as f:
        json.dump(results_summary, f, indent=2)
    
    print(f"\n📊 Summary saved to: {summary_file}")
    
    # Check if all tests passed
    all_passed = all(r['status'] == 'SUCCESS' for r in results_summary)
    
    if all_passed:
        print("\n🎉 ALL MINI TESTS PASSED! Ready to run full dataset.")
        print("   Run: python scripts/run_temperature_04_only.py")
    else:
        print("\n⚠️  Some tests failed. Fix issues before running full dataset.")
    
    return results_summary

if __name__ == "__main__":
    print("🧪 Temperature 0.4 Mini Test Runner")
    print("This will run 2 scenarios for each strategy to verify the pipeline works.")
    print()
    
    confirm = input("Continue with mini test? (y/N): ")
    if confirm.lower() != 'y':
        print("Cancelled.")
        sys.exit(0)
    
    run_temperature_04_mini_test() 