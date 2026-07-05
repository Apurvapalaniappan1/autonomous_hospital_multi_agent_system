from spade_bdi.bdi import BDIAgent


class NurseAgent(BDIAgent):
    def __init__(self, jid, password, env):
        super().__init__(jid, password, "nurse_logic.asl")
        self.env = env

    def update_beliefs_from_perception(self):
        # Remove old perception/state beliefs safely
        beliefs_to_remove = [
            "emergency",
            "has_medicine",
            "medicine_delivered",
            "need_medicine",
        ]

        current_beliefs = list(self.bdi.get_beliefs())

        for belief in current_beliefs:
            belief_name = belief.split("[")[0]

            if (
                belief_name.startswith("at(")
                or belief_name.startswith("wall(")
                or belief_name.startswith("robot(")
                or belief_name.startswith("patient(")
                or belief_name.startswith("medicine(")
                or belief_name.startswith("phone(")
                or belief_name.startswith("trash_can(")
                or belief_name.startswith("dirty(")
                or belief_name.startswith("time_step(")
                or belief_name in beliefs_to_remove
            ):
                try:
                    self.bdi.remove_belief(belief_name)
                except Exception:
                    pass

        # Add fresh percepts
        for percept in self.env.get_percepts("nurse"):
            self.bdi.set_belief(percept)

        # Add important internal state beliefs
        if self.env.nurse_has_medicine:
            self.bdi.set_belief("has_medicine")

        if self.env.medicine_delivered:
            self.bdi.set_belief("medicine_delivered")

        if not self.env.nurse_has_medicine and not self.env.medicine_delivered:
            self.bdi.set_belief("need_medicine")

        if self.env.emergency_active:
            self.bdi.set_belief("emergency")

    def add_custom_actions(self, actions):

        @actions.add(".nurse_decision", 0)
        def _nurse_decision(agent, term, intention):
            print("[NURSE PY] nurse_decision")

            self.env.nurse_step()
            self.env.render_ascii()
            self.update_beliefs_from_perception()

            yield

    