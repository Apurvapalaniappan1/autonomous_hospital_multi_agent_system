import io
from contextlib import redirect_stdout
from pathlib import Path
from statistics import fmean, pstdev

import matplotlib.pyplot as plt

from hospital_env import HospitalEnv


OUTPUT_DIR = Path("images")
DEFAULT_STEPS = 300
DEFAULT_SEEDS = range(20)


def run_simulation(num_cleaners: int, steps: int = DEFAULT_STEPS, seed: int = 7):
    env = HospitalEnv(num_cleaners=num_cleaners, seed=seed)
    cleanliness_history = []

    # Evaluation should report results without simulation debug messages.
    with redirect_stdout(io.StringIO()):
        for _ in range(steps):
            env.step_environment(garbage_interval=5)
            env.nurse_step()

            for cleaner_name in env.cleaner_positions:
                env.cleaner_step(cleaner_name)

            cleanliness_history.append(env.cleanliness_level())

    return cleanliness_history, env.patient_waiting_times


def aggregate_cleanliness(num_cleaners: int, seeds=DEFAULT_SEEDS):
    histories = [
        run_simulation(num_cleaners=num_cleaners, seed=seed)[0]
        for seed in seeds
    ]

    mean_history = [
        fmean(history[step] for history in histories)
        for step in range(DEFAULT_STEPS)
    ]
    deviation_history = [
        pstdev(history[step] for history in histories)
        for step in range(DEFAULT_STEPS)
    ]

    overall_mean = fmean(fmean(history) for history in histories)

    return mean_history, deviation_history, overall_mean


def plot_cleanliness_comparison():
    OUTPUT_DIR.mkdir(exist_ok=True)

    results = {}

    plt.figure(figsize=(9, 5))

    for num_cleaners, color in ((2, "tab:blue"), (3, "tab:orange")):
        mean_history, deviation_history, overall_mean = aggregate_cleanliness(
            num_cleaners
        )

        lower = [
            max(0.0, mean - deviation)
            for mean, deviation in zip(mean_history, deviation_history)
        ]
        upper = [
            min(1.0, mean + deviation)
            for mean, deviation in zip(mean_history, deviation_history)
        ]

        label = f"{num_cleaners} cleaners (mean: {overall_mean:.1%})"
        plt.plot(mean_history, label=label, color=color)
        plt.fill_between(
            range(DEFAULT_STEPS),
            lower,
            upper,
            color=color,
            alpha=0.15,
        )

        results[num_cleaners] = overall_mean

    plt.xlabel("Simulation step")
    plt.ylabel("Cleanliness level")
    plt.title("Cleaning Performance Across 20 Random Seeds")
    plt.ylim(0.7, 1.01)
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "cleaner_comparison.png", dpi=180)
    plt.close()

    return results


def plot_patient_waiting_time():
    OUTPUT_DIR.mkdir(exist_ok=True)

    _, waiting_times = run_simulation(num_cleaners=3, seed=7)

    plt.figure(figsize=(8, 4.5))
    event_numbers = range(1, len(waiting_times) + 1)
    plt.bar(event_numbers, waiting_times, color="tab:red")
    plt.xlabel("Emergency event")
    plt.ylabel("Waiting time (simulation steps)")
    plt.title("Nurse Emergency-Response Time")
    plt.xticks(list(event_numbers))
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "patient_waiting_time.png", dpi=180)
    plt.close()

    return waiting_times


if __name__ == "__main__":
    cleanliness_results = plot_cleanliness_comparison()
    waiting_times = plot_patient_waiting_time()

    print("Evaluation complete")
    print(f"2-cleaner mean cleanliness: {cleanliness_results[2]:.1%}")
    print(f"3-cleaner mean cleanliness: {cleanliness_results[3]:.1%}")
    print(f"Emergency waiting times: {waiting_times}")
    print("Figures saved in images/")
