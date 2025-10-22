#!/usr/bin/env python3
"""
Test script to verify feedback loop iteration fix with just 1 scenario and 1 model.
This ensures the fix is working before running full experiments.
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from app.benchmark_runner import BenchmarkRunner
from app.models import LLMClient
from app.vector_store import VectorStore, CHROMA_DB_NAME, CHROMA_COLLECTION_NAME
from app.prompt_loader import PromptingStrategy

def test_single_scenario_feedback():
    """Test feedback loop fix with 1 scenario that's likely to fail initially."""
    print("Testing feedback loop fix with single scenario...")
    
    # Create results directory
    results_dir = Path("our_new_analysis/single_test_fixed")
    results_dir.mkdir(exist_ok=True)
    
    # Load one scenario that failed in our previous results (from Mistral feedback)
    # Let's use the second scenario which was failing: RDS database with S3 import
    test_scenario = [{
        "Prompt ID": 2,
        "Resource": "aws_db_instance", 
        "Prompt": "create an aws database restored from s3",
        "Rego intent": "package terraform.validation\n\ndefault is_valid_db_instance = false\n\n# Rule to check if a valid aws_db_instance exists\nis_valid_db_instance {\n\tresource := input.configuration.root_module.resources[_]\n\tresource.type == \"aws_db_instance\"\n\thas_required_db_arguments\n}\n\n# Helper rule to check if all required arguments are present and valid\nhas_required_db_arguments {\n\tresource := input.configuration.root_module.resources[_]\n\tresource.type == \"aws_db_instance\"\n\trequirement1(resource.expressions)\n\trequirement2(resource.expressions)\n    requirement3(resource.expressions)\n    resource.expressions.s3_import\n}\n\n# 1, allocated_storage and engine or snapshot_identifier or replace_source_db\nrequirement1(expressions) {\n\texpressions.allocated_storage\n\texpressions.engine\n    expressions.username\n\tis_valid_engine(expressions.engine.constant_value)\n}\n\nrequirement1(expressions) {\n\texpressions.snapshot_identifier\n}\n\nrequirement1(expressions) {\n\texpressions.replicate_source_db\n}\n\nrequirement2(expressions) {\n\texpressions.instance_class\n\tis_valid_instance_class(expressions.instance_class.constant_value)\n}\n\nrequirement3(expressions) {\n\texpressions.password\n}\n\nrequirement3(expressions) {\n\texpressions.manage_master_user_password\n}\n\nrequirement3(expressions) {\n\texpressions.snapshot_identifier\n}\n\nrequirement3(expressions) {\n\texpressions.replicate_source_db\n}\n\nrequirement3(expressions) {\n\texpressions.manage_master_user_password\n}\n\n# Helper rule to validate engine value\nis_valid_engine(engine) {\n\tengine_set := {\n        \"mysql\",\n        \"postgres\",\n        \"mariadb\",\n        \"oracle-se\",\n        \"oracle-se1\",\n        \"oracle-se2\",\n        \"oracle-ee\",\n        \"sqlserver-ee\",\n        \"sqlserver-se\",\n        \"sqlserver-ex\",\n        \"sqlserver-web\"\n    }\n\tengine_set[engine]\n}\n\n# Helper rule to validate instance class type\nis_valid_instance_class(instance_class) {\n\tinstance_class_starts_with(instance_class, \"db.\")\n}\n\n# Helper rule to check prefix of instance class\ninstance_class_starts_with(instance_class, prefix) {\n\tstartswith(instance_class, prefix)\n}\n\n",
        "Difficulty": 2,
        "Reference output": "resource \"aws_db_instance\" \"default\" {\n  allocated_storage    = 20\n  engine               = \"mysql\"\n  instance_class       = \"db.t3.micro\"\n  username             = \"foo\"\n  password             = \"foobarbaz\"\n  s3_import {\n    bucket_name           = \"mybucket\"\n    ingestion_role        = \"arn:aws:iam::1234567890:role/role-xtrabackup-rds-restore\"\n    source_engine         = \"mysql\"\n    source_engine_version = \"5.6\"\n  }\n}",
        "Intent": "Has one \"aws_db_instance\" resource with s3_import block"
    }]
    
    print(f"Testing scenario: {test_scenario[0]['Prompt']}")
    print(f"This scenario requires s3_import block and often fails initially")
    
    # Create LLM client (Mistral for testing since it showed more improvement potential)
    llm_client = LLMClient(
        provider="mistralai",
        model="mistral-large-latest",
        temperature=0.1
    )
    
    # Create vector store
    vector_store = VectorStore(CHROMA_DB_NAME, CHROMA_COLLECTION_NAME)
    
    # Configure benchmark runner for feedback loop with fix
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = results_dir / f"single_test_feedback_fixed_{timestamp}.json"
    
    benchmark = BenchmarkRunner(
        output_file=str(output_file),
        llm_client=llm_client,
        checkov_output_dir=str(results_dir / "checkov_output"),
        test_mode=False,
        prompting_strategy=PromptingStrategy.RAG,
        vector_store=vector_store,
        use_feedback_loop=True,  # FEEDBACK: With iteration fix
        max_iterations=4,  # Should now properly pass to RAG pipeline
        limit_scenarios=1
    )
    
    # Override dataset with our test scenario
    benchmark.dataset = test_scenario
    
    # Run the benchmark
    print("Running single scenario with feedback loop fix...")
    print("Expected: Multiple iterations if scenario fails initially")
    print("Max iterations: 4")
    print()
    
    benchmark.run()
    
    # Analyze results
    if output_file.exists():
        with open(output_file, 'r') as f:
            results = json.load(f)
        
        if len(results) > 0:
            result = results[0]
            val_summary = result.get('Validation Summary', {})
            total_iterations = result.get('Total Iterations', 1)
            iterations_data = result.get('Iterations', [])
            improved = result.get('Improved', False)
            
            print("SINGLE SCENARIO TEST RESULTS:")
            print("="*50)
            print(f"Scenario: {result.get('Prompt', 'Unknown')}")
            print(f"Total Iterations: {total_iterations}")
            print(f"Final Status: {val_summary.get('status', 'unknown')}")
            print(f"Syntax Valid: {val_summary.get('syntax_valid', False)}")
            print(f"CIS Compliant: {val_summary.get('cis_compliant', False)}")
            print(f"Improved: {improved}")
            print(f"Iterations Data: {len(iterations_data)} entries")
            print()
            
            # Analyze what happened
            if total_iterations > 1:
                print("[SUCCESS] FEEDBACK LOOP FIX WORKING!")
                print(f"  - Ran {total_iterations} iterations")
                print(f"  - Iterative improvement attempted")
                if improved:
                    print(f"  - Code actually improved through feedback")
                else:
                    print(f"  - Multiple attempts made (improvement may be subtle)")
                print()
                print("READY FOR FULL EXPERIMENT RE-RUN")
                return True
                
            elif total_iterations == 1:
                if val_summary.get('status') == 'passed':
                    print("[INFO] Scenario passed on first attempt")
                    print("  - No feedback loop needed (code was already good)")
                    print("  - This is actually correct behavior")
                    print()
                    print("SHOULD TEST WITH A HARDER SCENARIO")
                    return True
                else:
                    print("[PROBLEM] Still only 1 iteration despite failure")
                    print("  - Feedback loop fix may not be complete")
                    print("  - Need to check RAG pipeline feedback logic")
                    return False
            
        else:
            print("[ERROR] No results generated")
            return False
    else:
        print(f"[ERROR] Output file not created: {output_file}")
        return False

if __name__ == "__main__":
    success = test_single_scenario_feedback()
    print(f"\\nSingle scenario feedback test: {'PASSED' if success else 'FAILED'}")
    if success:
        print("Ready to proceed with full fixed experiment re-run")
    else:
        print("Need to investigate feedback loop configuration further")
    exit(0 if success else 1)