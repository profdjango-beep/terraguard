#!/usr/bin/env python3
"""
Re-run all experiments with the feedback loop iteration fix applied.
This will give us proper multi-iteration feedback results.

Saves results to: our_new_analysis_feedback_fixed/

This script runs:
1. Gemini baseline (for comparison)
2. Mistral baseline (for comparison) 
3. Gemini feedback (with working multi-iteration feedback)
4. Mistral feedback (with working multi-iteration feedback)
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

class FeedbackFixedExperimentsRunner:
    """
    Re-runs all experiments with feedback loop iteration fix applied.
    Saves to new directory: our_new_analysis_feedback_fixed/
    """
    
    def __init__(self):
        # Create NEW results directory with "feedback_fixed" suffix
        self.results_dir = Path("our_new_analysis_feedback_fixed")
        self.results_dir.mkdir(exist_ok=True)
        self.temperature = 0.1  # Fixed temperature
        
        logger.info(f"Results will be saved to: {self.results_dir}")
        logger.info("This run includes the feedback loop iteration fix")
        
    def load_exact_scenarios(self) -> List[Dict[str, Any]]:
        """Load the exact 20 scenarios used in previous experiments."""
        scenarios_file = Path("our_new_analysis/extracted_20_scenarios.json")
        
        if not scenarios_file.exists():
            raise FileNotFoundError(f"Scenarios file not found: {scenarios_file}")
            
        with open(scenarios_file, 'r') as f:
            scenarios = json.load(f)
            
        logger.info(f"Loaded {len(scenarios)} scenarios for consistency")
        return scenarios
    
    def run_gemini_baseline_feedback_fixed(self, scenarios: List[Dict[str, Any]]) -> str:
        """Run Gemini baseline with feedback fix (for comparison with feedback version)."""
        logger.info("Starting Gemini baseline (feedback fix applied)")
        
        llm_client = LLMClient(
            provider="gemini",
            model="gemini-2.5-pro-preview-0827",
            temperature=self.temperature
        )
        
        vector_store = VectorStore(CHROMA_DB_NAME, CHROMA_COLLECTION_NAME)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = self.results_dir / f"feedback_fixed_baseline_gemini_2_5_pro_preview_0827_temp_{str(self.temperature).replace('.', '_')}_{timestamp}.json"
        
        benchmark = BenchmarkRunner(
            output_file=str(output_file),
            llm_client=llm_client,
            checkov_output_dir=str(self.results_dir / "checkov_output_gemini_baseline_feedback_fixed"),
            test_mode=False,
            prompting_strategy=PromptingStrategy.RAG,
            vector_store=vector_store,
            use_feedback_loop=False,  # BASELINE: No feedback
            max_iterations=1,
            limit_scenarios=len(scenarios)
        )
        
        benchmark.dataset = scenarios
        benchmark.run()
        
        logger.info(f"Gemini baseline (feedback fixed) completed. Results saved to {output_file}")
        return str(output_file)
    
    def run_mistral_baseline_feedback_fixed(self, scenarios: List[Dict[str, Any]]) -> str:
        """Run Mistral baseline with feedback fix."""
        logger.info("Starting Mistral baseline (feedback fix applied)")
        
        llm_client = LLMClient(
            provider="mistralai",
            model="mistral-large-latest",
            temperature=self.temperature
        )
        
        vector_store = VectorStore(CHROMA_DB_NAME, CHROMA_COLLECTION_NAME)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = self.results_dir / f"feedback_fixed_baseline_mistral_large_latest_temp_{str(self.temperature).replace('.', '_')}_{timestamp}.json"
        
        benchmark = BenchmarkRunner(
            output_file=str(output_file),
            llm_client=llm_client,
            checkov_output_dir=str(self.results_dir / "checkov_output_mistral_baseline_feedback_fixed"),
            test_mode=False,
            prompting_strategy=PromptingStrategy.RAG,
            vector_store=vector_store,
            use_feedback_loop=False,  # BASELINE: No feedback
            max_iterations=1,
            limit_scenarios=len(scenarios)
        )
        
        benchmark.dataset = scenarios
        benchmark.run()
        
        logger.info(f"Mistral baseline (feedback fixed) completed. Results saved to {output_file}")
        return str(output_file)
    
    def run_gemini_feedback_with_iterations(self, scenarios: List[Dict[str, Any]]) -> str:
        """Run Gemini feedback with working multi-iteration feedback loop."""
        logger.info("Starting Gemini feedback (WITH WORKING ITERATIONS)")
        
        llm_client = LLMClient(
            provider="gemini",
            model="gemini-2.5-pro-preview-0827",
            temperature=self.temperature
        )
        
        vector_store = VectorStore(CHROMA_DB_NAME, CHROMA_COLLECTION_NAME)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = self.results_dir / f"feedback_fixed_feedback_gemini_2_5_pro_preview_0827_temp_{str(self.temperature).replace('.', '_')}_{timestamp}.json"
        
        benchmark = BenchmarkRunner(
            output_file=str(output_file),
            llm_client=llm_client,
            checkov_output_dir=str(self.results_dir / "checkov_output_gemini_feedback_fixed"),
            test_mode=False,
            prompting_strategy=PromptingStrategy.RAG,
            vector_store=vector_store,
            use_feedback_loop=True,  # FEEDBACK: With iteration fix
            max_iterations=4,  # Now properly passed to RAG pipeline
            limit_scenarios=len(scenarios)
        )
        
        benchmark.dataset = scenarios
        benchmark.run()
        
        logger.info(f"Gemini feedback (with iterations) completed. Results saved to {output_file}")
        return str(output_file)
    
    def run_mistral_feedback_with_iterations(self, scenarios: List[Dict[str, Any]]) -> str:
        """Run Mistral feedback with working multi-iteration feedback loop."""
        logger.info("Starting Mistral feedback (WITH WORKING ITERATIONS)")
        
        llm_client = LLMClient(
            provider="mistralai",
            model="mistral-large-latest", 
            temperature=self.temperature
        )
        
        vector_store = VectorStore(CHROMA_DB_NAME, CHROMA_COLLECTION_NAME)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = self.results_dir / f"feedback_fixed_feedback_mistral_large_latest_temp_{str(self.temperature).replace('.', '_')}_{timestamp}.json"
        
        benchmark = BenchmarkRunner(
            output_file=str(output_file),
            llm_client=llm_client,
            checkov_output_dir=str(self.results_dir / "checkov_output_mistral_feedback_fixed"),
            test_mode=False,
            prompting_strategy=PromptingStrategy.RAG,
            vector_store=vector_store,
            use_feedback_loop=True,  # FEEDBACK: With iteration fix
            max_iterations=4,  # Now properly passed to RAG pipeline
            limit_scenarios=len(scenarios)
        )
        
        benchmark.dataset = scenarios
        benchmark.run()
        
        logger.info(f"Mistral feedback (with iterations) completed. Results saved to {output_file}")
        return str(output_file)
    
    def run_all_feedback_fixed_experiments(self) -> Dict[str, str]:
        """Run all 4 experiments with feedback loop iteration fix."""
        logger.info("Starting FEEDBACK FIXED experiments runner")
        logger.info("This includes the fix for proper multi-iteration feedback loops")
        logger.info("Will run: Gemini baseline, Mistral baseline, Gemini feedback (with iterations), Mistral feedback (with iterations)")
        
        # Load the exact scenarios
        scenarios = self.load_exact_scenarios()
        
        results = {}
        
        try:
            # Experiment 1: Gemini baseline
            logger.info("[PASS] Step 1/4: Running Gemini baseline (feedback fixed)")
            results["gemini_baseline_feedback_fixed"] = self.run_gemini_baseline_feedback_fixed(scenarios)
            logger.info("[PASS] Step 1/4 completed: Gemini baseline (feedback fixed)")
            
            # Experiment 2: Mistral baseline
            logger.info("[PASS] Step 2/4: Running Mistral baseline (feedback fixed)")
            results["mistral_baseline_feedback_fixed"] = self.run_mistral_baseline_feedback_fixed(scenarios)
            logger.info("[PASS] Step 2/4 completed: Mistral baseline (feedback fixed)")
            
            # Experiment 3: Gemini feedback (with working iterations)
            logger.info("[PASS] Step 3/4: Running Gemini feedback (with working iterations)")
            results["gemini_feedback_with_iterations"] = self.run_gemini_feedback_with_iterations(scenarios)
            logger.info("[PASS] Step 3/4 completed: Gemini feedback (with working iterations)")
            
            # Experiment 4: Mistral feedback (with working iterations)
            logger.info("[PASS] Step 4/4: Running Mistral feedback (with working iterations)")
            results["mistral_feedback_with_iterations"] = self.run_mistral_feedback_with_iterations(scenarios)
            logger.info("[PASS] Step 4/4 completed: Mistral feedback (with working iterations)")
            
        except Exception as e:
            logger.error(f"Experiment failed: {e}")
            raise
        
        # Generate summary
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        summary = {
            "completion_timestamp": timestamp,
            "scenarios_used": len(scenarios),
            "temperature": self.temperature,
            "feedback_iteration_fix_applied": True,
            "max_iterations": 4,
            "results_directory": str(self.results_dir),
            "experiments_completed": results,
            "status": "All FEEDBACK FIXED experiments completed successfully",
            "improvements": [
                "RAG pipeline now receives max_iterations parameter correctly",
                "Feedback loop will iterate up to 4 times for failing scenarios",
                "Multi-iteration improvement should show better results",
                "Internal feedback loop logs available in feedback_logs/ directory"
            ]
        }
        
        summary_file = self.results_dir / f"feedback_fixed_experiments_summary_{timestamp}.json"
        with open(summary_file, 'w') as f:
            json.dump(summary, f, indent=2)
        
        logger.info(f"All FEEDBACK FIXED experiments completed! Summary saved to {summary_file}")
        return results

def main():
    """Main function to run the feedback fixed experiments."""
    runner = FeedbackFixedExperimentsRunner()
    
    try:
        results = runner.run_all_feedback_fixed_experiments()
        
        print("\n" + "="*80)
        print("FEEDBACK FIXED EXPERIMENTS COMPLETED SUCCESSFULLY")
        print("="*80)
        print("Completed experiments (with feedback iteration fix):")
        for exp_name, file_path in results.items():
            print(f"  {exp_name}: {Path(file_path).name}")
        
        print(f"\nResults saved to: {runner.results_dir}")
        print(f"\nNow you have FEEDBACK ITERATION FIXED data for:")
        print("  [PASS] Gemini baseline (consistent with previous)")
        print("  [PASS] Mistral baseline (consistent with previous)")
        print("  [PASS] Gemini feedback (WITH PROPER ITERATIONS)")
        print("  [PASS] Mistral feedback (WITH PROPER ITERATIONS)")
        print("\nExpected improvements:")
        print("  - Higher improvement rates in feedback experiments")
        print("  - Multiple iterations for failing scenarios")
        print("  - Better overall pass rates with feedback")
        print("  - Detailed iteration logs in feedback_logs/ directory")
        print("\nReady for final comprehensive analysis with working feedback loops!")
        
    except Exception as e:
        print(f"\n[FAIL] Feedback fixed experiments failed: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())