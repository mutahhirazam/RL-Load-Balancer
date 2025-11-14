import time
import random
import json
import os

# Import from same directory
from .server import Server
from .round_robin import RoundRobinBalancer
from .weighted_round_robin import WeightedRoundRobinBalancer
from .rl_balancer import RLLoadBalancer

class Experiment:
    def __init__(self):
        self.results = []
    
    def create_servers(self) -> list:
        """Create server instances with different characteristics"""
        servers = [
            Server("server_0", capacity=50, base_response_time=0.1),
            Server("server_1", capacity=75, base_response_time=0.15),
            Server("server_2", capacity=100, base_response_time=0.08),
            Server("server_3", capacity=60, base_response_time=0.2),
        ]
        
        # Set different error probabilities
        servers[0].error_probability = 0.02
        servers[1].error_probability = 0.05
        servers[2].error_probability = 0.01
        servers[3].error_probability = 0.08
        
        # Set different slow response probabilities
        servers[0].slow_probability = 0.05
        servers[1].slow_probability = 0.10
        servers[2].slow_probability = 0.03
        servers[3].slow_probability = 0.15
        
        return servers
    
    def run_balancer_test(self, balancer, num_requests: int = 1000) -> dict:
        """Run test for a specific load balancer"""
        print(f"Testing {balancer.name}...")
        
        start_time = time.time()
        
        for i in range(num_requests):
            request_size = random.randint(1, 5)
            balancer.process_request(request_size)
            
            # Print progress every 10000 requests
            if (i + 1) % 10000 == 0:
                current_error_rate = balancer.get_error_rate()
                print(f"  Request {i + 1}/{num_requests}, Current Error Rate: {current_error_rate:.4f}")
        
        end_time = time.time()
        
        # Calculate metrics
        experiment_time = end_time - start_time
        error_rate = balancer.get_error_rate()
        avg_response_time = balancer.get_average_response_time()
        throughput = num_requests / max(experiment_time, 0.001)
        
        result = {
            'balancer': balancer.name,
            'error_rate': error_rate,
            'avg_response_time': avg_response_time,
            'throughput': throughput,
            'total_requests': num_requests,
            'experiment_time': experiment_time
        }
        
        # Add server-specific metrics
        for server in balancer.servers:
            result[f"{server.server_id}_error_rate"] = server.metrics.error_rate
            result[f"{server.server_id}_health_score"] = server.get_health_score()
        
        print(f"  Completed: Error Rate = {error_rate:.4f}, Response Time = {avg_response_time:.4f}s")
        
        return result
    
    def run_comparison(self, num_requests: int = 1000) -> list:
        """Run comparison of all load balancing algorithms"""
        print("Starting Load Balancer Comparison Experiment")
        print("=" * 50)
        
        # Create fresh servers for each balancer
        base_servers = self.create_servers()
        
        # Initialize load balancers
        balancers = [
            RoundRobinBalancer([Server(s.server_id, s.capacity, s.base_response_time) for s in base_servers]),
            WeightedRoundRobinBalancer([Server(s.server_id, s.capacity, s.base_response_time) for s in base_servers]),
            RLLoadBalancer([Server(s.server_id, s.capacity, s.base_response_time) for s in base_servers])
        ]
        
        # Copy error probabilities
        for balancer in balancers:
            for i, server in enumerate(balancer.servers):
                server.error_probability = base_servers[i].error_probability
                server.slow_probability = base_servers[i].slow_probability
        
        # Run tests for each balancer
        all_results = []
        for balancer in balancers:
            result = self.run_balancer_test(balancer, num_requests)
            all_results.append(result)
            
            # Add Q-table summary for RL balancer
            if hasattr(balancer, 'get_q_table_summary'):
                result['q_table_summary'] = balancer.get_q_table_summary()
        
        self.results = all_results
        return all_results
    
    def print_results(self):
        """Print formatted results"""
        if not self.results:
            print("No results to display. Run experiment first.")
            return
        
        print("\n" + "="*70)
        print("LOAD BALANCER COMPARISON RESULTS")
        print("="*70)
        
        # Find best performer for each metric
        best_error = min(self.results, key=lambda x: x['error_rate'])
        best_response = min(self.results, key=lambda x: x['avg_response_time'])
        best_throughput = max(self.results, key=lambda x: x['throughput'])
        
        # Print table header
        print(f"\n{'Algorithm':<20} {'Error Rate':<12} {'Response Time':<15} {'Throughput':<12} {'Total Requests':<15}")
        print("-" * 70)
        
        # Print results for each algorithm
        for result in self.results:
            print(f"{result['balancer']:<20} {result['error_rate']:<12.4f} "
                  f"{result['avg_response_time']:<15.4f} {result['throughput']:<12.2f} "
                  f"{result['total_requests']:<15}")
        
        # Print best performers
        print("\n" + "="*70)
        print("BEST PERFORMERS:")
        print(f"Lowest Error Rate: {best_error['balancer']} ({best_error['error_rate']:.4f})")
        print(f"Fastest Response: {best_response['balancer']} ({best_response['avg_response_time']:.4f}s)")
        print(f"Highest Throughput: {best_throughput['balancer']} ({best_throughput['throughput']:.2f} req/s)")
    
    def save_results(self, filename: str = "results/experiment_results.json"):
        """Save results to JSON file"""
        os.makedirs('results', exist_ok=True)
        
        with open(filename, 'w') as f:
            json.dump(self.results, f, indent=2)
        
        print(f"\nResults saved to {filename}")