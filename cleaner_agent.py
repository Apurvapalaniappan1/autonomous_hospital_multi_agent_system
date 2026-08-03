from spade_bdi.bdi import BDIAgent


class CleanerAgent(BDIAgent):
    STATE_BELIEFS = {
        "at_trash",
        "dirty_available",
        "load_empty",
        "load_full",
        "load_one",
        "on_dirty_tile",
        "target_assigned",
        "two_peers",
    }

    def __init__(self, jid, password, env, cleaner_name):
        self.env = env
        self.cleaner_name = cleaner_name
        self.last_announced_target = None
        super().__init__(jid, password, "cleaner_logic.asl")

    def sync_state_belief(self, name, enabled):
        current_beliefs = {
            belief.split("[")[0]
            for belief in self.bdi.get_beliefs()
        }
        belief_exists = name in current_beliefs

        if enabled and not belief_exists:
            self.bdi.set_belief(name)
        elif not enabled and belief_exists:
            self.bdi.remove_belief(name)

    def configure_peers(self, peer_jids):
        peers = [str(jid) for jid in peer_jids if str(jid) != str(self.jid)]

        if peers:
            self.bdi.set_belief("peer_one", peers[0])

        if len(peers) >= 2:
            self.bdi.set_belief("peer_two", peers[1])
            self.bdi.set_belief("two_peers")

    def update_beliefs(self):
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
                or belief_name.startswith("trash_load(")
                or belief_name.startswith("time_step(")
            )

            if is_environment_percept:
                try:
                    self.bdi.remove_belief(belief_name)
                except Exception:
                    pass

        cleaner_pos = self.env.cleaner_positions[self.cleaner_name]
        cleaner_load = self.env.cleaner_loads[self.cleaner_name]

        for percept in self.env.get_percepts(self.cleaner_name):
            self.bdi.set_belief(percept)

        target = self.env.cleaner_targets[self.cleaner_name]

        state = {
            "load_empty": cleaner_load == 0,
            "load_one": cleaner_load == 1,
            "load_full": cleaner_load >= 2,
            "dirty_available": bool(self.env.dirty_tiles),
            "on_dirty_tile": cleaner_pos in self.env.dirty_tiles,
            "at_trash": cleaner_pos == self.env.phone_pos,
            "target_assigned": target is not None,
        }

        for belief_name, enabled in state.items():
            self.sync_state_belief(belief_name, enabled)

        target = self.env.cleaner_targets[self.cleaner_name]

        if target is not None:

            if target != self.last_announced_target:
                self.bdi.set_belief(
                    "assigned",
                    target[0],
                    target[1],
                )

                tile_id = (target[0] * 100) + target[1]
                self.bdi.set_belief("assigned_tile", tile_id)
                self.last_announced_target = target

        elif self.last_announced_target is not None:
            old_x, old_y = self.last_announced_target
            old_tile_id = (old_x * 100) + old_y

            self.bdi.remove_belief("assigned", old_x, old_y)
            self.bdi.remove_belief("assigned_tile", old_tile_id)

            self.last_announced_target = None

    def add_custom_actions(self, actions):
        def refresh_beliefs():
            self.update_beliefs()

        @actions.add(".refresh_cleaner_beliefs", 0)
        def _refresh_cleaner_beliefs(agent, term, intention):
            refresh_beliefs()
            yield

        @actions.add(".move_to_trash", 0)
        def _move_to_trash(agent, term, intention):
            self.env.release_cleaner_target(self.cleaner_name)
            self.env.move_robot_towards(
                self.cleaner_name,
                self.env.phone_pos,
            )
            refresh_beliefs()
            yield

        @actions.add(".drop_garbage", 0)
        def _drop_garbage(agent, term, intention):
            self.env.drop_garbage(self.cleaner_name)
            refresh_beliefs()
            yield

        @actions.add(".pickup_garbage", 0)
        def _pickup_garbage(agent, term, intention):
            self.env.pickup_garbage(self.cleaner_name)
            refresh_beliefs()
            yield

        @actions.add(".select_cleaning_target", 0)
        def _select_cleaning_target(agent, term, intention):
            self.env.assign_cleaner_target(self.cleaner_name)
            refresh_beliefs()
            yield

        @actions.add(".move_to_cleaning_target", 0)
        def _move_to_cleaning_target(agent, term, intention):
            self.env.move_cleaner_to_target(self.cleaner_name)
            refresh_beliefs()
            yield

        @actions.add(".cleaner_idle", 0)
        def _cleaner_idle(agent, term, intention):
            refresh_beliefs()
            yield