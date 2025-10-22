#!/usr/bin/env python3
"""
Analyze temperature 0.4 results from feedback_logs directory
"""

import json
import os
from pathlib import Path
from collections import defaultdict

def parse_filename(filename):
    """Extract strategy, temperature, and run_id from filename"""
    # Example: bench_few_shot_temp_0_4_final_summary_450_20250730_214028.json
    parts = filename.split('_')
    if len(parts) >= 6 and 'temp_0_4' in filename:
        strategy = parts[1]  # few_shot, zero_shot, etc.
        run_id = parts[5]    # 450
        return strategy, run_id
    return None, None

def analyze_feedback_logs():
    """Analyze all temperature 0.4 files in feedback_logs"""
    feedback_dir = Path("feedback_logs")
    
    if not feedback_dir.exists():
        print("feedback_logs directory not found!")
        return
    
    # Group files by strategy
    strategies = defaultdict(list)
    
    print("Temperature 0.4 Feedback Logs Analysis")
    print("=" * 50)
    
    # Find all temp 0.4 files
    temp_04_files = []
    for file in feedback_dir.glob("*temp_0_4*.json"):
        temp_04_files.append(file)
    
    print(f"Found {len(temp_04_files)} temperature 0.4 files")
    
    # Parse and group by strategy
    for file_path in temp_04_files:
        strategy, run_id = parse_filename(file_path.name)
        if strategy and run_id:
            try:
                with open(file_path, 'r') as f:
                    data = json.load(f)
                    strategies[strategy].append(data)
            except Exception as e:
                print(f"Error reading {file_path.name}: {e}")
    
    print(f"\nStrategies found: {list(strategies.keys())}")
    print("=" * 50)
    
    # Analyze each strategy
    for strategy, files in strategies.items():
        print(f"\n{strategy.upper()} Strategy Analysis:")
        print("-" * 40)
        print(f"Total scenarios: {len(files)}")
        
        # Calculate metrics
        syntax_valid = sum(1 for f in files if f.get('final_state', {}).get('syntax_valid', False))
        cis_compliant = sum(1 for f in files if f.get('final_state', {}).get('cis_compliant', False))
        
        syntax_rate = (syntax_valid / len(files) * 100) if files else 0
        pass_rate = (cis_compliant / len(files) * 100) if files else 0
        
        print(f"Syntax valid: {syntax_valid}/{len(files)} ({syntax_rate:.2f}%)")
        print(f"CIS compliant: {cis_compliant}/{len(files)} ({pass_rate:.2f}%)")
        
        # Analyze by difficulty (if available)
        by_difficulty = defaultdict(list)
        for f in files:
            # Try to get difficulty from the data
            difficulty = f.get('difficulty', 'Unknown')
            if difficulty == 'Unknown':
                # Try to extract from prompt_id or other fields
                prompt_id = f.get('prompt_id', 0)
                # IaC-Eval has difficulty levels based on prompt ranges
                if 1 <= prompt_id <= 76:
                    difficulty = 1
                elif 77 <= prompt_id <= 152:
                    difficulty = 2
                elif 153 <= prompt_id <= 228:
                    difficulty = 3
                elif 229 <= prompt_id <= 304:
                    difficulty = 4
                elif 305 <= prompt_id <= 380:
                    difficulty = 5
                elif 381 <= prompt_id <= 458:
                    difficulty = 6
            by_difficulty[difficulty].append(f)
        
        if by_difficulty:
            print("\nBy Difficulty Level:")
            for diff in sorted(by_difficulty.keys()):
                scenarios = by_difficulty[diff]
                syntax_valid_diff = sum(1 for f in scenarios if f.get('final_state', {}).get('syntax_valid', False))
                cis_compliant_diff = sum(1 for f in scenarios if f.get('final_state', {}).get('cis_compliant', False))
                
                syntax_rate_diff = (syntax_valid_diff / len(scenarios) * 100) if scenarios else 0
                pass_rate_diff = (cis_compliant_diff / len(scenarios) * 100) if scenarios else 0
                
                print(f"  Difficulty {diff}: {syntax_rate_diff:.2f}% syntax, {pass_rate_diff:.2f}% pass ({len(scenarios)} scenarios)")
        
        # Show some examples of failed cases
        failed_cases = [f for f in files if not f.get('final_state', {}).get('syntax_valid', False)]
        if failed_cases and len(failed_cases) <= 5:
            print(f"\nSample failed cases:")
            for case in failed_cases[:3]:
                print(f"  - Prompt ID {case.get('prompt_id', 'Unknown')}: {case.get('question', 'No question')[:60]}...")

if __name__ == "__main__":
    analyze_feedback_logs() 