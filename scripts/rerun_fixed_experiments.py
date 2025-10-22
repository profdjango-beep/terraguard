#!/usr/bin/env python3
"""
Re-run the remaining 3 experiments with validation fix applied.
Saves results to a new folder: our_new_analysis_fixed/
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

class FixedExperimentsRunner:
    """
    Re-runs experiments with validation fix applied.
    Saves to new directory: our_new_analysis_fixed/
    """
    
    def __init__(self):
        # Create NEW results directory with "fixed" suffix
        self.results_dir = Path("our_new_analysis_fixed")
        self.results_dir.mkdir(exist_ok=True)
        self.temperature = 0.1  # Fixed temperature to match baseline
        
        logger.info(f"Results will be saved to: {self.results_dir}")
        
    def load_exact_scenarios(self) -> List[Dict[str, Any]]:
        """Load the exact 20 scenarios used in the baseline experiment."""
        scenarios_file = Path("our_new_analysis/extracted_20_scenarios.json")
        
        if not scenarios_file.exists():
            raise FileNotFoundError(f"Scenarios file not found: {scenarios_file}")
            
        with open(scenarios_file, 'r') as f:
            scenarios = json.load(f)
            
        logger.info(f"Loaded {len(scenarios)} scenarios from baseline experiment")
        return scenarios
    
    def run_gemini_baseline_fixed(self, scenarios: List[Dict[str, Any]]) -> str:
        """Re-run Gemini baseline with validation fix for comparison."""
        logger.info("Starting Gemini baseline (with validation fix)")
        
        # Create LLM client
        llm_client = LLMClient(
            provider="gemini",
            model="gemini-2.5-pro-preview-0827",
            temperature=self.temperature
        )
        
        # Create vector store
        vector_store = VectorStore(CHROMA_DB_NAME, CHROMA_COLLECTION_NAME)
        
        # Configure benchmark runner for baseline (no feedback)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = self.results_dir / f"fixed_baseline_gemini_2_5_pro_preview_0827_temp_{str(self.temperature).replace('.', '_')}_{timestamp}.json"
        
        benchmark = BenchmarkRunner(
            output_file=str(output_file),
            llm_client=llm_client,
            checkov_output_dir=str(self.results_dir / "checkov_output_gemini_baseline_fixed"),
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
        
        logger.info(f"Gemini baseline (fixed) completed. Results saved to {output_file}")
        return str(output_file)
    
    def run_mistral_baseline_fixed(self, scenarios: List[Dict[str, Any]]) -> str:
        """Re-run Mistral baseline with validation fix."""
        logger.info("Starting Mistral baseline (with validation fix)")
        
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
        output_file = self.results_dir / f"fixed_baseline_mistral_large_latest_temp_{str(self.temperature).replace('.', '_')}_{timestamp}.json"
        
        benchmark = BenchmarkRunner(
            output_file=str(output_file),
            llm_client=llm_client,
            checkov_output_dir=str(self.results_dir / "checkov_output_mistral_baseline_fixed"),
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
        
        logger.info(f"Mistral baseline (fixed) completed. Results saved to {output_file}")
        return str(output_file)
    
    def run_gemini_feedback_fixed(self, scenarios: List[Dict[str, Any]]) -> str:
        """Run Gemini feedback with validation fix."""
        logger.info("Starting Gemini feedback (with validation fix)")
        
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
        output_file = self.results_dir / f"fixed_feedback_gemini_2_5_pro_preview_0827_temp_{str(self.temperature).replace('.', '_')}_{timestamp}.json"
        
        benchmark = BenchmarkRunner(
            output_file=str(output_file),
            llm_client=llm_client,
            checkov_output_dir=str(self.results_dir / "checkov_output_gemini_feedback_fixed"),
            test_mode=False,
            prompting_strategy=PromptingStrategy.RAG,
            vector_store=vector_store,
            use_feedback_loop=True,  # FEEDBACK: Enable feedback loop with FIX
            max_iterations=4,
            limit_scenarios=len(scenarios)
        )
        
        # Override dataset with our exact scenarios
        benchmark.dataset = scenarios
        
        # Run the benchmark
        benchmark.run()
        
        logger.info(f"Gemini feedback (fixed) completed. Results saved to {output_file}")
        return str(output_file)
    
    def run_mistral_feedback_fixed(self, scenarios: List[Dict[str, Any]]) -> str:
        """Run Mistral feedback with validation fix."""
        logger.info("Starting Mistral feedback (with validation fix)")
        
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
        output_file = self.results_dir / f"fixed_feedback_mistral_large_latest_temp_{str(self.temperature).replace('.', '_')}_{timestamp}.json"
        
        benchmark = BenchmarkRunner(
            output_file=str(output_file),
            llm_client=llm_client,
            checkov_output_dir=str(self.results_dir / "checkov_output_mistral_feedback_fixed"),
            test_mode=False,
            prompting_strategy=PromptingStrategy.RAG,
            vector_store=vector_store,
            use_feedback_loop=True,  # FEEDBACK: Enable feedback loop with FIX
            max_iterations=4,
            limit_scenarios=len(scenarios)
        )
        
        # Override dataset with our exact scenarios
        benchmark.dataset = scenarios
        
        # Run the benchmark
        benchmark.run()
        
        logger.info(f"Mistral feedback (fixed) completed. Results saved to {output_file}")
        return str(output_file)
    
    def run_all_fixed_experiments(self) -> Dict[str, str]:
        """Run all 4 experiments with validation fix."""
        logger.info("Starting FIXED experiments runner")
        logger.info("Will run: Gemini baseline (fixed), Mistral baseline (fixed), Gemini feedback (fixed), Mistral feedback (fixed)")
        
        # Load the exact scenarios
        scenarios = self.load_exact_scenarios()
        
        results = {}
        
        try:
            # Experiment 1: Gemini baseline (for comparison with fixed version)
            logger.info("[PASS] Step 1/4: Running Gemini baseline (fixed)")
            results["gemini_baseline_fixed"] = self.run_gemini_baseline_fixed(scenarios)
            logger.info("[PASS] Step 1/4 completed: Gemini baseline (fixed)")
            
            # Experiment 2: Mistral baseline (fixed)
            logger.info("[PASS] Step 2/4: Running Mistral baseline (fixed)")
            results["mistral_baseline_fixed"] = self.run_mistral_baseline_fixed(scenarios)
            logger.info("[PASS] Step 2/4 completed: Mistral baseline (fixed)")
            
            # Experiment 3: Gemini feedback (with validation fix)
            logger.info("[PASS] Step 3/4: Running Gemini feedback (fixed)")
            results["gemini_feedback_fixed"] = self.run_gemini_feedback_fixed(scenarios)
            logger.info("[PASS] Step 3/4 completed: Gemini feedback (fixed)")
            
            # Experiment 4: Mistral feedback (with validation fix)
            logger.info("[PASS] Step 4/4: Running Mistral feedback (fixed)")
            results["mistral_feedback_fixed"] = self.run_mistral_feedback_fixed(scenarios)
            logger.info("[PASS] Step 4/4 completed: Mistral feedback (fixed)")
            
        except Exception as e:
            logger.error(f"Experiment failed: {e}")
            raise
        
        # Generate summary
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        summary = {
            "completion_timestamp": timestamp,
            "scenarios_used": len(scenarios),
            "temperature": self.temperature,
            "validation_fix_applied": True,
            "results_directory": str(self.results_dir),
            "experiments_completed": results,
            "status": "All FIXED experiments completed successfully"
        }
        
        summary_file = self.results_dir / f"fixed_experiments_summary_{timestamp}.json"
        with open(summary_file, 'w') as f:
            json.dump(summary, f, indent=2)
        
        logger.info(f"All FIXED experiments completed! Summary saved to {summary_file}")
        return results

def main():
    """Main function to run the fixed experiments."""
    runner = FixedExperimentsRunner()
    
    try:
        results = runner.run_all_fixed_experiments()
        
        print("\n" + "="*80)
        print("FIXED EXPERIMENTS COMPLETED SUCCESSFULLY")
        print("="*80)
        print("Completed experiments (with validation fix):")
        for exp_name, file_path in results.items():
            print(f"  {exp_name}: {Path(file_path).name}")
        
        print(f"\nResults saved to: {runner.results_dir}")
        print(f"\nNow you have FIXED data for:")
        print("  [PASS] Gemini baseline (fixed validation)")
        print("  [PASS] Mistral baseline (fixed validation)")
        print("  [PASS] Gemini feedback (fixed validation)")
        print("  [PASS] Mistral feedback (fixed validation)")
        print("\nReady for comprehensive comparison analysis with working validation!")
        
    except Exception as e:
        print(f"\n[FAIL] Fixed experiments failed: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())