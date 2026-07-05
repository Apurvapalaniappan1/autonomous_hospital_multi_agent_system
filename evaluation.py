from hospital_env import HospitalEnv
import matplotlib.pyplot as plt


def run_simulation(num_cleaners: int, steps: int = 300, seed: int = 7):
    env = HospitalEnv(num_cleaners=num_cleaners, seed=seed)

    for _ in range(steps):
        env.step_environment(garbage_interval=5)
        env.nurse_step()

        for cleaner_name in list(env.cleaner_positions.keys()):
            env.cleaner_step(cleaner_name)

    return env.cleanliness_history, env.patient_waiting_times


def plot_cleanliness_comparison():
    cleanliness_2, _ = run_simulation(num_cleaners=2)
    cleanliness_3, _ = run_simulation(num_cleaners=3)

    plt.figure()
    plt.plot(cleanliness_2, label="2 cleaning robots")
    plt.plot(cleanliness_3, label="3 cleaning robots")
    plt.xlabel("Time step")
    plt.ylabel("Cleanliness level")
    plt.title("Cleanliness Level: 2 vs 3 Cleaning Robots")
    plt.legend()
    plt.grid(True)
    plt.savefig("cleanliness_comparison.png")
    plt.show()


def plot_patient_waiting_time():
    _, waiting_times = run_simulation(num_cleaners=3)

    plt.figure()
    plt.plot(waiting_times, marker="o")
    plt.xlabel("Emergency event number")
    plt.ylabel("Patient waiting time")
    plt.title("Patient Waiting Time During Emergency Events")
    plt.grid(True)
    plt.savefig("patient_waiting_time.png")
    plt.show()

    return waiting_times


if __name__ == "__main__":
    plot_cleanliness_comparison()
    waiting_times = plot_patient_waiting_time()

    print("Saved plots:")
    print("- cleanliness_comparison.png")
    print("- patient_waiting_time.png")
    print("Waiting times:", waiting_times)