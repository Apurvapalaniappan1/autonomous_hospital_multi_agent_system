import asyncio
import getpass

from hospital_env import HospitalEnv
from nurse_agent import NurseAgent
from cleaner_agent import CleanerAgent


async def main():
    print("Program started")

    server = "movim.eu"
    username = input("Username without @movim.eu: ").strip()
    password = getpass.getpass("Password: ")

    env = HospitalEnv(num_cleaners=3, seed=7)

    print("Initial environment:")
    env.render_ascii()

    nurse = NurseAgent(
        f"{username}@{server}",
        password,
        env,
    )

    cleaners = []
    for cleaner_name in env.cleaner_positions.keys():
        cleaner = CleanerAgent(
            f"{username}@{server}",
            password,
            env,
            cleaner_name,
        )
        cleaners.append(cleaner)

    print("Starting nurse agent...")
    await nurse.start()
    nurse.update_beliefs_from_perception()

    print("Starting cleaner agents...")
    for cleaner in cleaners:
        await cleaner.start()
        cleaner.update_beliefs()
        await asyncio.sleep(0.2)

    print("Agents started.")

    for step in range(300):
        print(f"\n=== MAIN SIMULATION STEP {step} ===")

        env.step_environment(garbage_interval=5)

        for cleaner in cleaners:
            cleaner.update_beliefs()

        env.render_ascii()

        await asyncio.sleep(0.5)

    print("Final environment:")
    env.render_ascii()

    print("Nurse beliefs:")
    print(nurse.bdi.get_beliefs())

    for cleaner in cleaners:
        print(f"{cleaner.cleaner_name} beliefs:")
        print(cleaner.bdi.get_beliefs())

    print("Stopping agents...")
    await nurse.stop()

    for cleaner in cleaners:
        await cleaner.stop()

    print("Agents stopped.")


if __name__ == "__main__":
    asyncio.run(main())