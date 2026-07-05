from spade_bdi.bdi import BDIAgent


class CleanerAgent(BDIAgent):
    def __init__(self, jid, password, env, cleaner_name):
        super().__init__(jid, password, "cleaner_logic.asl")

        self.env = env
        self.cleaner_name = cleaner_name

    def update_beliefs(self):
        # Remove old perception/state beliefs safely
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
                or belief_name.startswith("trash_load(")
                or belief_name.startswith("time_step(")
                or belief_name in [
                    "dirty_available",
                    "on_dirty_tile",
                    "load_empty",
                    "load_one",
                    "load_full",
                    "emergency",
                ]
            ):
                try:
                    self.bdi.remove_belief(belief_name)
                except Exception:
                    pass

        cleaner_pos = self.env.cleaner_positions[self.cleaner_name]
        cleaner_load = self.env.cleaner_loads[self.cleaner_name]

        for percept in self.env.get_percepts(self.cleaner_name):
            self.bdi.set_belief(percept)

        # Always force a clean load state belief for ASL decision-making
        try:
            self.bdi.remove_belief("load_empty")
            self.bdi.remove_belief("load_one")
            self.bdi.remove_belief("load_full")
        except Exception:
            pass

        if cleaner_load == 0:
            self.bdi.set_belief("load_empty")
        elif cleaner_load == 1:
            self.bdi.set_belief("load_one")
        else:
            self.bdi.set_belief("load_full")

        if self.env.dirty_tiles:
            self.bdi.set_belief("dirty_available")

        if cleaner_pos in self.env.dirty_tiles:
            self.bdi.set_belief("on_dirty_tile")

        print(f"[{self.cleaner_name}] beliefs = {self.bdi.get_beliefs()}")

    def add_custom_actions(self, actions):

        @actions.add(".cleaner_decision", 0)
        def _cleaner_decision(agent, term, intention):
            print(f"[{self.cleaner_name}] cleaner_decision")

            self.env.cleaner_step(self.cleaner_name)
            self.env.render_ascii()
            self.update_beliefs()

            yield