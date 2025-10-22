#!/usr/bin/env python3
"""
Run feedback experiments for temperatures 0.4 and 0.7.
This complements the existing 0.1 temperature feedback results for comprehensive comparison.

Saves results to: temp0.4_0.7_feedback/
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
from datasets import load_dataset

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

class FeedbackTemperatureExperimentsRunner:
    """
    Runs feedback experiments for temperatures 0.4 and 0.7.
    Saves to new directory: temp0.4_0.7_feedback/
    """

    def __init__(self, temperature: float):
        # Create results directory for this temperature
        self.temperature = temperature
        temp_str = str(temperature).replace('.', '_')
        self.results_dir = Path(f"temp0.4_0.7_feedback")
        self.results_dir.mkdir(exist_ok=True)

        # Create subdirectory for this temperature
        self.temp_dir = self.results_dir / f"temp_{temp_str}"
        self.temp_dir.mkdir(exist_ok=True)

        # Load the same 20 scenarios used in baseline experiments
        logger.info("Loading IaC-Eval dataset...")
        dataset = load_dataset("autoiac-project/iac-eval", split="test")
        # Use first 20 scenarios to match baseline experiments
        self.scenarios = [dict(scenario) for scenario in dataset[:20]]
        logger.info(f"Loaded {len(self.scenarios)} scenarios for temperature {temperature}")

    def run_gemini_baseline(self) -> str:
        """Run Gemini baseline (no feedback) for this temperature."""
        logger.info(f"Starting Gemini baseline - Temperature {self.temperature}")

        llm_client = LLMClient(
            provider="gemini",
            model="gemini-2.5-pro-preview-0827",
            temperature=self.temperature
        )

        vector_store = VectorStore(CHROMA_DB_NAME, CHROMA_COLLECTION_NAME)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        temp_str = str(self.temperature).replace('.', '_')
        output_file = self.temp_dir / f"baseline_gemini_temp_{temp_str}_{timestamp}.json"

        benchmark = BenchmarkRunner(
            output_file=str(output_file),
            llm_client=llm_client,
            checkov_output_dir=str(self.temp_dir / f"checkov_output_gemini_baseline_temp_{temp_str}"),
            test_mode=False,
            prompting_strategy=PromptingStrategy.RAG,
            vector_store=vector_store,
            use_feedback_loop=False,  # BASELINE: No feedback
            max_iterations=1,
            limit_scenarios=len(self.scenarios)
        )

        benchmark.dataset = self.scenarios
        benchmark.run()

        logger.info(f"Gemini baseline temp {self.temperature} completed. Results saved to {output_file}")
        return str(output_file)

    def run_mistral_baseline(self) -> str:
        """Run Mistral baseline (no feedback) for this temperature."""
        logger.info(f"Starting Mistral baseline - Temperature {self.temperature}")

        llm_client = LLMClient(
            provider="mistralai",
            model="mistral-large-latest",
            temperature=self.temperature
        )

        vector_store = VectorStore(CHROMA_DB_NAME, CHROMA_COLLECTION_NAME)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        temp_str = str(self.temperature).replace('.', '_')
        output_file = self.temp_dir / f"baseline_mistral_temp_{temp_str}_{timestamp}.json"

        benchmark = BenchmarkRunner(
            output_file=str(output_file),
            llm_client=llm_client,
            checkov_output_dir=str(self.temp_dir / f"checkov_output_mistral_baseline_temp_{temp_str}"),
            test_mode=False,
            prompting_strategy=PromptingStrategy.RAG,
            vector_store=vector_store,
            use_feedback_loop=False,  # BASELINE: No feedback
            max_iterations=1,
            limit_scenarios=len(self.scenarios)
        )

        benchmark.dataset = self.scenarios
        benchmark.run()

        logger.info(f"Mistral baseline temp {self.temperature} completed. Results saved to {output_file}")
        return str(output_file)

    def run_gemini_feedback(self) -> str:
        """Run Gemini feedback with working multi-iteration feedback loop."""
        logger.info(f"Starting Gemini feedback - Temperature {self.temperature}")

        llm_client = LLMClient(
            provider="gemini",
            model="gemini-2.5-pro-preview-0827",
            temperature=self.temperature
        )

        vector_store = VectorStore(CHROMA_DB_NAME, CHROMA_COLLECTION_NAME)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        temp_str = str(self.temperature).replace('.', '_')
        output_file = self.temp_dir / f"feedback_gemini_temp_{temp_str}_{timestamp}.json"

        benchmark = BenchmarkRunner(
            output_file=str(output_file),
            llm_client=llm_client,
            checkov_output_dir=str(self.temp_dir / f"checkov_output_gemini_feedback_temp_{temp_str}"),
            test_mode=False,
            prompting_strategy=PromptingStrategy.RAG,
            vector_store=vector_store,
            use_feedback_loop=True,  # FEEDBACK: Enable feedback loop
            max_iterations=4,  # Allow up to 4 feedback iterations
            limit_scenarios=len(self.scenarios)
        )

        benchmark.dataset = self.scenarios
        benchmark.run()

        logger.info(f"Gemini feedback temp {self.temperature} completed. Results saved to {output_file}")
        return str(output_file)

    def run_mistral_feedback(self) -> str:
        """Run Mistral feedback with working multi-iteration feedback loop."""
        logger.info(f"Starting Mistral feedback - Temperature {self.temperature}")

        llm_client = LLMClient(
            provider="mistralai",
            model="mistral-large-latest",
            temperature=self.temperature
        )

        vector_store = VectorStore(CHROMA_DB_NAME, CHROMA_COLLECTION_NAME)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        temp_str = str(self.temperature).replace('.', '_')
        output_file = self.temp_dir / f"feedback_mistral_temp_{temp_str}_{timestamp}.json"

        benchmark = BenchmarkRunner(
            output_file=str(output_file),
            llm_client=llm_client,
            checkov_output_dir=str(self.temp_dir / f"checkov_output_mistral_feedback_temp_{temp_str}"),
            test_mode=False,
            prompting_strategy=PromptingStrategy.RAG,
            vector_store=vector_store,
            use_feedback_loop=True,  # FEEDBACK: Enable feedback loop
            max_iterations=4,  # Allow up to 4 feedback iterations
            limit_scenarios=len(self.scenarios)
        )

        benchmark.dataset = self.scenarios
        benchmark.run()

        logger.info(f"Mistral feedback temp {self.temperature} completed. Results saved to {output_file}")
        return str(output_file)

    def run_all_experiments(self):
        """Run all experiments for this temperature."""
        results = {}

        logger.info(f"{'='*80}")
        logger.info(f"STARTING ALL EXPERIMENTS FOR TEMPERATURE {self.temperature}")
        logger.info(f"{'='*80}")

        try:
            # Run baseline experiments (no feedback)
            logger.info("Running baseline experiments...")
            results['gemini_baseline'] = self.run_gemini_baseline()
            results['mistral_baseline'] = self.run_mistral_baseline()

            # Run feedback experiments (with feedback loop)
            logger.info("Running feedback experiments...")
            results['gemini_feedback'] = self.run_gemini_feedback()
            results['mistral_feedback'] = self.run_mistral_feedback()

            # Save experiment summary
            temp_str = str(self.temperature).replace('.', '_')
            summary_file = self.temp_dir / f"experiments_summary_temp_{temp_str}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

            summary = {
                'temperature': self.temperature,
                'total_scenarios': len(self.scenarios),
                'timestamp': datetime.now().isoformat(),
                'results': results
            }

            with open(summary_file, 'w') as f:
                json.dump(summary, f, indent=2)

            logger.info(f"{'='*80}")
            logger.info(f"ALL EXPERIMENTS COMPLETED FOR TEMPERATURE {self.temperature}")
            logger.info(f"Summary saved to: {summary_file}")
            logger.info(f"{'='*80}")

            return summary

        except Exception as e:
            logger.error(f"Error in experiments for temperature {self.temperature}: {str(e)}")
            raise

def main():
    """Run feedback experiments for temperatures 0.4 and 0.7."""

    temperatures = [0.4, 0.7]
    all_results = {}

    logger.info("Starting feedback experiments for temperatures 0.4 and 0.7...")
    logger.info(f"Will run {len(temperatures)} temperature experiments")

    for temperature in temperatures:
        try:
            logger.info(f"\n{'='*100}")
            logger.info(f"PROCESSING TEMPERATURE {temperature}")
            logger.info(f"{'='*100}")

            experiment_runner = FeedbackTemperatureExperimentsRunner(temperature)
            result = experiment_runner.run_all_experiments()
            all_results[f"temp_{str(temperature).replace('.', '_')}"] = result

            logger.info(f"✅ Completed all experiments for temperature {temperature}")

        except Exception as e:
            logger.error(f"❌ Failed experiments for temperature {temperature}: {str(e)}")
            all_results[f"temp_{str(temperature).replace('.', '_')}"] = {'error': str(e)}

    # Save overall summary
    overall_summary_file = f"temp0.4_0.7_feedback/feedback_experiments_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(overall_summary_file, 'w') as f:
        json.dump(all_results, f, indent=2)

    logger.info(f"\n🎉 ALL FEEDBACK EXPERIMENTS COMPLETED!")
    logger.info(f"Overall summary saved to: {overall_summary_file}")
    logger.info(f"Individual results saved in temp0.4_0.7_feedback/ directory")

    return all_results

if __name__ == "__main__":
    main()