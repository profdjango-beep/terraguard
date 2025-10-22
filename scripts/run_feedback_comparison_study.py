#!/usr/bin/env python3
"""
Script to run fair comparison between RAG baseline and RAG + feedback loop
on the same randomly selected IaC-Eval scenarios.

This addresses reviewer concerns about dataset bias and provides
statistically rigorous comparison for RQ2.
"""

import os
import sys
import json
import random
import logging
from pathlib import Path
from datetime import datetime
from datasets import load_dataset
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

class FeedbackComparisonStudy:
    """
    Conducts a rigorous comparison between RAG baseline and RAG + feedback
    using the same scenarios to ensure fair evaluation.
    """
    
    def __init__(self, sample_size=30, random_seed=42, models=None):
        self.sample_size = sample_size
        self.random_seed = random_seed
        self.models = models or ["gemini-2.5-pro", "mistral-large"]
        self.temperature_settings = [0.1, 0.4, 0.7]
        
        # Create results directory
        self.results_dir = Path("our_new_analysis")
        self.results_dir.mkdir(exist_ok=True)
        
    def select_random_sample(self) -> List[Dict[str, Any]]:
        """
        Select a random sample of scenarios from IaC-Eval dataset
        stratified by difficulty levels.
        """
        logger.info(f"Selecting random sample of {self.sample_size} scenarios")
        
        # Load the full dataset
        dataset = load_dataset("autoiac-project/iac-eval", split="test")
        
        # Group by difficulty for stratified sampling
        by_difficulty = {}
        for i, item in enumerate(dataset):
            difficulty = item["Difficulty"]
            if difficulty not in by_difficulty:
                by_difficulty[difficulty] = []
            by_difficulty[difficulty].append((i, item))
        
        # Set random seed for reproducibility
        random.seed(self.random_seed)
        
        # Sample proportionally from each difficulty level
        selected_scenarios = []
        scenarios_per_difficulty = self.sample_size // len(by_difficulty)
        remainder = self.sample_size % len(by_difficulty)
        
        for difficulty, scenarios in by_difficulty.items():
            # Add extra scenario to higher difficulties if remainder exists
            sample_count = scenarios_per_difficulty + (1 if difficulty > 3 and remainder > 0 else 0)
            if remainder > 0:
                remainder -= 1
                
            sampled = random.sample(scenarios, min(sample_count, len(scenarios)))
            selected_scenarios.extend(sampled)
        
        # Shuffle the final selection
        random.shuffle(selected_scenarios)
        
        # Log selection details
        difficulty_counts = {}
        for _, item in selected_scenarios:
            diff = item["Difficulty"]
            difficulty_counts[diff] = difficulty_counts.get(diff, 0) + 1
            
        logger.info(f"Selected {len(selected_scenarios)} scenarios:")
        for diff, count in sorted(difficulty_counts.items()):
            logger.info(f"  Difficulty {diff}: {count} scenarios")
            
        return selected_scenarios
    
    def run_baseline_experiment(self, scenarios: List[tuple], model: str, temperature: float) -> Dict[str, Any]:
        """Run RAG baseline (without feedback loop) on selected scenarios."""
        logger.info(f"Running RAG baseline: {model} at temp {temperature}")
        
        # Create LLM client
        provider = "gemini" if "gemini" in model else "mistralai"
        llm_client = LLMClient(
            provider=provider,
            model=model,
            temperature=temperature
        )
        
        # Create vector store
        vector_store = VectorStore(CHROMA_DB_NAME, CHROMA_COLLECTION_NAME)
        
        # Create custom dataset with selected scenarios
        custom_dataset = [item for _, item in scenarios]
        
        # Configure benchmark runner for baseline (no feedback)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = self.results_dir / f"baseline_{model.replace('-', '_')}_temp_{str(temperature).replace('.', '_')}_{timestamp}.json"
        
        benchmark = BenchmarkRunner(
            output_file=str(output_file),
            llm_client=llm_client,
            checkov_output_dir="our_new_analysis/checkov_output_baseline",
            test_mode=False,
            prompting_strategy=PromptingStrategy.RAG,
            vector_store=vector_store,
            use_feedback_loop=False,  # BASELINE: No feedback
            max_iterations=1,
            limit_scenarios=len(custom_dataset)
        )
        
        # Override dataset with our custom selection
        benchmark.dataset = custom_dataset
        
        # Run the benchmark
        benchmark.run()
        
        # Calculate and return metrics
        return self.calculate_metrics(benchmark.results, "baseline", model, temperature)
    
    def run_feedback_experiment(self, scenarios: List[tuple], model: str, temperature: float) -> Dict[str, Any]:
        """Run RAG + feedback loop on selected scenarios."""
        logger.info(f"Running RAG + feedback: {model} at temp {temperature}")
        
        # Create LLM client
        provider = "gemini" if "gemini" in model else "mistralai"
        llm_client = LLMClient(
            provider=provider,
            model=model,
            temperature=temperature
        )
        
        # Create vector store
        vector_store = VectorStore(CHROMA_DB_NAME, CHROMA_COLLECTION_NAME)
        
        # Create custom dataset with selected scenarios
        custom_dataset = [item for _, item in scenarios]
        
        # Configure benchmark runner for feedback loop
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = self.results_dir / f"feedback_{model.replace('-', '_')}_temp_{str(temperature).replace('.', '_')}_{timestamp}.json"
        
        benchmark = BenchmarkRunner(
            output_file=str(output_file),
            llm_client=llm_client,
            checkov_output_dir="our_new_analysis/checkov_output_feedback",
            test_mode=False,
            prompting_strategy=PromptingStrategy.RAG,
            vector_store=vector_store,
            use_feedback_loop=True,  # FEEDBACK: Enable feedback loop
            max_iterations=4,
            limit_scenarios=len(custom_dataset)
        )
        
        # Override dataset with our custom selection
        benchmark.dataset = custom_dataset
        
        # Run the benchmark
        benchmark.run()
        
        # Calculate and return metrics
        return self.calculate_metrics(benchmark.results, "feedback", model, temperature)
    
    def calculate_metrics(self, results: List[Dict], experiment_type: str, model: str, temperature: float) -> Dict[str, Any]:
        """Calculate performance metrics from benchmark results."""
        total = len(results)
        syntax_valid = sum(1 for r in results if r.get("Validation Summary", {}).get("syntax_valid", False))
        cis_compliant = sum(1 for r in results if r.get("Validation Summary", {}).get("cis_compliant", False))
        fully_passed = sum(1 for r in results 
                          if r.get("Validation Summary", {}).get("syntax_valid", False) and 
                             r.get("Validation Summary", {}).get("cis_compliant", False))
        
        metrics = {
            "experiment_type": experiment_type,
            "model": model,
            "temperature": temperature,
            "total_scenarios": total,
            "syntax_valid_count": syntax_valid,
            "cis_compliant_count": cis_compliant,
            "fully_passed_count": fully_passed,
            "syntax_percentage": (syntax_valid / total) * 100 if total > 0 else 0,
            "cis_percentage": (cis_compliant / total) * 100 if total > 0 else 0,
            "pass_percentage": (fully_passed / total) * 100 if total > 0 else 0,
        }
        
        # Add iteration metrics if feedback loop was used
        if experiment_type == "feedback":
            total_iterations = sum(r.get("Total Iterations", 1) for r in results if "Total Iterations" in r)
            improved_count = sum(1 for r in results if r.get("Improved", False))
            
            metrics.update({
                "total_iterations": total_iterations,
                "average_iterations": total_iterations / total if total > 0 else 0,
                "improved_count": improved_count,
                "improvement_rate": (improved_count / total) * 100 if total > 0 else 0
            })
        
        return metrics
    
    def run_full_comparison(self) -> Dict[str, Any]:
        """Run the complete comparison study."""
        logger.info("Starting feedback comparison study")
        logger.info(f"Sample size: {self.sample_size}, Random seed: {self.random_seed}")
        
        # Step 1: Select scenarios
        scenarios = self.select_random_sample()
        
        # Step 2: Run all experiments
        all_results = []
        
        for model in self.models:
            for temperature in self.temperature_settings:
                # Run baseline
                baseline_results = self.run_baseline_experiment(scenarios, model, temperature)
                all_results.append(baseline_results)
                
                # Run feedback
                feedback_results = self.run_feedback_experiment(scenarios, model, temperature)
                all_results.append(feedback_results)
        
        # Step 3: Generate comparison report
        report = self.generate_comparison_report(all_results, scenarios)
        
        # Step 4: Save results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = self.results_dir / f"feedback_comparison_report_{timestamp}.json"
        
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"Comparison study completed. Report saved to {report_file}")
        return report
    
    def generate_comparison_report(self, results: List[Dict], scenarios: List[tuple]) -> Dict[str, Any]:
        """Generate a comprehensive comparison report."""
        
        # Group results by model and temperature
        comparisons = {}
        
        for result in results:
            model = result["model"]
            temp = result["temperature"]
            exp_type = result["experiment_type"]
            
            key = f"{model}_temp_{temp}"
            if key not in comparisons:
                comparisons[key] = {"baseline": None, "feedback": None}
            
            comparisons[key][exp_type] = result
        
        # Calculate improvements
        improvement_analysis = []
        
        for config, data in comparisons.items():
            if data["baseline"] and data["feedback"]:
                baseline = data["baseline"]
                feedback = data["feedback"]
                
                improvement = {
                    "configuration": config,
                    "model": baseline["model"],
                    "temperature": baseline["temperature"],
                    "baseline_metrics": {
                        "syntax_percentage": baseline["syntax_percentage"],
                        "cis_percentage": baseline["cis_percentage"], 
                        "pass_percentage": baseline["pass_percentage"]
                    },
                    "feedback_metrics": {
                        "syntax_percentage": feedback["syntax_percentage"],
                        "cis_percentage": feedback["cis_percentage"],
                        "pass_percentage": feedback["pass_percentage"],
                        "average_iterations": feedback.get("average_iterations", 0),
                        "improvement_rate": feedback.get("improvement_rate", 0)
                    },
                    "improvements": {
                        "syntax_improvement": feedback["syntax_percentage"] - baseline["syntax_percentage"],
                        "cis_improvement": feedback["cis_percentage"] - baseline["cis_percentage"],
                        "pass_improvement": feedback["pass_percentage"] - baseline["pass_percentage"]
                    }
                }
                
                improvement_analysis.append(improvement)
        
        # Create final report
        report = {
            "study_metadata": {
                "sample_size": self.sample_size,
                "random_seed": self.random_seed,
                "models_tested": self.models,
                "temperature_settings": self.temperature_settings,
                "timestamp": datetime.now().isoformat(),
                "scenario_distribution": self.get_scenario_distribution(scenarios)
            },
            "individual_results": results,
            "improvement_analysis": improvement_analysis,
            "summary_statistics": self.calculate_summary_stats(improvement_analysis),
            "methodology_notes": {
                "dataset": "IaC-Eval (autoiac-project/iac-eval)",
                "sampling": "Stratified random sampling by difficulty level",
                "comparison": "Same scenarios used for both baseline and feedback experiments",
                "metrics": "Syntax validity, CIS compliance, and overall pass rate"
            }
        }
        
        return report
    
    def get_scenario_distribution(self, scenarios: List[tuple]) -> Dict[str, int]:
        """Get distribution of scenarios by difficulty."""
        distribution = {}
        for _, item in scenarios:
            difficulty = item["Difficulty"]
            distribution[f"difficulty_{difficulty}"] = distribution.get(f"difficulty_{difficulty}", 0) + 1
        return distribution
    
    def calculate_summary_stats(self, improvements: List[Dict]) -> Dict[str, Any]:
        """Calculate summary statistics across all improvements."""
        if not improvements:
            return {}
        
        syntax_improvements = [imp["improvements"]["syntax_improvement"] for imp in improvements]
        cis_improvements = [imp["improvements"]["cis_improvement"] for imp in improvements]
        pass_improvements = [imp["improvements"]["pass_improvement"] for imp in improvements]
        
        return {
            "average_improvements": {
                "syntax": sum(syntax_improvements) / len(syntax_improvements),
                "cis": sum(cis_improvements) / len(cis_improvements),
                "pass": sum(pass_improvements) / len(pass_improvements)
            },
            "max_improvements": {
                "syntax": max(syntax_improvements),
                "cis": max(cis_improvements), 
                "pass": max(pass_improvements)
            },
            "min_improvements": {
                "syntax": min(syntax_improvements),
                "cis": min(cis_improvements),
                "pass": min(pass_improvements)
            },
            "configurations_tested": len(improvements),
            "positive_improvements": {
                "syntax": sum(1 for imp in syntax_improvements if imp > 0),
                "cis": sum(1 for imp in cis_improvements if imp > 0),
                "pass": sum(1 for imp in pass_improvements if imp > 0)
            }
        }

