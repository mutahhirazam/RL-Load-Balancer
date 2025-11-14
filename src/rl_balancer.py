from .round_robin import BaseLoadBalancer
import random

class RLLoadBalancer(BaseLoadBalancer):
    def __init__(self, servers: list, learning_rate: float = 0.1,
                 discount_factor: float = 0.95, exploration_rate: float = 0.2):
        super().__init__(servers, "RLBalancer")
        
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.exploration_rate = exploration_rate
        self.action_size = len(servers)
        
        # Simple Q-table using dictionary
        self.q_table = {}
        
        # State tracking
        self.last_state = None
        self.last_action = None
        
    def get_state(self) -> int:
        """Get current state based on system metrics"""
        if not self.servers:
            return 0
            
        # Calculate average error rate across all servers
        total_error_rate = sum(server.metrics.error_rate for server in self.servers)
        avg_error_rate = total_error_rate / len(self.servers)
        
        # Discretize error rate into 4 states
        if avg_error_rate < 0.1:
            return 0
        elif avg_error_rate < 0.3:
            return 1
        elif avg_error_rate < 0.6:
            return 2
        else:
            return 3
    
    def calculate_reward(self, response: dict) -> float:
        """Calculate reward based on response quality"""
        if response["success"]:
            # Reward for success, penalize slow responses
            reward = 1.0 - min(response["response_time"] / 2.0, 1.0)
            
            # Bonus for fast responses
            if response["response_time"] < 0.5:
                reward += 0.5
        else:
            # Heavy penalty for errors
            reward = -2.0
        
        return reward
    
    def select_server(self):
        """Select server using epsilon-greedy Q-learning policy"""
        current_state = self.get_state()
        self.last_state = current_state
        
        # Initialize Q-values for this state if not exists
        if current_state not in self.q_table:
            self.q_table[current_state] = [0.0] * self.action_size
        
        # Epsilon-greedy action selection
        if random.random() < self.exploration_rate:
            # Exploration: random action
            action = random.randint(0, self.action_size - 1)
        else:
            # Exploitation: best action from Q-table
            q_values = self.q_table[current_state]
            max_q = max(q_values)
            best_actions = [i for i, q in enumerate(q_values) if abs(q - max_q) < 1e-6]
            action = random.choice(best_actions)
        
        self.last_action = action
        return self.servers[action]
    
    def update_q_value(self, response: dict):
        """Update Q-table based on observed reward"""
        if self.last_state is None or self.last_action is None:
            return
            
        reward = self.calculate_reward(response)
        next_state = self.get_state()
        
        # Initialize Q-values for states if not exists
        if self.last_state not in self.q_table:
            self.q_table[self.last_state] = [0.0] * self.action_size
        if next_state not in self.q_table:
            self.q_table[next_state] = [0.0] * self.action_size
        
        # Q-learning update
        current_q = self.q_table[self.last_state][self.last_action]
        max_next_q = max(self.q_table[next_state])
        
        new_q = current_q + self.learning_rate * (
            reward + self.discount_factor * max_next_q - current_q
        )
        
        self.q_table[self.last_state][self.last_action] = new_q
        
        # Adaptive exploration
        self.exploration_rate = max(0.01, self.exploration_rate * 0.999)
    
    def process_request(self, request_size: int = 1) -> dict:
        """Process request with Q-learning updates"""
        server = self.select_server()
        self.total_requests += 1
        
        response = server.process_request(request_size)
        
        if response["success"]:
            self.successful_requests += 1
        
        # Update Q-learning
        self.update_q_value(response)
        
        # Record metrics
        self.record_metrics(response)
        
        return response
    
    def get_q_table_summary(self) -> dict:
        """Get summary of Q-table for analysis"""
        summary = {}
        for state, q_values in self.q_table.items():
            summary[state] = {
                'max_q': max(q_values) if q_values else 0,
                'min_q': min(q_values) if q_values else 0,
                'best_action': q_values.index(max(q_values)) if q_values else -1
            }
        return summary