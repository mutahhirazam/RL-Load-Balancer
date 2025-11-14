import time
import random
import threading
from enum import Enum
from collections import deque

class ServerStatus(Enum):
    HEALTHY = "healthy"
    SLOW = "slow"
    ERROR_PRONE = "error_prone"
    DOWN = "down"

class ServerMetrics:
    def __init__(self):
        self.response_time = 0.0
        self.error_rate = 0.0
        self.cpu_usage = 0.0
        self.memory_usage = 0.0
        self.active_connections = 0
        self.total_requests = 0
        self.successful_requests = 0
        self.failed_requests = 0
        self.response_time_history = deque(maxlen=100)

class Server:
    def __init__(self, server_id: str, capacity: int = 100, base_response_time: float = 0.1):
        self.server_id = server_id
        self.capacity = capacity
        self.base_response_time = base_response_time
        self.metrics = ServerMetrics()
        self.status = ServerStatus.HEALTHY
        self.lock = threading.Lock()
        
        # Error simulation parameters
        self.error_probability = 0.05
        self.slow_probability = 0.1
        
    def process_request(self, request_size: int = 1) -> dict:
        """Process a request and return response metrics"""
        with self.lock:
            # Simulate server load effects
            load_factor = self.metrics.active_connections / max(1, self.capacity)
            
            # Determine if this request will be slow
            is_slow = random.random() < self.slow_probability * (1 + load_factor)
            
            # Determine if this request will error
            will_error = random.random() < self.error_probability * (1 + load_factor)
            
            # Calculate response time
            if will_error:
                response_time = self.base_response_time * 10
            elif is_slow:
                response_time = self.base_response_time * (3 + 2 * load_factor)
            else:
                response_time = self.base_response_time * (1 + load_factor)
            
            # Update metrics
            self.metrics.active_connections += 1
            self.metrics.total_requests += 1
            self.metrics.response_time_history.append(response_time)
            
            if will_error:
                self.metrics.failed_requests += 1
                self.metrics.error_rate = self.metrics.failed_requests / self.metrics.total_requests
                response = {
                    "success": False,
                    "response_time": response_time,
                    "error": "Internal Server Error",
                    "server_id": self.server_id
                }
            else:
                self.metrics.successful_requests += 1
                self.metrics.error_rate = self.metrics.failed_requests / self.metrics.total_requests
                response = {
                    "success": True,
                    "response_time": response_time,
                    "data": f"Response from {self.server_id}",
                    "server_id": self.server_id
                }
            
            # Update average response time
            if self.metrics.response_time_history:
                self.metrics.response_time = sum(self.metrics.response_time_history) / len(self.metrics.response_time_history)
            
            self.metrics.active_connections -= 1
            
            return response
    
    def get_health_score(self) -> float:
        """Calculate a health score between 0-1"""
        error_penalty = self.metrics.error_rate * 2
        load_penalty = (self.metrics.active_connections / max(1, self.capacity)) * 0.5
        response_penalty = min(self.metrics.response_time / 2.0, 1.0) * 0.3
        
        health_score = max(0, 1 - error_penalty - load_penalty - response_penalty)
        return health_score
    
    def update_status(self):
        """Update server status based on current metrics"""
        health_score = self.get_health_score()
        
        if health_score > 0.8:
            self.status = ServerStatus.HEALTHY
        elif health_score > 0.5:
            self.status = ServerStatus.SLOW
        elif health_score > 0.2:
            self.status = ServerStatus.ERROR_PRONE
        else:
            self.status = ServerStatus.DOWN
    
    def reset_metrics(self):
        """Reset metrics for new evaluation period"""
        self.metrics = ServerMetrics()