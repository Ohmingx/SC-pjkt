import os
import sys
import traci
from sumolib import checkBinary
from fuzzy_controller import TrafficFuzzyController
from utils import MetricsLogger

def get_intersection_metrics(tls_id="C"):
    total_queue = 0
    max_wait = 0
    # get all incoming lanes to the intersection
    lanes = traci.trafficlight.getControlledLanes(tls_id)
    # remove duplicates since some lanes may be controlled by multiple links
    lanes = list(set(lanes))
    for lane in lanes:
        q = traci.lane.getLastStepHaltingNumber(lane)
        w = traci.lane.getWaitingTime(lane) 
        total_queue += q
        max_wait = max(max_wait, w)
    return total_queue, max_wait

def run_simulation(mode="static", gui=False):
    # Depending on GUI flag, use sumo or sumo-gui
    binary = 'sumo-gui' if gui else 'sumo'
    try:
        sumoBinary = checkBinary(binary)
    except:
        print(f"Warning: {binary} not found. Falling back to sumo.")
        sumoBinary = checkBinary('sumo')
        
    # Added "--start" to automatically play the simulation when GUI opens, and "--delay 200" to slow it down by 200ms per step
    traci.start([sumoBinary, "-c", "sumo_config/simulation.sumocfg", "--no-step-log", "true", "--start", "true", "--delay", "200"])
    
    tls_ids = ["C1", "C2"]
    
    fuzzy_ctrl = TrafficFuzzyController() if mode == "fuzzy" else None
    logger = MetricsLogger()
    
    step = 0
    last_phase = {tls: -1 for tls in tls_ids}
    
    while traci.simulation.getMinExpectedNumber() > 0 and step < 2000:
        try:
            traci.simulationStep()
        except traci.exceptions.FatalTraCIError:
            print(f"Simulation {mode} was closed early.")
            break
            
        # Aggregated metrics for graphs
        total_queue = 0
        max_waiting = 0
        
        for tls_id in tls_ids:
            q, w = get_intersection_metrics(tls_id)
            total_queue += q
            max_waiting = max(max_waiting, w)
            
            try:
                current_phase = traci.trafficlight.getPhase(tls_id)
            except traci.exceptions.TraCIException:
                print(f"Error: TLS {tls_id} not found.")
                continue
                
            # At the start of a new phase, if we are using fuzzy logic, update duration
            if current_phase != last_phase[tls_id]:
                state = traci.trafficlight.getRedYellowGreenState(tls_id)
                # Adjust green phases only
                if mode == "fuzzy" and ("G" in state or "g" in state):
                    green_time = fuzzy_ctrl.compute_green_time(q, w)
                    traci.trafficlight.setPhaseDuration(tls_id, green_time)
                last_phase[tls_id] = current_phase
                
        logger.log_step(step, total_queue, max_waiting, mode=mode)
        step += 1
        
    traci.close()
    return logger

def main():
    print("--- Starting Traffic Signal Control Evaluation ---")
    
    print("\n[1/2] Running Static Signal Simulation...")
    static_logger = run_simulation(mode="static", gui=True)
    
    print("\n[2/2] Running Fuzzy Logic Signal Simulation...")
    fuzzy_logger = run_simulation(mode="fuzzy", gui=True)
    
    print("\nGenerating Comparison Metrics...")
    # Merge the fuzzy results into the static logger object to generate combined plots
    static_logger.data_fuzzy = fuzzy_logger.data_fuzzy
    static_logger.generate_plots(output_dir=".")
    
    print("\nDone! Check waiting_time_comparison.png and queue_length_comparison.png.")

if __name__ == "__main__":
    main()
