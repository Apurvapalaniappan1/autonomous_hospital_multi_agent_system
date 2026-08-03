# Autonomous Hospital Multi-Agent System

[![Tests](https://github.com/Apurvapalaniappan1/autonomous_hospital_multi_agent_system/actions/workflows/tests.yml/badge.svg)](https://github.com/Apurvapalaniappan1/autonomous_hospital_multi_agent_system/actions/workflows/tests.yml)

A hospital simulation in which SPADE-BDI agents coordinate medicine delivery, emergency response, patient search, and cleaning tasks in a dynamic grid environment.

The project combines AgentSpeak reasoning, BFS navigation, local perception, priority-based task interruption, and inter-agent communication. It includes automated behavioural tests and multi-seed performance evaluation.

## Key Capabilities

### Nurse agent

- Delivers medicine at simulated 00:00 and 12:00 schedules
- Searches for a moving patient using one-cell local perception
- Uses BFS navigation while avoiding walls and other robots
- Prioritizes emergencies over routine medicine delivery
- Navigates to the hospital phone and calls staff
- Waits for instructions before resolving an emergency
- Resumes the interrupted task after emergency completion

### Cleaner agents

- Coordinate three autonomous cleaning robots
- Reserve distinct dirty tiles to reduce duplicated work
- Announce reservations to peers through AgentSpeak `.send`
- Collect up to two garbage loads before visiting the disposal station
- Avoid walls and robot collisions during navigation
- Continue cleaning dynamically generated dirty tiles

## Architecture

The implementation separates the simulation environment from BDI reasoning:

| Component | Responsibility |
|---|---|
| `hospital_env.py` | Grid state, BFS navigation, perception, actions, scheduling and collision checks |
| `nurse_agent.py` | Synchronizes nurse percepts and exposes environment actions to AgentSpeak |
| `nurse_logic.asl` | Selects nurse actions using beliefs, goals and priority-ordered plans |
| `cleaner_agent.py` | Synchronizes cleaner beliefs, reservations and peer identities |
| `cleaner_logic.asl` | Selects cleaning actions and communicates task claims |
| `main.py` | Starts and stops the live SPADE-BDI agents |
| `evaluation.py` | Runs repeatable experiments and produces evaluation figures |

The Python environment determines which actions are physically valid, while the AgentSpeak plans determine which valid action each agent should pursue.

## Hospital Environment

The simulation uses a 10 × 10 hospital grid containing internal walls, a medicine station, a patient, a combined phone and garbage-disposal station, and dynamically generated dirty tiles.

<p align="center">
  <img src="images/hospital_layout.png" alt="Hospital grid layout" width="560">
</p>

The agents receive only relevant local percepts rather than complete environment knowledge. In particular, the nurse must search until the patient is locally observed.

## Agent Behaviour

### Medicine-delivery lifecycle

1. A medicine dose becomes due at simulated 00:00 or 12:00.
2. The nurse navigates to the medicine station.
3. The nurse collects the medicine.
4. It searches for the patient using local perception.
5. It navigates to the observed patient position and delivers the dose.

<p align="center">
  <img src="images/medicine_delivery.png" alt="Nurse medicine delivery" width="720">
</p>

### Emergency lifecycle

1. A random emergency interrupts the nurse’s current goal.
2. The nurse stores the interrupted task.
3. It navigates to the phone and calls hospital staff.
4. It waits for the configured instruction period.
5. The emergency response time is recorded.
6. The nurse resumes its interrupted medicine or search task.

<p align="center">
  <img src="images/emergency_response.png" alt="Nurse emergency response" width="720">
</p>

### Cleaning coordination

Each cleaner reserves an available dirty tile before navigating toward it. Reservations are kept distinct in the shared environment and announced to peer agents using AgentSpeak messages such as `claimed_tile(305)`.

A cleaner can carry at most two garbage loads. Full cleaners prioritize returning to the disposal station, while partially loaded cleaners continue working when tasks remain.

## Evaluation

The cleaning comparison runs **300 simulation steps across 20 random seeds** for each team size. The plotted line is the mean cleanliness at each step, and the shaded region represents one population standard deviation.

| Configuration | Mean cleanliness |
|---|---:|
| 2 cleaner agents | 88.9% |
| 3 cleaner agents | 96.6% |
| Difference | +7.7 percentage points |

<p align="center">
  <img src="images/cleaner_comparison.png" alt="Two-cleaner and three-cleaner performance comparison" width="680">
</p>

For the deterministic three-cleaner emergency evaluation using seed 7, the recorded waiting times were **17, 6, 7 and 6 simulation steps**, with a mean of **9 steps**.

<p align="center">
  <img src="images/patient_waiting_time.png" alt="Emergency waiting-time evaluation" width="620">
</p>

Results can be regenerated with:

```bash
python evaluation.py
```

The demonstration figures can be regenerated from verified simulation scenarios with:

```bash
python generate_demo_images.py
```


## Automated Tests

The test suite verifies:

- AgentSpeak syntax for nurse and cleaner plans
- Medicine pickup and delivery
- Twice-daily medicine scheduling
- Emergency prioritization and resolution
- Waiting before emergency completion
- Resumption of interrupted nurse tasks
- Local patient perception
- Garbage collection
- Distinct cleaner reservations
- Wall and robot collision avoidance

Run all tests with:

```bash
python -m unittest discover -s tests -v
```

## Installation

Python 3.10 is recommended.

```bash
git clone https://github.com/Apurvapalaniappan1/autonomous_hospital_multi_agent_system.git
cd autonomous_hospital_multi_agent_system

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The dependency versions are pinned because SPADE-BDI 0.3.2 relies on APIs provided by the selected SPADE and Slixmpp releases.

## Running the Project

### Standalone environment

The environment can run without an XMPP account:

```bash
python hospital_env.py
```

### Live SPADE-BDI agents

Live execution requires a valid `movim.eu` XMPP account. Credentials are requested interactively and are not stored by the project.

```bash
python main.py --steps 300 --delay 0.5
```

Available options:

```bash
python main.py --help
```

Each agent connects using a distinct XMPP resource:

- `/nurse`
- `/cleaner1`
- `/cleaner2`
- `/cleaner3`

## Project Structure

```text
.
├── .github/
│   └── workflows/
│       └── tests.yml
├── cleaner_agent.py
├── cleaner_logic.asl
├── evaluation.py
├── generate_demo_images.py
├── hospital_env.py
├── images/
│   ├── cleaner_comparison.png
│   ├── emergency_response.png
│   ├── hospital_layout.png
│   ├── medicine_delivery.png
│   └── patient_waiting_time.png
├── main.py
├── nurse_agent.py
├── nurse_logic.asl
├── requirements.txt
└── tests/
        ├── test_agent_logic.py
        └── test_hospital_env.py
```

## Technologies


## Technologies

- Python
- SPADE
- SPADE-BDI
- AgentSpeak
- Slixmpp/XMPP
- BFS path planning
- Matplotlib
- `unittest`

## Scope

This is an educational multi-agent simulation intended to demonstrate BDI reasoning, autonomous coordination, navigation, and experimental evaluation. It is not designed for deployment in a real clinical environment.

## License

This project is available under the terms of the [MIT License](LICENSE).