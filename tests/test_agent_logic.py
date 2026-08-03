import unittest
from pathlib import Path

import agentspeak as asp
from agentspeak import runtime as asp_runtime
from agentspeak import stdlib as asp_stdlib


PROJECT_ROOT = Path(__file__).resolve().parents[1]

NURSE_ACTIONS = (
    ".refresh_beliefs",
    ".move_to_phone",
    ".call_staff",
    ".wait_for_instructions",
    ".move_to_medicine",
    ".pickup_medicine",
    ".search_for_patient",
    ".move_to_patient",
    ".deliver_medicine",
    ".nurse_idle",
)


def no_op_action(agent, term, intention):
    yield


class AgentLogicTests(unittest.TestCase):
    def test_nurse_agentspeak_logic_parses(self):
        actions = asp.Actions(asp_stdlib.actions)

        for action_name in NURSE_ACTIONS:
            actions.add(action_name, 0)(no_op_action)

        environment = asp_runtime.Environment()
        logic_path = PROJECT_ROOT / "nurse_logic.asl"

        with logic_path.open(encoding="utf-8") as source:
            agent = environment.build_agent(source, actions)

        self.assertIsNotNone(agent)


if __name__ == "__main__":
    unittest.main()