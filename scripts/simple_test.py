#!/usr/bin/env python3
"""
Simple test to verify the pipeline works with 1 scenario.
This directly uses the existing feedback comparison script with minimal parameters.
"""

import os
import sys
import logging
import subprocess
from pathlib import Path
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_pipeline():
    """Test the pipeline with minimal parameters."""
    print("SIMPLE PIPELINE TEST")
    print("Testing with 1 scenario to validate functionality")
    print("="*60)
    
    project_root = Path(__file__).parent.parent
    
    try:
        # Test the feedback comparison with just 1 scenario
        cmd = [
            sys.executable, "scripts/run_feedback_comparison_study.py",
            "--sample-size", "1",  # Just 1 scenario for testing
            "--random-seed", "42",
            "--models", "gemini-2.5-pro-preview-0827"  # Just one model
        ]
        
        logger.info(f"Running test command: {' '.join(cmd)}")
        logger.info("This will take approximately 5-10 minutes...")
        
        start_time = datetime.now()
        
        result = subprocess.run(
            cmd,
            cwd=project_root,
            capture_output=True,
            text=True,
            timeout=1200  # 20 minute timeout
        )
        
        duration = datetime.now() - start_time
        logger.info(f"Test completed in {duration.total_seconds()/60:.1f} minutes")
        
        if result.returncode == 0:
            print("\n" + "="*60)
            print("[SUCCESS] Pipeline test passed!")
            print("="*60)
            print("Pipeline is working correctly with 1 scenario")
            print("You can now run the full analysis:")
            print("python scripts/run_full_automated_analysis_clean.py")
            print("="*60)
            
            if result.stdout:
                print("\nTest Output:")
                print(result.stdout[-1000:])  # Show last 1000 characters
            
            return True
        else:
            print("\n" + "="*60)
            print("[FAILURE] Pipeline test failed!")
            print("="*60)
            print(f"Return code: {result.returncode}")
            print(f"STDERR: {result.stderr}")
            print("="*60)
            return False
            
    except subprocess.TimeoutExpired:
        print("\n[TIMEOUT] Test took too long (>20 minutes)")
        return False
    except Exception as e:
        print(f"\n[ERROR] Test failed with exception: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_pipeline()
    sys.exit(0 if success else 1)