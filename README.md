# Autonomous Hospital Multi-Agent System

A multi-agent hospital simulation developed in Python using the SPADE-BDI framework. The system models autonomous nurse and cleaning robots operating within a hospital environment, demonstrating goal-directed decision making, path planning, emergency response, and collaborative cleaning.

---

## Overview

This project simulates a hospital environment where autonomous agents perform routine healthcare and maintenance tasks while reacting to dynamic events.

The system includes:

- Autonomous nurse robot for medicine delivery and emergency handling
- Multiple cleaning robots for hospital cleanliness maintenance
- Grid-based hospital environment with static obstacles
- BFS path planning for navigation
- Dynamic emergency generation
- Performance evaluation of different cleaning robot configurations

---

## Features

- SPADE-BDI based multi-agent architecture
- Autonomous nurse decision making
- Medicine pickup and delivery
- Emergency response using hospital phone station
- Multiple autonomous cleaning robots
- Garbage collection and disposal
- BFS path planning
- Collision avoidance
- Dynamic patient movement
- Environment visualization
- Performance evaluation metrics

---

## Project Structure

```text
autonomous_hospital_multi_agent_system/
│
├── hospital_env.py
├── main.py
├── nurse_agent.py
├── cleaner_agent.py
├── nurse_logic.asl
├── cleaner_logic.asl
├── evaluation.py
├── requirements.txt
├── LICENSE
├── README.md
│
└── images/
    ├── hospital_layout.png
    ├── initial_hospital_environment.png
    ├── simulation_running.png
    ├── medicine_delivery.png
    ├── emergency_response.png
    ├── patient_waiting_time.png
    └── cleaner_comparison.png
```

---

## Hospital Layout

The hospital consists of a 10×10 grid environment containing:

- Medicine station
- Patient room
- Phone / trash station
- Internal walls
- Nurse robot
- Three cleaning robots
- Randomly generated garbage

<p align="center">
<img src="images/hospital_layout.png" width="550">
</p>

---

## Initial Simulation Environment

ASCII visualization of the initial hospital environment before agent execution.

<p align="center">
<img src="images/initial_hospital_environment.png" width="650">
</p>

---

## Simulation Execution

The SPADE-BDI agents execute autonomous behaviors based on their beliefs and goals.

<p align="center">
<img src="images/simulation_running.png" width="750">
</p>

---

## Medicine Delivery

The nurse autonomously:

1. Navigates to the medicine station
2. Collects medicine
3. Plans a path to the patient
4. Delivers the medicine

<p align="center">
<img src="images/medicine_delivery.png" width="750">
</p>

---

## Emergency Response

Random emergency events interrupt normal operation.

The nurse:

- Detects emergency events
- Navigates to the hospital phone
- Calls staff
- Records patient waiting time

<p align="center">
<img src="images/emergency_response.png" width="750">
</p>

---

## Evaluation

### Patient Waiting Time

The system records the response time required to resolve emergency events.

<p align="center">
<img src="images/patient_waiting_time.png" width="550">
</p>

---

### Cleaning Robot Comparison

Performance comparison between simulations using two and three cleaning robots.

<p align="center">
<img src="images/cleaner_comparison.png" width="600">
</p>

---

## Technologies

- Python
- SPADE
- SPADE-BDI
- AgentSpeak (.asl)
- BFS Path Planning
- Matplotlib

---

## Running the Project

Install the required packages:

```bash
pip install -r requirements.txt
```

Run the standalone hospital simulation:

```bash
python hospital_env.py
```

Run the SPADE-BDI multi-agent system:

```bash
python main.py
```

Generate the evaluation plots:

```bash
python evaluation.py
```

---

## Learning Outcomes

This project demonstrates practical implementation of:

- Multi-agent systems
- BDI agent architecture
- Autonomous task allocation
- Path planning
- Agent communication
- Reactive decision making
- Environment simulation
- Performance evaluation
