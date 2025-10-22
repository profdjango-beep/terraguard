#!/usr/bin/env python3
"""
Script to analyze temperature experiment results and generate updated tables
with 0.4 temperature data for the research paper.
"""

import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Any
import pandas as pd

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

def load_experiment_results(results_dir: str = "benchmarking_results") -> Dict[str, Any]:
    """
    Load all experiment results from the benchmarking_results directory.
    
    Returns:
        Dictionary with structure: {model_provider: {model: {temperature: {strategy: results}}}}
    """
    results = {}
    results_path = Path(results_dir)
    
    if not results_path.exists():
        print(f"Results directory '{results_dir}' not found!")
        return results
    
    print(f"Loading results from: {results_path.absolute()}")
    
    for provider_dir in results_path.iterdir():
        if not provider_dir.is_dir():
            continue
            
        provider_name = provider_dir.name
        results[provider_name] = {}
        
        for result_file in provider_dir.glob("*.json"):
            try:
                # Parse filename: model_temperature_strategy.json
                filename_parts = result_file.stem.split('_')
                if len(filename_parts) < 3:
                    continue
                
                # Extract model name (everything except last 2 parts which are temp and strategy)
                model_parts = filename_parts[:-2]
                model_name = '_'.join(model_parts)
                temperature = float(filename_parts[-2])
                strategy = filename_parts[-1]
                
                # Load the JSON data
                with open(result_file, 'r') as f:
                    data = json.load(f)
                
                # Initialize nested dictionaries if needed
                if model_name not in results[provider_name]:
                    results[provider_name][model_name] = {}
                if temperature not in results[provider_name][model_name]:
                    results[provider_name][model_name][temperature] = {}
                
                results[provider_name][model_name][temperature][strategy] = data
                
                print(f"  Loaded: {provider_name}/{model_name} | Temp {temperature} | {strategy} | {len(data)} entries")
                
            except Exception as e:
                print(f"  Error loading {result_file}: {e}")
    
    return results

def calculate_metrics(results_data: List[Dict[str, Any]]) -> Dict[str, float]:
    """
    Calculate Syntax% and Pass% metrics from results data.
    
    Args:
        results_data: List of experiment results
        
    Returns:
        Dictionary with 'syntax_percent' and 'pass_percent' keys
    """
    if not results_data:
        return {'syntax_percent': 0.0, 'pass_percent': 0.0}
    
    total_count = len(results_data)
    syntax_valid_count = 0
    fully_compliant_count = 0
    
    for result in results_data:
        validation_summary = result.get('Validation Summary', {})
        
        # Check syntax validity
        if validation_summary.get('syntax_valid', False):
            syntax_valid_count += 1
            
            # Check full compliance (syntax + all security policies)
            if validation_summary.get('cis_compliant', False):
                fully_compliant_count += 1
    
    syntax_percent = (syntax_valid_count / total_count) * 100
    pass_percent = (fully_compliant_count / total_count) * 100
    
    return {
        'syntax_percent': round(syntax_percent, 2),
        'pass_percent': round(pass_percent, 2)
    }

