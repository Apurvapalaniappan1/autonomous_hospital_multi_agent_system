import argparse
import asyncio
import getpass

from cleaner_agent import CleanerAgent
from hospital_env import HospitalEnv
from nurse_agent import NurseAgent


def parse_args():
    parser = argparse.ArgumentParser(
        description="Run the hospital SPADE-BDI simulation."
    )
    parser.add_argument(
        "--steps",
        type=int,
        default=300,
        help="Number of simulation steps to run (default: 300).",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=0.5,
        help="Seconds between simulation steps (default: 0.5).",
    )
    return parser.parse_args()


async def main(steps, delay):
    print("Program started")

    server = "movim.eu"
    username = input("Username without @movim.eu: ").strip()
    password = getpass.getpass("Password: ")
    base_jid = f"{username}@{server}"

    env = HospitalEnv(num_cleaners=3, seed=7)

    print("Initial environment:")
    env.render_ascii()

    nurse = NurseAgent(
        f"{base_jid}/nurse",
        password,
        env,
    )

    cleaners = [
        CleanerAgent(
            f"{base_jid}/{cleaner_name}",
            password,
            env,
            cleaner_name,
        )
        for cleaner_name in env.cleaner_positions
    ]

    for cleaner in cleaners:
        peer_jids = [
            peer.jid
            for peer in cleaners
            if peer is not cleaner
        ]
        cleaner.configure_peers(peer_jids)

    agents = [nurse, *cleaners]
    started_agents = []

    print(f"Nurse agent: {nurse.jid}")
    for cleaner in cleaners:
        print(f"{cleaner.cleaner_name} agent: {cleaner.jid}")

    try:
        print("Starting nurse agent...")
        await nurse.start()
        started_agents.append(nurse)

        print("Starting cleaner agents...")
        for cleaner in cleaners:
            await cleaner.start()
            started_agents.append(cleaner)
            await asyncio.sleep(0.2)

        print("Agents started.")

        for step in range(steps):
            print(f"\n=== MAIN SIMULATION STEP {step} ===")

            env.step_environment(garbage_interval=5)
            env.render_ascii()

            await asyncio.sleep(delay)

        print("Final environment:")
        env.render_ascii()

        print("Nurse beliefs:")
        print(nurse.bdi.get_beliefs())

        for cleaner in cleaners:
            print(f"{cleaner.cleaner_name} beliefs:")
            print(cleaner.bdi.get_beliefs())

    finally:
        if started_agents:
            print("Stopping agents...")

        for agent in reversed(started_agents):
            await agent.stop()

        if started_agents:
            print("Agents stopped.")


if __name__ == "__main__":
    arguments = parse_args()
    asyncio.run(main(arguments.steps, arguments.delay))