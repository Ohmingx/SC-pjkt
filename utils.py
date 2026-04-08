import pandas as pd
import matplotlib.pyplot as plt
import os

class MetricsLogger:
    def __init__(self):
        self.data_static = []
        self.data_fuzzy = []
        
    def log_step(self, step_time, queue_length, waiting_time, mode="static"):
        record = {
            "time": step_time,
            "queue_length": queue_length,
            "waiting_time": waiting_time
        }
        if mode == "static":
            self.data_static.append(record)
        else:
            self.data_fuzzy.append(record)
            
    def generate_plots(self, output_dir="."):
        df_static = pd.DataFrame(self.data_static)
        df_fuzzy = pd.DataFrame(self.data_fuzzy)
        
        print(f"Generating plots... Total steps static: {len(df_static)}, fuzzy: {len(df_fuzzy)}")
        if df_static.empty and df_fuzzy.empty:
            print("No data collected!")
            return

        # Smoothen data for better visualization
        if len(df_static) > 10:
            df_static['waiting_time_ma'] = df_static['waiting_time'].rolling(window=10).mean()
            df_fuzzy['waiting_time_ma'] = df_fuzzy['waiting_time'].rolling(window=10).mean()
        else:
            df_static['waiting_time_ma'] = df_static['waiting_time']
            df_fuzzy['waiting_time_ma'] = df_fuzzy['waiting_time']

        # Plot 1: Average Waiting Time over time
        plt.figure(figsize=(10, 6))
        plt.plot(df_static['time'], df_static['waiting_time_ma'], label='Static System', color='red', alpha=0.8, linewidth=2)
        plt.plot(df_fuzzy['time'], df_fuzzy['waiting_time_ma'], label='Fuzzy System', color='green', alpha=0.8, linewidth=2)
        plt.title("Average Intersection Waiting Time")
        plt.xlabel("Simulation Step (s)")
        plt.ylabel("Waiting Time (s) [Moving Avg]")
        plt.legend()
        plt.grid(True)
        plt.savefig(os.path.join(output_dir, "waiting_time_comparison.png"))
        plt.close()
        
        if len(df_static) > 10:
            df_static['queue_length_ma'] = df_static['queue_length'].rolling(window=10).mean()
            df_fuzzy['queue_length_ma'] = df_fuzzy['queue_length'].rolling(window=10).mean()
        else:
            df_static['queue_length_ma'] = df_static['queue_length']
            df_fuzzy['queue_length_ma'] = df_fuzzy['queue_length']

        # Plot 2: Total Queue Length over time
        plt.figure(figsize=(10, 6))
        plt.plot(df_static['time'], df_static['queue_length_ma'], label='Static System', color='orange', alpha=0.8, linewidth=2)
        plt.plot(df_fuzzy['time'], df_fuzzy['queue_length_ma'], label='Fuzzy System', color='blue', alpha=0.8, linewidth=2)
        plt.title("Total Queue Length at Intersection")
        plt.xlabel("Simulation Step (s)")
        plt.ylabel("Vehicles in Queue [Moving Avg]")
        plt.legend()
        plt.grid(True)
        plt.savefig(os.path.join(output_dir, "queue_length_comparison.png"))
        plt.close()

        print(f"Plots successfully saved to {os.path.abspath(output_dir)}")
