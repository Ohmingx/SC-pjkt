# Smart Traffic Signal Control - Dual Intersection Corridor

This project demonstrates a dynamic, **Fuzzy Logic Integrated Traffic Signal Controller** using SUMO (Simulation of Urban Mobility) and Python. It manages a dual-intersection arterial corridor handling complex traffic flows.

## Features
- **Intelligent Phase Extension:** Replaces static signal timers with Scikit-Fuzzy logic.
- **Dual Corridor Architecture:** Simulates complex arterial flows and cross-traffic spillback across two intersections spaced 250 meters apart.
- **Data Driven:** Analyzes waiting times and queue build-ups, generating visual graphics mapping the analytical metrics of the fuzzy controllers against static ones.

## Prerequisites
- Python 3.10+
- [Eclipse SUMO](https://eclipse.dev/sumo/) installed with `SUMO_HOME` set in environment variables.

## Setup Instructions

1. **Clone the Repository**
   ```bash
   git clone <repository-url>
   cd SC-pjkt
   ```

2. **Set up the Virtual Environment**
   ```bash
   python -m venv venv
   
   # Activate on Windows:
   .\venv\Scripts\activate
   
   # Activate on MacOS/Linux:
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Running the Simulation

Execute the following command to initiate the simulation evaluation:
```bash
python main.py
```

The script will run the identical network configuration across two passes:
- **Pass 1:** Runs using standard static timing lengths.
- **Pass 2:** Calculates variable green light extensions utilizing the Fuzzy Inference algorithm based on real-time TraCI data collection.

At the end of execution, `waiting_time_comparison.png` and `queue_length_comparison.png` will be exported into the directory!

### Watching the Graphical Simulation (SUMO-GUI)
To visually watch traffic flow and lights shift organically, simply alter the `gui` parameter located in the `main.py` execution block:

```python
static_logger = run_simulation(mode="static", gui=True)
fuzzy_logger = run_simulation(mode="fuzzy", gui=True)
```

> **Tip to Slow Down Simulation View:** Inside the SUMO Graphical Interface window, locate the **"Delay (ms)"** slider positioned at the top-center toolbar. Drag it rightward (e.g. 50ms to 200ms) to throttle the frame speed and watch the vehicles comfortably!
