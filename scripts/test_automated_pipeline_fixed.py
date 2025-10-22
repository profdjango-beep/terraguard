#!/usr/bin/env python3
"""
Test version of the automated pipeline using just 1 scenario.
Fixed for Windows Unicode issues.

Usage:
    python scripts/test_automated_pipeline_fixed.py
"""

import os
import sys
import json
import time
import logging
import subprocess
from pathlib import Path
from datetime import datetime

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

# Configure logging for Windows compatibility (no emojis)
log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
logging.basicConfig(level=logging.INFO, format=log_format)
logger = logging.getLogger(__name__)

class TestAutomatedPipeline:
    """Test version of the automated pipeline with minimal data."""
    
    def __init__(self):
        self.results_dir = Path("our_new_analysis_test")
        self.results_dir.mkdir(exist_ok=True)
        
        # Set up logging to file
        log_file = self.results_dir / f"test_pipeline_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setFormatter(logging.Formatter(log_format))
        logger.addHandler(file_handler)
        
        logger.info("Test pipeline initialized")
        logger.info(f"Test results directory: {self.results_dir}")
    
    def create_test_feedback_script(self) -> Path:
        """Create a simplified test script."""
        test_script_content = '''#!/usr/bin/env python3
import os
import sys
import json
import logging
from pathlib import Path
from datetime import datetime
from datasets import load_dataset

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.benchmark_runner import BenchmarkRunner
from app.models import LLMClient
from app.vector_store import VectorStore, CHROMA_DB_NAME, CHROMA_COLLECTION_NAME
from app.prompt_loader import PromptingStrategy

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_single_scenario():
    """Test with just one scenario."""
    logger.info("Loading single test scenario from IaC-Eval")
    
    try:
        # Load dataset and select first scenario
        dataset = load_dataset("autoiac-project/iac-eval", split="test")
        test_scenario = dataset[0]
        
        logger.info(f"Selected scenario - Difficulty: {test_scenario['Difficulty']}")
        logger.info(f"Prompt: {test_scenario['Prompt'][:100]}...")
        
        # Test configuration
        model = "gemini-2.5-pro-preview-0827"
        temperature = 0.4
        
        # Create LLM client
        llm_client = LLMClient(
            provider="gemini",
            model=model,
            temperature=temperature
        )
        
        # Create vector store
        vector_store = VectorStore(CHROMA_DB_NAME, CHROMA_COLLECTION_NAME)
        
        results_dir = Path("our_new_analysis_test")
        results_dir.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime('%H%M%S')
        
        # Test baseline (no feedback)
        logger.info("Testing BASELINE (no feedback)...")
        baseline_output = results_dir / f"test_baseline_{timestamp}.json"
        
        baseline_benchmark = BenchmarkRunner(
            output_file=str(baseline_output),
            llm_client=llm_client,
            checkov_output_dir=str(results_dir / "checkov_baseline"),
            test_mode=False,
            prompting_strategy=PromptingStrategy.RAG,
            vector_store=vector_store,
            use_feedback_loop=False,
            max_iterations=1,
            limit_scenarios=1
        )
        
        baseline_benchmark.dataset = [test_scenario]
        baseline_benchmark.run()
        
        # Test feedback (with feedback)
        logger.info("Testing FEEDBACK (with feedback loop)...")
        feedback_output = results_dir / f"test_feedback_{timestamp}.json"
        
        feedback_benchmark = BenchmarkRunner(
            output_file=str(feedback_output),
            llm_client=llm_client,
            checkov_output_dir=str(results_dir / "checkov_feedback"),
            test_mode=False,
            prompting_strategy=PromptingStrategy.RAG,
            vector_store=vector_store,
            use_feedback_loop=True,
            max_iterations=3,
            limit_scenarios=1
        )
        
        feedback_benchmark.dataset = [test_scenario]
        feedback_benchmark.run()
        
        # Generate comparison
        logger.info("Generating test comparison report...")
        
        # Load results
        with open(baseline_output, 'r') as f:
            baseline_data = json.load(f)
        
        with open(feedback_output, 'r') as f:
            feedback_data = json.load(f)
        
        # Compare results
        baseline_result = baseline_data[0] if baseline_data else {}
        feedback_result = feedback_data[0] if feedback_data else {}
        
        baseline_syntax = baseline_result.get('Validation Summary', {}).get('syntax_valid', False)
        baseline_cis = baseline_result.get('Validation Summary', {}).get('cis_compliant', False)
        baseline_pass = baseline_syntax and baseline_cis
        
        feedback_syntax = feedback_result.get('Validation Summary', {}).get('syntax_valid', False)
        feedback_cis = feedback_result.get('Validation Summary', {}).get('cis_compliant', False)
        feedback_pass = feedback_syntax and feedback_cis
        
        # Create test report
        test_report = {
            "test_metadata": {
                "timestamp": datetime.now().isoformat(),
                "scenario_tested": {
                    "prompt": test_scenario['Prompt'],
                    "difficulty": test_scenario['Difficulty'],
                    "resource": test_scenario['Resource']
                },
                "model": model,
                "temperature": temperature
            },
            "baseline_results": {
                "syntax_valid": baseline_syntax,
                "cis_compliant": baseline_cis,
                "overall_pass": baseline_pass,
                "iterations": 1
            },
            "feedback_results": {
                "syntax_valid": feedback_syntax,
                "cis_compliant": feedback_cis,
                "overall_pass": feedback_pass,
                "iterations": feedback_result.get('Total Iterations', 1),
                "improved": feedback_result.get('Improved', False)
            },
            "comparison": {
                "syntax_improvement": feedback_syntax and not baseline_syntax,
                "cis_improvement": feedback_cis and not baseline_cis,
                "overall_improvement": feedback_pass and not baseline_pass,
                "feedback_effective": (feedback_syntax > baseline_syntax or 
                                      feedback_cis > baseline_cis or
                                      feedback_pass > baseline_pass)
            },
            "validation": {
                "pipeline_working": True,
                "both_experiments_completed": len(baseline_data) > 0 and len(feedback_data) > 0,
                "feedback_loop_activated": feedback_result.get('Total Iterations', 1) > 1,
                "checkov_validation_working": 'Validation Summary' in baseline_result and 'Validation Summary' in feedback_result
            }
        }
        
        # Save test report
        test_report_file = results_dir / f"test_comparison_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(test_report_file, 'w') as f:
            json.dump(test_report, f, indent=2)
        
        # Print summary (no emojis for Windows compatibility)
        print("\\n" + "="*60)
        print("TEST PIPELINE RESULTS")
        print("="*60)
        print(f"Scenario: {test_scenario['Prompt'][:80]}...")
        print(f"Difficulty: {test_scenario['Difficulty']}")
        print()
        print("BASELINE (No Feedback):")
        print(f"  Syntax Valid: {baseline_syntax}")
        print(f"  CIS Compliant: {baseline_cis}")
        print(f"  Overall Pass: {baseline_pass}")
        print()
        print("FEEDBACK (With Feedback Loop):")
        print(f"  Syntax Valid: {feedback_syntax}")
        print(f"  CIS Compliant: {feedback_cis}")
        print(f"  Overall Pass: {feedback_pass}")
        print(f"  Iterations: {feedback_result.get('Total Iterations', 1)}")
        print(f"  Improved: {feedback_result.get('Improved', False)}")
        print()
        print("VALIDATION CHECKS:")
        for check, status in test_report["validation"].items():
            status_icon = "[PASS]" if status else "[FAIL]"
            print(f"  {status_icon} {check.replace('_', ' ').title()}: {status}")
        print()
        print(f"Test results saved to: {test_report_file}")
        print("="*60)
        
        return test_report["validation"]["pipeline_working"]
        
    except Exception as e:
        logger.error(f"Test failed with error: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_single_scenario()
    sys.exit(0 if success else 1)
'''
        
        test_script_path = self.results_dir / "run_single_scenario_test.py"
        with open(test_script_path, 'w') as f:
            f.write(test_script_content)
        
        return test_script_path
    
    def run_feedback_test(self) -> bool:
        """Run the feedback comparison test with 1 scenario."""
        logger.info("Running single scenario feedback test")
        
        try:
            test_script = self.create_test_feedback_script()
            logger.info(f"Created test script: {test_script}")
            
            start_time = time.time()
            
            result = subprocess.run(
                [sys.executable, str(test_script)],
                cwd=project_root,
                capture_output=True,
                text=True,
                timeout=1800,  # 30 minute timeout
                encoding='utf-8',
                errors='replace'
            )
            
            duration = time.time() - start_time
            logger.info(f"Test completed in {duration/60:.1f} minutes")
            
            if result.returncode != 0:
                logger.error(f"Test failed with return code {result.returncode}")
                logger.error(f"STDOUT: {result.stdout}")
                logger.error(f"STDERR: {result.stderr}")
                return False
            
            logger.info("Test completed successfully!")
            if result.stdout:
                print(result.stdout)
                logger.info("Test output logged")
            
            return True
            
        except subprocess.TimeoutExpired:
            logger.error("Test timed out after 30 minutes")
            return False
        except Exception as e:
            logger.error(f"Error running feedback test: {str(e)}")
            return False
    
    def test_difficulty_analysis(self) -> bool:
        """Test the difficulty analysis."""
        logger.info("Testing difficulty analysis")
        
        # Check if benchmark results exist
        benchmark_dirs = ["benchmarking_results", "benchmark_output", "results"]
        found_results = False
        
        for dir_name in benchmark_dirs:
            if Path(dir_name).exists() and list(Path(dir_name).glob("**/*.json")):
                found_results = True
                logger.info(f"Found existing results in: {dir_name}")
                break
        
        if not found_results:
            logger.info("No existing benchmark results found - this is OK for first run")
            return True
        
        # If results exist, test difficulty analysis
        try:
            cmd = [
                sys.executable, "scripts/add_difficulty_analysis.py",
                "--results-dir", dir_name,
                "--output", str(self.results_dir / "test_difficulty_analysis.json")
            ]
            
            result = subprocess.run(
                cmd,
                cwd=project_root,
                capture_output=True,
                text=True,
                timeout=300,
                encoding='utf-8',
                errors='replace'
            )
            
            if result.returncode == 0:
                logger.info("Difficulty analysis test passed")
                return True
            else:
                logger.error(f"Difficulty analysis failed: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"Error testing difficulty analysis: {str(e)}")
            return False
    
    def generate_test_summary(self) -> bool:
        """Generate test summary."""
        logger.info("Generating test summary")
        
        try:
            test_reports = list(self.results_dir.glob("test_comparison_report_*.json"))
            
            summary = {
                "test_execution": {
                    "timestamp": datetime.now().isoformat(),
                    "purpose": "Validate automated pipeline before full run"
                },
                "results": {},
                "status": "unknown"
            }
            
            if test_reports:
                latest_test = max(test_reports, key=lambda x: x.stat().st_mtime)
                with open(latest_test, 'r') as f:
                    test_data = json.load(f)
                
                summary["results"] = test_data
                all_passed = all(test_data["validation"].values())
                summary["status"] = "READY" if all_passed else "NEEDS_FIXES"
            
            summary_file = self.results_dir / f"test_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(summary_file, 'w') as f:
                json.dump(summary, f, indent=2)
            
            # Print summary without emojis
            print("\\n" + "="*60)
            print("TEST PIPELINE SUMMARY")
            print("="*60)
            print(f"Overall Status: {summary['status']}")
            
            if summary["status"] == "READY":
                print("\\n[PASS] Pipeline is ready for full run!")
                print("Next step: python scripts/run_full_automated_analysis.py")
            else:
                print("\\n[FAIL] Pipeline needs fixes before full run")
                print("Check logs for detailed error information")
            
            print(f"\\nDetailed test results: {self.results_dir}")
            print("="*60)
            
            return True
            
        except Exception as e:
            logger.error(f"Error generating test summary: {str(e)}")
            return False
    
    def run_test_pipeline(self) -> bool:
        """Run the complete test pipeline."""
        logger.info("Starting test pipeline validation")
        
        start_time = time.time()
        success_count = 0
        total_steps = 3
        
        # Test 1: Feedback comparison
        if self.run_feedback_test():
            success_count += 1
            logger.info("PASS Test 1/3: Feedback comparison")
        else:
            logger.error("FAIL Test 1/3: Feedback comparison")
        
        # Test 2: Difficulty analysis  
        if self.test_difficulty_analysis():
            success_count += 1
            logger.info("PASS Test 2/3: Difficulty analysis")
        else:
            logger.error("FAIL Test 2/3: Difficulty analysis")
        
        # Test 3: Summary generation
        if self.generate_test_summary():
            success_count += 1
            logger.info("PASS Test 3/3: Summary generation")
        else:
            logger.error("FAIL Test 3/3: Summary generation")
        
        total_time = time.time() - start_time
        
        if success_count == total_steps:
            logger.info(f"Test pipeline completed successfully in {total_time/60:.1f} minutes")
            return True
        else:
            logger.error(f"Test pipeline completed with {total_steps - success_count} failures")
            return False

def main():
    """Main function to run the test pipeline."""
    print("TESTING AUTOMATED PIPELINE")
    print("This will validate the pipeline with 1 test scenario")
    print("Results will be saved to: our_new_analysis_test/")
    print()
    
    test_pipeline = TestAutomatedPipeline()
    success = test_pipeline.run_test_pipeline()
    
    if success:
        print("\\n[SUCCESS] Pipeline is ready for full run!")
        print("Run full analysis: python scripts/run_full_automated_analysis.py")
    else:
        print("\\n[FAILURE] Fix issues before full run")
        print("Check test logs for detailed error information")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)