#!/usr/bin/env python3
"""
Script to run ONLY temperature 0.4 experiments for both Mistral and Gemini
across all four prompting strategies. This will fill the gap in the existing tables.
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
    run_experiments, 
    MISTRALAI_MODEL, 
    MISTRAL_MODEL_PROVIDER,
    GEMINI_MODEL,
    GEMINI_MODEL_PROVIDER
)
from app.prompt_loader import PromptingStrategy

def run_temperature_04_experiments(test_mode=False, use_feedback_loop=False, max_iterations=3):
    """
    Run experiments ONLY for temperature 0.4 across all models and strategies.
    
    Args:
        test_mode: If True, run only single test per configuration
        use_feedback_loop: Enable feedback loop for iterative improvement
        max_iterations: Maximum number of feedback iterations
    """
    
    # Define all configurations to test - ONLY temperature 0.4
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
    
    temperature = 0.4  # ONLY 0.4
    
    total_experiments = len(models_config) * len(strategies)
    current_experiment = 0
    
    print(f"Running Temperature 0.4 Experiments")
    print("=" * 40)
    print(f"Models: {len(models_config)} ({[model for _, model in models_config]})")
    print(f"Strategies: {len(strategies)} ({[s.value for s in strategies]})")
    print(f"Temperature: {temperature} (ONLY)")
    print(f"Total experiments: {total_experiments}")
    print(f"Test mode: {test_mode}")
    print(f"Feedback loop: {use_feedback_loop}")
    print("-" * 40)
    
    start_time = datetime.now()
    results_summary = []
    
    for model_provider, model in models_config:
        for strategy in strategies:
            current_experiment += 1
            experiment_start = datetime.now()
            
            print(f"\n[{current_experiment}/{total_experiments}] Running experiment:")
            print(f"  Model: {model} ({model_provider})")
            print(f"  Strategy: {strategy.value}")
            print(f"  Temperature: {temperature}")
            print(f"  Started at: {experiment_start.strftime('%Y-%m-%d %H:%M:%S')}")
            
            try:
                # Run the experiment
                run_experiments(
                    model_provider=model_provider,
                    model=model,
                    strategy=strategy,
                    temperature=temperature,
                    test_mode=test_mode,
                    use_feedback_loop=use_feedback_loop,
                    max_iterations=max_iterations
                )
                
                experiment_end = datetime.now()
                duration = experiment_end - experiment_start
                
                result = {
                    'model_provider': model_provider,
                    'model': model,
                    'strategy': strategy.value,
                    'temperature': temperature,
                    'status': 'SUCCESS',
                    'duration': str(duration),
                    'started_at': experiment_start.strftime('%Y-%m-%d %H:%M:%S'),
                    'completed_at': experiment_end.strftime('%Y-%m-%d %H:%M:%S')
                }
                
                print(f"  ✅ Completed successfully in {duration}")
                
            except Exception as e:
                experiment_end = datetime.now()
                duration = experiment_end - experiment_start
                
                result = {
                    'model_provider': model_provider,
                    'model': model,
                    'strategy': strategy.value,
                    'temperature': temperature,
                    'status': 'FAILED',
                    'error': str(e),
                    'duration': str(duration),
                    'started_at': experiment_start.strftime('%Y-%m-%d %H:%M:%S'),
                    'completed_at': experiment_end.strftime('%Y-%m-%d %H:%M:%S')
                }
                
                print(f"  ❌ Failed after {duration}: {e}")
            
            results_summary.append(result)
            
            # Add a small delay between experiments to avoid rate limiting
            if current_experiment < total_experiments:
                print("  Waiting 30 seconds before next experiment...")
                time.sleep(30)
    
    total_duration = datetime.now() - start_time
    
    # Print summary
    print("\n" + "="*50)
    print("TEMPERATURE 0.4 EXPERIMENTS SUMMARY")
    print("="*50)
    print(f"Total experiments: {total_experiments}")
    print(f"Total duration: {total_duration}")
    print(f"Started at: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    successful = [r for r in results_summary if r['status'] == 'SUCCESS']
    failed = [r for r in results_summary if r['status'] == 'FAILED']
    
    print(f"\nSuccessful: {len(successful)}/{total_experiments}")
    print(f"Failed: {len(failed)}/{total_experiments}")
    
    if failed:
        print("\nFailed experiments:")
        for result in failed:
            print(f"  - {result['model']} | {result['strategy']}: {result['error']}")
    
    # Expected output files
    print(f"\nExpected output files (in benchmarking_results/):")
    for model_provider, model in models_config:
        for strategy in strategies:
            filename = f"{model_provider}/{model}_{temperature}_{strategy.value}.json"
            print(f"  - {filename}")
    
    # Save summary to file
    summary_file = f"temp04_experiment_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    with open(summary_file, 'w') as f:
        f.write("Temperature 0.4 Experiments Summary\n")
        f.write("="*40 + "\n\n")
        f.write(f"Total experiments: {total_experiments}\n")
        f.write(f"Total duration: {total_duration}\n")
        f.write(f"Successful: {len(successful)}/{total_experiments}\n")
        f.write(f"Failed: {len(failed)}/{total_experiments}\n\n")
        
        f.write("Detailed Results:\n")
        f.write("-"*40 + "\n")
        for result in results_summary:
            f.write(f"Model: {result['model']}\n")
            f.write(f"Strategy: {result['strategy']}\n")
            f.write(f"Status: {result['status']}\n")
            f.write(f"Duration: {result['duration']}\n")
            if result['status'] == 'FAILED':
                f.write(f"Error: {result['error']}\n")
            f.write("-"*20 + "\n")
    
    print(f"\nDetailed summary saved to: {summary_file}")
    print("\nNext step: Run 'python scripts/update_tables_with_04.py' to merge results into your paper tables.")
    
    return results_summary

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Run temperature 0.4 experiments only")
    parser.add_argument("--test-mode", action="store_true",
                       help="Run in test mode (single prompt per configuration)")
    parser.add_argument("--feedback-loop", action="store_true",
                       help="Enable feedback loop for iterative improvement")
    parser.add_argument("--max-iterations", type=int, default=3,
                       help="Maximum number of feedback iterations")
    
    args = parser.parse_args()
    
    print("This script will run experiments for temperature 0.4 ONLY.")
    print("Make sure you have your API keys set up:")
    print("  - MISTRAL_API_KEY")
    print("  - GOOGLE_API_KEY (for Gemini)")
    print()
    
    confirm = input("Continue? (y/N): ")
    if confirm.lower() != 'y':
        print("Cancelled.")
        sys.exit(0)
    
    run_temperature_04_experiments(
        test_mode=args.test_mode,
        use_feedback_loop=args.feedback_loop,
        max_iterations=args.max_iterations
    ) 