#!/usr/bin/env python3
"""
Analyze partial temperature 0.4 results and calculate performance metrics
"""

import json
import os
from pathlib import Path

def calculate_metrics(data):
    """Calculate syntax and pass rates from validation data"""
    total = len(data)
    syntax_pass = 0
    full_pass = 0
    
    for item in data:
        validation = item.get('Validation Summary', {})
        if validation.get('syntax_valid', False):
            syntax_pass += 1
            if validation.get('cis_compliant', False):  # Fixed: was 'all_policies_passed'
                full_pass += 1
    
    return {
        'total': total,
        'syntax_rate': (syntax_pass / total * 100) if total > 0 else 0,
        'pass_rate': (full_pass / total * 100) if total > 0 else 0
    }

def analyze_by_difficulty(data):
    """Analyze results by difficulty level"""
    by_difficulty = {}
    
    for item in data:
        diff = item.get('Difficulty', 'Unknown')
        if diff not in by_difficulty:
            by_difficulty[diff] = []
        by_difficulty[diff].append(item)
    
    results = {}
    for diff, items in by_difficulty.items():
        results[diff] = calculate_metrics(items)
    
    return results

def main():
    results_dir = Path("benchmarking_results")
    
    print("Temperature 0.4 Partial Results Analysis")
    print("=" * 50)
    
    # Check available files
    available_files = []
    for provider in ['mistralai', 'gemini']:
        provider_dir = results_dir / provider
        if provider_dir.exists():
            for file in provider_dir.glob("*_0.4_*.json"):
                available_files.append(file)
    
    print(f"Found {len(available_files)} temperature 0.4 result files:")
    for file in available_files:
        print(f"  - {file}")
    
    print("\n" + "=" * 50)
    
    # Analyze each file
    for file_path in available_files:
        print(f"\nAnalyzing: {file_path.name}")
        print("-" * 40)
        
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
            
            # Extract model and strategy from filename
            filename = file_path.stem
            parts = filename.split('_')
            if len(parts) >= 4:
                model = parts[0]
                temp = parts[1]
                strategy = '_'.join(parts[2:]).replace('PromptingStrategy.', '')
                
                print(f"Model: {model}")
                print(f"Strategy: {strategy}")
                print(f"Temperature: {temp}")
                
                # Overall metrics
                overall = calculate_metrics(data)
                print(f"Total scenarios: {overall['total']}")
                print(f"Syntax rate: {overall['syntax_rate']:.2f}%")
                print(f"Pass rate: {overall['pass_rate']:.2f}%")
                
                # By difficulty
                by_diff = analyze_by_difficulty(data)
                print("\nBy Difficulty Level:")
                for diff in sorted(by_diff.keys()):
                    metrics = by_diff[diff]
                    print(f"  Difficulty {diff}: {metrics['syntax_rate']:.2f}% syntax, {metrics['pass_rate']:.2f}% pass ({metrics['total']} scenarios)")
        
        except Exception as e:
            print(f"Error analyzing {file_path}: {e}")
    
    print("\n" + "=" * 50)
    print("Analysis complete!")

if __name__ == "__main__":
    main() 