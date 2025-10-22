#!/usr/bin/env python3
"""
Script to run comprehensive temperature experiments across all models and strategies.
This script will run experiments for temperatures 0.1, 0.4, and 0.7 for both Mistral and Gemini
across all four prompting strategies: Zero-Shot, Few-Shot, Chain-of-Thought, and RAG.
"""

import os
import sys
import subprocess
import time
from datetime import datetime
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from app.llm_benchmarking import (
    run_experiments, 
    TEMPERATURES, 
    MISTRALAI_MODEL, 
    MISTRAL_MODEL_PROVIDER,
    GEMINI_MODEL,
    GEMINI_MODEL_PROVIDER
)
from app.prompt_loader import PromptingStrategy

def run_all_temperature_experiments(test_mode=False, use_feedback_loop=False, max_iterations=3):
    """
    Run experiments for all combinations of temperatures, models, and strategies.
    
    Args:
        test_mode: If True, run only single test per configuration
        use_feedback_loop: Enable feedback loop for iterative improvement
        max_iterations: Maximum number of feedback iterations
    """
    
    # Define all configurations to test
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
    
    temperatures = TEMPERATURES  # [0.1, 0.4, 0.7]
    
    total_experiments = len(models_config) * len(strategies) * len(temperatures)
    current_experiment = 0
    
    print(f"Starting comprehensive temperature experiments")
    print(f"Models: {len(models_config)} ({[model for _, model in models_config]})")
    print(f"Strategies: {len(strategies)} ({[s.value for s in strategies]})")
    print(f"Temperatures: {len(temperatures)} ({temperatures})")
    print(f"Total experiments: {total_experiments}")
    print(f"Test mode: {test_mode}")
    print(f"Feedback loop: {use_feedback_loop}")
    print("-" * 60)
    
    start_time = datetime.now()
    results_summary = []
    
    for model_provider, model in models_config:
        for strategy in strategies:
            for temperature in temperatures:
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
    print("\n" + "="*60)
    print("EXPERIMENT SUMMARY")
    print("="*60)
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
            print(f"  - {result['model']} | {result['strategy']} | Temp {result['temperature']}: {result['error']}")
    
    # Save summary to file
    summary_file = f"experiment_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    with open(summary_file, 'w') as f:
        f.write("Temperature Experiments Summary\n")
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
            f.write(f"Temperature: {result['temperature']}\n")
            f.write(f"Status: {result['status']}\n")
            f.write(f"Duration: {result['duration']}\n")
            if result['status'] == 'FAILED':
                f.write(f"Error: {result['error']}\n")
            f.write("-"*20 + "\n")
    
    print(f"\nDetailed summary saved to: {summary_file}")
    print("\nExperiment results can be found in the 'benchmarking_results/' directory.")
    
    return results_summary

def run_single_temperature_experiment(model_provider, model, strategy, temperature, test_mode=False):
    """
    Run a single experiment for a specific configuration.
    Useful for testing or running specific combinations.
    """
    print(f"Running single experiment:")
    print(f"  Model: {model} ({model_provider})")
    print(f"  Strategy: {strategy}")
    print(f"  Temperature: {temperature}")
    
    try:
        run_experiments(
            model_provider=model_provider,
            model=model,
            strategy=strategy,
            temperature=temperature,
            test_mode=test_mode
        )
        print("✅ Experiment completed successfully!")
        return True
    except Exception as e:
        print(f"❌ Experiment failed: {e}")
        return False

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Run temperature experiments")
    parser.add_argument("--test-mode", action="store_true",
                       help="Run in test mode (single prompt per configuration)")
    parser.add_argument("--feedback-loop", action="store_true",
                       help="Enable feedback loop for iterative improvement")
    parser.add_argument("--max-iterations", type=int, default=3,
                       help="Maximum number of feedback iterations")
    parser.add_argument("--single", action="store_true",
                       help="Run single experiment (specify other parameters)")
    parser.add_argument("--model-provider", choices=['mistralai', 'gemini'],
                       help="Model provider for single experiment")
    parser.add_argument("--strategy", choices=['zero_shot', 'few_shot', 'chain_of_thought', 'rag'],
                       help="Strategy for single experiment")
    parser.add_argument("--temperature", type=float, choices=[0.1, 0.4, 0.7],
                       help="Temperature for single experiment")
    
    args = parser.parse_args()
    
    if args.single:
        if not all([args.model_provider, args.strategy, args.temperature]):
            print("Error: For single experiment, must specify --model-provider, --strategy, and --temperature")
            sys.exit(1)
        
        # Convert string strategy to enum
        strategy_map = {
            'zero_shot': PromptingStrategy.ZERO_SHOT,
            'few_shot': PromptingStrategy.FEW_SHOT,
            'chain_of_thought': PromptingStrategy.CHAIN_OF_THOUGHT,
            'rag': PromptingStrategy.RAG
        }
        
        model_map = {
            'mistralai': MISTRALAI_MODEL,
            'gemini': GEMINI_MODEL
        }
        
        run_single_temperature_experiment(
            model_provider=args.model_provider,
            model=model_map[args.model_provider],
            strategy=strategy_map[args.strategy],
            temperature=args.temperature,
            test_mode=args.test_mode
        )
    else:
        # Run all experiments
        run_all_temperature_experiments(
            test_mode=args.test_mode,
            use_feedback_loop=args.feedback_loop,
            max_iterations=args.max_iterations
        ) 