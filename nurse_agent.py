from spade_bdi.bdi import BDIAgent


class NurseAgent(BDIAgent):
    STATE_BELIEFS = {
        "at_medicine",
        "at_patient",
        "at_phone",
        "emergency",
        "emergency_responding",
        "has_medicine",
        "medicine_delivered",
        "medicine_due",
        "patient_known",
        "waiting_for_instructions",
    }

    def __init__(self, jid, password, env):
        self.env = env
        super().__init__(jid, password, "nurse_logic.asl")

    def update_beliefs_from_perception(self):
        self.env.update_nurse_patient_knowledge()
        current_beliefs = list(self.bdi.get_beliefs())

        for belief in current_beliefs:
            belief_name = belief.split("[")[0]

            is_environment_percept = (
                belief_name.startswith("at(")
                or belief_name.startswith("wall(")
                or belief_name.startswith("robot(")
                or belief_name.startswith("patient(")
                or belief_name.startswith("medicine(")
                or belief_name.startswith("phone(")
                or belief_name.startswith("trash_can(")
                or belief_name.startswith("dirty(")
                or belief_name.startswith("time_step(")
            )

            if (
                is_environment_percept
                or belief_name in self.STATE_BELIEFS
            ):
                try:
                    self.bdi.remove_belief(belief_name)
                except Exception:
                    pass

        for percept in self.env.get_percepts("nurse"):
            self.bdi.set_belief(percept)

        if self.env.emergency_active:
            self.bdi.set_belief("emergency")

            if self.env.emergency_phase == "responding":
                self.bdi.set_belief("emergency_responding")
            elif self.env.emergency_phase == "waiting":
                self.bdi.set_belief("waiting_for_instructions")

        if self.env.medicine_due:
            self.bdi.set_belief("medicine_due")

        if self.env.nurse_has_medicine:
            self.bdi.set_belief("has_medicine")

        if self.env.medicine_delivered:
            self.bdi.set_belief("medicine_delivered")

        if self.env.nurse_known_patient_pos is not None:
            self.bdi.set_belief("patient_known")

        if self.env.nurse_pos == self.env.medicine_pos:
            self.bdi.set_belief("at_medicine")

        if self.env.nurse_pos == self.env.phone_pos:
            self.bdi.set_belief("at_phone")

        if self.env.nurse_pos == self.env.patient_pos:
            self.bdi.set_belief("at_patient")

    def add_custom_actions(self, actions):
        def refresh_beliefs():
            self.update_beliefs_from_perception()

        @actions.add(".refresh_beliefs", 0)
        def _refresh_beliefs(agent, term, intention):
            refresh_beliefs()
            yield

        @actions.add(".move_to_phone", 0)
        def _move_to_phone(agent, term, intention):
            self.env.move_robot_towards(
                "nurse",
                self.env.phone_pos,
            )
            refresh_beliefs()
            yield

        @actions.add(".call_staff", 0)
        def _call_staff(agent, term, intention):
            self.env.call_staff()
            refresh_beliefs()
            yield

        @actions.add(".wait_for_instructions", 0)
        def _wait_for_instructions(agent, term, intention):
            self.env.wait_for_instructions()
            refresh_beliefs()
            yield

        @actions.add(".move_to_medicine", 0)
        def _move_to_medicine(agent, term, intention):
            self.env.move_robot_towards(
                "nurse",
                self.env.medicine_pos,
            )
            refresh_beliefs()
            yield

        @actions.add(".pickup_medicine", 0)
        def _pickup_medicine(agent, term, intention):
            self.env.pickup_medicine()
            refresh_beliefs()
            yield

        @actions.add(".search_for_patient", 0)
        def _search_for_patient(agent, term, intention):
            self.env.search_for_patient()
            refresh_beliefs()
            yield

        @actions.add(".move_to_patient", 0)
        def _move_to_patient(agent, term, intention):
            target = self.env.nurse_known_patient_pos

            if target is not None:
                self.env.move_robot_towards("nurse", target)

            refresh_beliefs()
            yield

        @actions.add(".deliver_medicine", 0)
        def _deliver_medicine(agent, term, intention):
            self.env.deliver_medicine()
            refresh_beliefs()
            yield

        @actions.add(".nurse_idle", 0)
        def _nurse_idle(agent, term, intention):
            refresh_beliefs()
            yield