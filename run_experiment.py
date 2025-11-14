#!/usr/bin/env python3

import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(__file__))

from src.experiment import Experiment

def main():
    print("Running Load Balancer Experiment...")
    print("=" * 50)
    
    experiment = Experiment()
    results = experiment.run_comparison(num_requests=100000)
    experiment.print_results()
    experiment.save_results()
    
    print("\nExperiment completed successfully!")

if __name__ == "__main__":
    main()