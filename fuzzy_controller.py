import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

class TrafficFuzzyController:
    def __init__(self):
        # Antecedents (Inputs)
        # Queue length in number of vehicles (0 to 50)
        self.queue_length = ctrl.Antecedent(np.arange(0, 51, 1), 'queue_length')
        # Waiting time in seconds (0 to 300)
        self.waiting_time = ctrl.Antecedent(np.arange(0, 301, 1), 'waiting_time')
        
        # Consequent (Output)
        # Extension of green time in seconds (10 to 60)
        self.green_duration = ctrl.Consequent(np.arange(10, 61, 1), 'green_duration')

        # Auto-membership function population
        self.queue_length.automf(3, names=['Low', 'Medium', 'High'])
        self.waiting_time.automf(3, names=['Short', 'Medium', 'Long'])
        self.green_duration.automf(3, names=['Short', 'Medium', 'Long'])

        # Complex Rules based on common sense traffic priorities
        rule1 = ctrl.Rule(self.queue_length['Low'] & self.waiting_time['Short'], self.green_duration['Short'])
        rule2 = ctrl.Rule(self.queue_length['Low'] & self.waiting_time['Medium'], self.green_duration['Short'])
        rule3 = ctrl.Rule(self.queue_length['Low'] & self.waiting_time['Long'], self.green_duration['Medium'])
        
        rule4 = ctrl.Rule(self.queue_length['Medium'] & self.waiting_time['Short'], self.green_duration['Short'])
        rule5 = ctrl.Rule(self.queue_length['Medium'] & self.waiting_time['Medium'], self.green_duration['Medium'])
        rule6 = ctrl.Rule(self.queue_length['Medium'] & self.waiting_time['Long'], self.green_duration['Long'])
        
        rule7 = ctrl.Rule(self.queue_length['High'] & self.waiting_time['Short'], self.green_duration['Medium'])
        rule8 = ctrl.Rule(self.queue_length['High'] & self.waiting_time['Medium'], self.green_duration['Long'])
        rule9 = ctrl.Rule(self.queue_length['High'] & self.waiting_time['Long'], self.green_duration['Long'])

        # Control System
        self.traffic_ctrl = ctrl.ControlSystem([rule1, rule2, rule3, rule4, rule5, rule6, rule7, rule8, rule9])
        self.traffic_sim = ctrl.ControlSystemSimulation(self.traffic_ctrl)

    def compute_green_time(self, current_queue, current_wait):
        # Clip inputs to range bounds
        q = max(0, min(current_queue, 50))
        w = max(0, min(current_wait, 300))
        
        self.traffic_sim.input['queue_length'] = q
        self.traffic_sim.input['waiting_time'] = w
        
        # Compute the result
        self.traffic_sim.compute()
        
        # Round the output to nearest integer second
        return int(np.round(self.traffic_sim.output['green_duration']))

if __name__ == "__main__":
    controller = TrafficFuzzyController()
    print("Test High Demand (Q=40, W=200):", controller.compute_green_time(40, 200), "seconds")
    print("Test Low Demand (Q=2, W=10):", controller.compute_green_time(2, 10), "seconds")
    print("Test Medium Demand (Q=20, W=100):", controller.compute_green_time(20, 100), "seconds")
