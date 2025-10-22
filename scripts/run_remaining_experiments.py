#!/usr/bin/env python3
"""
Script to run the remaining 3 experiments on the exact same 20 scenarios:
1. Mistral baseline
2. Gemini feedback  
3. Mistral feedback

This completes the comparison study for both models with baseline vs feedback.
"""

import os
import sys
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from app.benchmark_runner import BenchmarkRunner
from app.models import LLMClient
from app.vector_store import VectorStore, CHROMA_DB_NAME, CHROMA_COLLECTION_NAME
from app.prompt_loader import PromptingStrategy

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

class RemainingExperimentsRunner:
    """
    Runs the remaining 3 experiments on the exact 20 scenarios from the baseline.
    """
    
    def __init__(self):
        self.results_dir = Path("our_new_analysis")
        self.results_dir.mkdir(exist_ok=True)
        self.temperature = 0.1  # Fixed temperature to match baseline
        
    def load_exact_scenarios(self) -> List[Dict[str, Any]]:
        """Load the exact 20 scenarios used in the baseline experiment."""
        scenarios_file = self.results_dir / "extracted_20_scenarios.json"
        
        if not scenarios_file.exists():
            raise FileNotFoundError(f"Scenarios file not found: {scenarios_file}")
            
        with open(scenarios_file, 'r') as f:
            scenarios = json.load(f)
            
        logger.info(f"Loaded {len(scenarios)} scenarios from baseline experiment")
        return scenarios
    
    def run_mistral_baseline(self, scenarios: List[Dict[str, Any]]) -> str:
        """Run Mistral baseline on the 20 scenarios."""
        logger.info("Starting Mistral baseline experiment")
        
        # Create LLM client
        llm_client = LLMClient(
            provider="mistralai",
            model="mistral-large-latest",
            temperature=self.temperature
        )
        
        # Create vector store
        vector_store = VectorStore(CHROMA_DB_NAME, CHROMA_COLLECTION_NAME)
        
        # Configure benchmark runner for baseline (no feedback)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = self.results_dir / f"baseline_mistral_large_latest_temp_{str(self.temperature).replace('.', '_')}_{timestamp}.json"
        
        benchmark = BenchmarkRunner(
            output_file=str(output_file),
            llm_client=llm_client,
            checkov_output_dir="our_new_analysis/checkov_output_mistral_baseline",
            test_mode=False,
            prompting_strategy=PromptingStrategy.RAG,
            vector_store=vector_store,
            use_feedback_loop=False,  # BASELINE: No feedback
            max_iterations=1,
            limit_scenarios=len(scenarios)
        )
        
        # Override dataset with our exact scenarios
        benchmark.dataset = scenarios
        
        # Run the benchmark
        benchmark.run()
        
        logger.info(f"Mistral baseline completed. Results saved to {output_file}")
        return str(output_file)
    
    def run_gemini_feedback(self, scenarios: List[Dict[str, Any]]) -> str:
        """Run Gemini feedback on the 20 scenarios."""
        logger.info("Starting Gemini feedback experiment")
        
        # Create LLM client
        llm_client = LLMClient(
            provider="gemini",
            model="gemini-2.5-pro-preview-0827",
            temperature=self.temperature
        )
        
        # Create vector store
        vector_store = VectorStore(CHROMA_DB_NAME, CHROMA_COLLECTION_NAME)
        
        # Configure benchmark runner for feedback loop
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = self.results_dir / f"feedback_gemini_2_5_pro_preview_0827_temp_{str(self.temperature).replace('.', '_')}_{timestamp}.json"
        
        benchmark = BenchmarkRunner(
            output_file=str(output_file),
            llm_client=llm_client,
            checkov_output_dir="our_new_analysis/checkov_output_gemini_feedback",
            test_mode=False,
            prompting_strategy=PromptingStrategy.RAG,
            vector_store=vector_store,
            use_feedback_loop=True,  # FEEDBACK: Enable feedback loop
            max_iterations=4,
            limit_scenarios=len(scenarios)
        )
        
        # Override dataset with our exact scenarios
        benchmark.dataset = scenarios
        
        # Run the benchmark
        benchmark.run()
        
        logger.info(f"Gemini feedback completed. Results saved to {output_file}")
        return str(output_file)
    
    def run_mistral_feedback(self, scenarios: List[Dict[str, Any]]) -> str:
        """Run Mistral feedback on the 20 scenarios."""
        logger.info("Starting Mistral feedback experiment")
        
        # Create LLM client
        llm_client = LLMClient(
            provider="mistralai",
            model="mistral-large-latest", 
            temperature=self.temperature
        )
        
        # Create vector store
        vector_store = VectorStore(CHROMA_DB_NAME, CHROMA_COLLECTION_NAME)
        
        # Configure benchmark runner for feedback loop
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = self.results_dir / f"feedback_mistral_large_latest_temp_{str(self.temperature).replace('.', '_')}_{timestamp}.json"
        
        benchmark = BenchmarkRunner(
            output_file=str(output_file),
            llm_client=llm_client,
            checkov_output_dir="our_new_analysis/checkov_output_mistral_feedback",
            test_mode=False,
            prompting_strategy=PromptingStrategy.RAG,
            vector_store=vector_store,
            use_feedback_loop=True,  # FEEDBACK: Enable feedback loop
            max_iterations=4,
            limit_scenarios=len(scenarios)
        )
        
        # Override dataset with our exact scenarios
        benchmark.dataset = scenarios
        
        # Run the benchmark
        benchmark.run()
        
        logger.info(f"Mistral feedback completed. Results saved to {output_file}")
        return str(output_file)
    
    def run_all_remaining_experiments(self) -> Dict[str, str]:
        """Run all 3 remaining experiments."""
        logger.info("Starting remaining experiments runner")
        logger.info("Will run: Mistral baseline, Gemini feedback, Mistral feedback")
        
        # Load the exact scenarios
        scenarios = self.load_exact_scenarios()
        
        results = {}
        
        try:
            # Experiment 1: Mistral baseline
            logger.info("[PASS] Step 1/3: Running Mistral baseline")
            results["mistral_baseline"] = self.run_mistral_baseline(scenarios)
            logger.info("[PASS] Step 1/3 completed: Mistral baseline")
            
            # Experiment 2: Gemini feedback
            logger.info("[PASS] Step 2/3: Running Gemini feedback")
            results["gemini_feedback"] = self.run_gemini_feedback(scenarios)
            logger.info("[PASS] Step 2/3 completed: Gemini feedback")
            
            # Experiment 3: Mistral feedback
            logger.info("[PASS] Step 3/3: Running Mistral feedback")
            results["mistral_feedback"] = self.run_mistral_feedback(scenarios)
            logger.info("[PASS] Step 3/3 completed: Mistral feedback")
            
        except Exception as e:
            logger.error(f"Experiment failed: {e}")
            raise
        
        # Generate summary
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        summary = {
            "completion_timestamp": timestamp,
            "scenarios_used": len(scenarios),
            "temperature": self.temperature,
            "experiments_completed": results,
            "status": "All remaining experiments completed successfully"
        }
        
        summary_file = self.results_dir / f"remaining_experiments_summary_{timestamp}.json"
        with open(summary_file, 'w') as f:
            json.dump(summary, f, indent=2)
        
        logger.info(f"All experiments completed! Summary saved to {summary_file}")
        return results

def main():
    """Main function to run the remaining experiments."""
    runner = RemainingExperimentsRunner()
    
    try:
        results = runner.run_all_remaining_experiments()
        
        print("\n" + "="*80)
        print("REMAINING EXPERIMENTS COMPLETED SUCCESSFULLY")
        print("="*80)
        print("Completed experiments:")
        for exp_name, file_path in results.items():
            print(f"  {exp_name}: {Path(file_path).name}")
        
        print(f"\nNow you have complete data for:")
        print("  [PASS] Gemini baseline (existing)")
        print("  [PASS] Mistral baseline (new)")
        print("  [PASS] Gemini feedback (new)")
        print("  [PASS] Mistral feedback (new)")
        print("\nReady for comprehensive comparison analysis!")
        
    except Exception as e:
        print(f"\n[FAIL] Experiments failed: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())