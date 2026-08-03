import asyncio
import getpass

from cleaner_agent import CleanerAgent
from hospital_env import HospitalEnv
from nurse_agent import NurseAgent


async def main():
    print("Program started")

    server = "movim.eu"
    username = input("Username without @movim.eu: ").strip()
    password = getpass.getpass("Password: ")
    base_jid = f"{username}@{server}"

    env = HospitalEnv(num_cleaners=3, seed=7)

    print("Initial environment:")
    env.render_ascii()

    # Distinct XMPP resources allow agents to communicate while sharing
    # the credentials of one Movim account.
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

    print(f"Nurse agent: {nurse.jid}")
    for cleaner in cleaners:
        print(f"{cleaner.cleaner_name} agent: {cleaner.jid}")

    print("Starting nurse agent...")
    await nurse.start()

    print("Starting cleaner agents...")
    for cleaner in cleaners:
        await cleaner.start()
        await asyncio.sleep(0.2)

    print("Agents started.")

    for step in range(300):
        print(f"\n=== MAIN SIMULATION STEP {step} ===")

        env.step_environment(garbage_interval=5)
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