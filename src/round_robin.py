import time
import random
from abc import ABC, abstractmethod

class BaseLoadBalancer(ABC):
    def __init__(self, servers: list, name: str = "BaseBalancer"):
        self.servers = servers
        self.name = name
        self.total_requests = 0
        self.successful_requests = 0
        self.metrics_history = []
        
    @abstractmethod
    def select_server(self):
        """Select a server to handle the request"""
        pass
    
    def process_request(self, request_size: int = 1) -> dict:
        """Process a request through the selected server"""
        server = self.select_server()
        self.total_requests += 1
        
        response = server.process_request(request_size)
        
        if response["success"]:
            self.successful_requests += 1
        
        # Record metrics
        self.record_metrics(response)
        
        return response
    
    def record_metrics(self, response: dict):
        """Record performance metrics"""
        metrics = {
            "timestamp": time.time(),
            "server_id": response["server_id"],
            "response_time": response["response_time"],
            "success": response["success"],
            "balancer": self.name
        }
        self.metrics_history.append(metrics)
    
    def get_error_rate(self) -> float:
        """Calculate current error rate"""
        if self.total_requests == 0:
            return 0.0
        return 1 - (self.successful_requests / self.total_requests)
    
    def get_average_response_time(self) -> float:
        """Calculate average response time"""
        if not self.metrics_history:
            return 0.0
        return sum(m["response_time"] for m in self.metrics_history) / len(self.metrics_history)
    
    def reset_metrics(self):
        """Reset metrics for new evaluation"""
        self.total_requests = 0
        self.successful_requests = 0
        self.metrics_history = []
        for server in self.servers:
            server.reset_metrics()

class RoundRobinBalancer(BaseLoadBalancer):
    def __init__(self, servers: list):
        super().__init__(servers, "RoundRobin")
        self.current_index = 0
    
    def select_server(self):
        """Select next server in rotation"""
        if not self.servers:
            raise ValueError("No servers available")
        
        server = self.servers[self.current_index]
        self.current_index = (self.current_index + 1) % len(self.servers)
        return server