def generate_strategy_tables(results: Dict[str, Any]) -> Dict[str, str]:
    """
    Generate LaTeX tables for each prompting strategy with temperature 0.1, 0.4, 0.7.
    
    Returns:
        Dictionary with strategy names as keys and LaTeX table strings as values
    """
    strategies = ['zero_shot', 'few_shot', 'chain_of_thought', 'rag']
    strategy_names = {
        'zero_shot': 'Zero-Shot',
        'few_shot': 'Few-Shot', 
        'chain_of_thought': 'Chain-of-Thought',
        'rag': 'RAG'
    }
    
    tables = {}
    
    for strategy in strategies:
        table_name = strategy_names[strategy]
        
        # Start LaTeX table
        latex_table = f"""\\begin{{table}}[h]
\\centering
\\caption{{{table_name} Performance: Mistral vs Gemini}}
\\resizebox{{\\columnwidth}}{{!}}{{%
\\begin{{tabular}}{{c|ccc|ccc|ccc|ccc}}
\\toprule
\\multirow{{2}}{{*}}{{Diff}} & \\multicolumn{{6}}{{c|}}{{Mistral}} & \\multicolumn{{6}}{{c}}{{Gemini}} \\\\
\\cmidrule{{2-13}}
& \\multicolumn{{2}}{{c|}}{{Temp 0.1}} & \\multicolumn{{2}}{{c|}}{{Temp 0.4}} & \\multicolumn{{2}}{{c|}}{{Temp 0.7}} & \\multicolumn{{2}}{{c|}}{{Temp 0.1}} & \\multicolumn{{2}}{{c|}}{{Temp 0.4}} & \\multicolumn{{2}}{{c}}{{Temp 0.7}} \\\\
& Syntax & Pass & Syntax & Pass & Syntax & Pass & Syntax & Pass & Syntax & Pass & Syntax & Pass \\\\
\\midrule
"""
        
        # Collect data for each difficulty level
        difficulty_data = {}
        
        # Process Mistral results
        mistral_data = results.get('mistralai', {})
        for model_name, model_results in mistral_data.items():
            for temp in [0.1, 0.4, 0.7]:
                if temp in model_results and strategy in model_results[temp]:
                    strategy_results = model_results[temp][strategy]
                    
                    # Group by difficulty
                    for result in strategy_results:
                        diff = result.get('Difficulty', 1)
                        if diff not in difficulty_data:
                            difficulty_data[diff] = {
                                'mistral': {0.1: {}, 0.4: {}, 0.7: {}},
                                'gemini': {0.1: {}, 0.4: {}, 0.7: {}}
                            }
                        
                        if temp not in difficulty_data[diff]['mistral']:
                            difficulty_data[diff]['mistral'][temp] = []
                        difficulty_data[diff]['mistral'][temp].append(result)
        
        # Process Gemini results
        gemini_data = results.get('gemini', {})
        for model_name, model_results in gemini_data.items():
            for temp in [0.1, 0.4, 0.7]:
                if temp in model_results and strategy in model_results[temp]:
                    strategy_results = model_results[temp][strategy]
                    
                    # Group by difficulty
                    for result in strategy_results:
                        diff = result.get('Difficulty', 1)
                        if diff not in difficulty_data:
                            difficulty_data[diff] = {
                                'mistral': {0.1: {}, 0.4: {}, 0.7: {}},
                                'gemini': {0.1: {}, 0.4: {}, 0.7: {}}
                            }
                        
                        if temp not in difficulty_data[diff]['gemini']:
                            difficulty_data[diff]['gemini'][temp] = []
                        difficulty_data[diff]['gemini'][temp].append(result)
        
        # Generate table rows
        for diff in sorted(difficulty_data.keys()):
            row_data = []
            best_values = {'syntax': 0, 'pass': 0}
            
            # Collect all values for this difficulty level
            all_metrics = []
            
            for model in ['mistral', 'gemini']:
                for temp in [0.1, 0.4, 0.7]:
                    if temp in difficulty_data[diff][model]:
                        metrics = calculate_metrics(difficulty_data[diff][model][temp])
                        all_metrics.append(metrics)
                        row_data.extend([metrics['syntax_percent'], metrics['pass_percent']])
                    else:
                        row_data.extend([0.0, 0.0])
            
            # Find best values for bolding
            if all_metrics:
                best_values['syntax'] = max(m['syntax_percent'] for m in all_metrics)
                best_values['pass'] = max(m['pass_percent'] for m in all_metrics)
            
            # Format row with bolding for best values
            formatted_values = []
            for i, value in enumerate(row_data):
                is_syntax = i % 2 == 0
                metric_type = 'syntax' if is_syntax else 'pass'
                
                if value == best_values[metric_type] and value > 0:
                    formatted_values.append(f"\\textbf{{{value:.2f}}}")
                else:
                    formatted_values.append(f"{value:.2f}")
            
            # Add table row
            latex_table += f"{diff} & " + " & ".join(formatted_values) + " \\\\\n"
        
        # Calculate averages
        avg_row_data = []
        for model in ['mistral', 'gemini']:
            for temp in [0.1, 0.4, 0.7]:
                all_results_for_temp = []
                for diff in difficulty_data.keys():
                    if temp in difficulty_data[diff][model]:
                        all_results_for_temp.extend(difficulty_data[diff][model][temp])
                
                if all_results_for_temp:
                    avg_metrics = calculate_metrics(all_results_for_temp)
                    avg_row_data.extend([avg_metrics['syntax_percent'], avg_metrics['pass_percent']])
                else:
                    avg_row_data.extend([0.0, 0.0])
        
        # Find best averages for bolding
        avg_best = {'syntax': 0, 'pass': 0}
        if avg_row_data:
            syntax_values = [avg_row_data[i] for i in range(0, len(avg_row_data), 2)]
            pass_values = [avg_row_data[i] for i in range(1, len(avg_row_data), 2)]
            avg_best['syntax'] = max(syntax_values) if syntax_values else 0
            avg_best['pass'] = max(pass_values) if pass_values else 0
        
        # Format average row
        formatted_avg = []
        for i, value in enumerate(avg_row_data):
            is_syntax = i % 2 == 0
            metric_type = 'syntax' if is_syntax else 'pass'
            
            if value == avg_best[metric_type] and value > 0:
                formatted_avg.append(f"\\textbf{{{value:.2f}}}")
            else:
                formatted_avg.append(f"{value:.2f}")
        
        latex_table += "\\midrule\n"
        latex_table += "\\textbf{Average} & " + " & ".join(formatted_avg) + " \\\\\n"
        
        # Close table
        latex_table += """\\bottomrule
\\end{tabular}%
}
\\end{table}

"""
        
        tables[strategy] = latex_table
    
    return tables

