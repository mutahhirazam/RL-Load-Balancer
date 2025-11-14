from .round_robin import BaseLoadBalancer
import random

class WeightedRoundRobinBalancer(BaseLoadBalancer):
    def __init__(self, servers: list):
        super().__init__(servers, "WeightedRoundRobin")
        self.current_index = 0
        self.weights = [1.0] * len(servers)
    
    def update_weights(self):
        """Update weights based on server health scores"""
        self.weights = [server.get_health_score() for server in self.servers]
        
        # Normalize weights to avoid zero sum
        total_weight = sum(self.weights)
        if total_weight == 0:
            self.weights = [1.0] * len(self.servers)
        else:
            self.weights = [w / total_weight for w in self.weights]
    
    def select_server(self):
        """Select server using weighted round-robin"""
        if not self.servers:
            raise ValueError("No servers available")
        
        # Update weights based on current health
        self.update_weights()
        
        # Weighted selection
        total = sum(self.weights)
        rand = random.uniform(0, total)
        cumulative = 0
        
        for i, weight in enumerate(self.weights):
            cumulative += weight
            if cumulative >= rand:
                return self.servers[i]
        
        return self.servers[-1]