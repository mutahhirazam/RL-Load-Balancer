# run_100_times.py
import subprocess
import json
import os
from collections import Counter
import time

def run_experiment_multiple_times(num_runs=100):
    results_dir = "batch_results_100"
    os.makedirs(results_dir, exist_ok=True)
    
    winners = {
        'lowest_error': [],
        'fastest_response': [], 
        'highest_throughput': []
    }
    
    print(f"Running experiment {num_runs} times...")
    
    for i in range(num_runs):
        print(f"Run {i+1}/{num_runs}")
        
        try:
            # Run the original script
            result = subprocess.run(
                ['python', 'run_experiment.py'], 
                capture_output=True, 
                text=True, 
                timeout=300  # 5 minute timeout
            )
            
            # Parse output to find best performers (you'll need to adapt this)
            output = result.stdout
            
            # Extract best performers from output
            # This depends on your exact output format
            for line in output.split('\n'):
                if 'Lowest Error Rate:' in line:
                    algo = line.split(':')[1].strip().split('(')[0].strip()
                    winners['lowest_error'].append(algo)
                elif 'Fastest Response:' in line:
                    algo = line.split(':')[1].strip().split('(')[0].strip()  
                    winners['fastest_response'].append(algo)
                elif 'Highest Throughput:' in line:
                    algo = line.split(':')[1].strip().split('(')[0].strip()
                    winners['highest_throughput'].append(algo)
            
            print(f"  ✓ Completed")
            
        except Exception as e:
            print(f"  ✗ Failed: {e}")
            continue
        
        time.sleep(1)  # Brief pause between runs
    
    # Save and analyze results
    with open(f"{results_dir}/winners_analysis.json", 'w') as f:
        json.dump(winners, f, indent=2)
    
    # Print summary
    print("\n" + "="*50)
    print("FINAL RESULTS AFTER 100 RUNS")
    print("="*50)
    
    for category, algorithms in winners.items():
        counter = Counter(algorithms)
        total = len(algorithms)
        
        print(f"\n{category.replace('_', ' ').title()}:")
        for algo, count in counter.most_common():
            percentage = (count / total) * 100
            print(f"  {algo}: {count} wins ({percentage:.1f}%)")

if __name__ == "__main__":
    run_experiment_multiple_times(100)