def generate_summary_report(results: Dict[str, Any]) -> str:
    """
    Generate a summary report of the temperature experiments.
    """
    report = "# Temperature Experiments Summary Report\n\n"
    
    # Count total experiments
    total_experiments = 0
    successful_experiments = 0
    
    for provider, provider_results in results.items():
        for model, model_results in provider_results.items():
            for temp, temp_results in model_results.items():
                for strategy, strategy_results in temp_results.items():
                    total_experiments += 1
                    if strategy_results:  # Has data
                        successful_experiments += 1
    
    report += f"## Overview\n"
    report += f"- Total experiments: {total_experiments}\n"
    report += f"- Successful experiments: {successful_experiments}\n"
    report += f"- Success rate: {(successful_experiments/total_experiments)*100:.1f}%\n\n"
    
    # Temperature comparison
    report += "## Temperature Impact Analysis\n\n"
    
    for provider in ['mistralai', 'gemini']:
        if provider not in results:
            continue
            
        report += f"### {provider.title()} Results\n\n"
        
        for model_name, model_results in results[provider].items():
            report += f"#### {model_name}\n\n"
            
            for strategy in ['zero_shot', 'few_shot', 'chain_of_thought', 'rag']:
                strategy_data = {}
                
                for temp in [0.1, 0.4, 0.7]:
                    if temp in model_results and strategy in model_results[temp]:
                        all_results = model_results[temp][strategy]
                        metrics = calculate_metrics(all_results)
                        strategy_data[temp] = metrics
                
                if strategy_data:
                    report += f"**{strategy.replace('_', ' ').title()}:**\n"
                    for temp in [0.1, 0.4, 0.7]:
                        if temp in strategy_data:
                            metrics = strategy_data[temp]
                            report += f"- Temp {temp}: Syntax {metrics['syntax_percent']:.1f}%, Pass {metrics['pass_percent']:.1f}%\n"
                    report += "\n"
    
    return report

def main():
    """Main function to analyze results and generate tables."""
    print("Temperature Experiments Analysis")
    print("=" * 40)
    
    # Load results
    results = load_experiment_results()
    
    if not results:
        print("No results found. Please run experiments first.")
        return
    
    print(f"\nLoaded results for {len(results)} providers")
    
    # Generate tables
    print("\nGenerating LaTeX tables...")
    tables = generate_strategy_tables(results)
    
    # Save tables to files
    output_dir = Path("temperature_analysis_output")
    output_dir.mkdir(exist_ok=True)
    
    for strategy, table_latex in tables.items():
        table_file = output_dir / f"{strategy}_temperature_table.tex"
        with open(table_file, 'w') as f:
            f.write(table_latex)
        print(f"  Saved: {table_file}")
    
    # Generate and save summary report
    print("\nGenerating summary report...")
    summary = generate_summary_report(results)
    summary_file = output_dir / "temperature_summary_report.md"
    with open(summary_file, 'w') as f:
        f.write(summary)
    print(f"  Saved: {summary_file}")
    
    # Generate combined LaTeX file
    combined_latex = "% Temperature Analysis Tables\n\n"
    for strategy, table_latex in tables.items():
        combined_latex += f"% {strategy.replace('_', ' ').title()} Table\n"
        combined_latex += table_latex + "\n"
    
    combined_file = output_dir / "all_temperature_tables.tex"
    with open(combined_file, 'w') as f:
        f.write(combined_latex)
    print(f"  Saved: {combined_file}")
    
    print(f"\nAnalysis complete! Check the '{output_dir}' directory for results.")
    
    # Print key insights
    print("\n" + "="*40)
    print("KEY INSIGHTS")
    print("="*40)
    
    # Find best performing configurations
    best_configs = []
    for provider, provider_results in results.items():
        for model, model_results in provider_results.items():
            for temp, temp_results in model_results.items():
                for strategy, strategy_results in temp_results.items():
                    if strategy_results:
                        metrics = calculate_metrics(strategy_results)
                        best_configs.append({
                            'provider': provider,
                            'model': model,
                            'temp': temp,
                            'strategy': strategy,
                            'syntax': metrics['syntax_percent'],
                            'pass': metrics['pass_percent']
                        })
    
    if best_configs:
        # Sort by pass rate
        best_configs.sort(key=lambda x: x['pass'], reverse=True)
        
        print("\nTop 5 configurations by Pass Rate:")
        for i, config in enumerate(best_configs[:5]):
            print(f"{i+1}. {config['model']} | {config['strategy']} | Temp {config['temp']}: "
                  f"Syntax {config['syntax']:.1f}%, Pass {config['pass']:.1f}%")
        
        # Temperature analysis
        temp_analysis = {0.1: [], 0.4: [], 0.7: []}
        for config in best_configs:
            temp_analysis[config['temp']].append(config['pass'])
        
        print("\nAverage Pass Rate by Temperature:")
        for temp in [0.1, 0.4, 0.7]:
            if temp_analysis[temp]:
                avg_pass = sum(temp_analysis[temp]) / len(temp_analysis[temp])
                print(f"  Temp {temp}: {avg_pass:.1f}% (based on {len(temp_analysis[temp])} configs)")

if __name__ == "__main__":
    main() 