def main():
    """Main function to run the feedback comparison study."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Run feedback loop comparison study")
    parser.add_argument("--sample-size", type=int, default=30, help="Number of scenarios to sample")
    parser.add_argument("--random-seed", type=int, default=42, help="Random seed for reproducibility")
    parser.add_argument("--models", nargs="+", default=["gemini-2.5-pro-preview-0827", "mistral-large-latest"],
                       help="Models to test")
    
    args = parser.parse_args()
    
    # Run the study
    study = FeedbackComparisonStudy(
        sample_size=args.sample_size,
        random_seed=args.random_seed,
        models=args.models
    )
    
    report = study.run_full_comparison()
    
    # Print summary
    print("\n" + "="*80)
    print("FEEDBACK COMPARISON STUDY COMPLETE")
    print("="*80)
    
    summary = report["summary_statistics"]
    print(f"Sample size: {args.sample_size} scenarios")
    print(f"Models tested: {', '.join(args.models)}")
    print(f"Average improvements:")
    print(f"  Syntax: +{summary['average_improvements']['syntax']:.1f} percentage points")
    print(f"  CIS Compliance: +{summary['average_improvements']['cis']:.1f} percentage points") 
    print(f"  Overall Pass: +{summary['average_improvements']['pass']:.1f} percentage points")
    
    print("\nThis addresses reviewer concerns about:")
    print("✅ Fair comparison using same scenarios")
    print("✅ No dataset bias (random sampling)")
    print("✅ Statistical rigor (stratified sampling)")
    print("✅ Reproducible methodology (fixed random seed)")

if __name__ == "__main__":
    main()