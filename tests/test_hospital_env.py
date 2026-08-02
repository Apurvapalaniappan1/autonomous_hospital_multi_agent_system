import unittest

from hospital_env import HospitalEnv


class HospitalEnvTests(unittest.TestCase):
    def assert_valid_robot_positions(self, env):
        positions = env.get_all_robot_positions_dict()
        occupied = {}

        for name, position in positions.items():
            self.assertTrue(env.is_inside(position))
            self.assertFalse(env.is_wall(position))

            # Multiple robots may use the shared phone/trash station.
            if position == env.phone_pos:
                continue

            self.assertNotIn(position, occupied)
            occupied[position] = name

    def test_nurse_delivers_medicine(self):
        env = HospitalEnv(num_cleaners=3, seed=7)

        for _ in range(40):
            env.nurse_step()
            self.assert_valid_robot_positions(env)

            if env.medicine_delivered:
                break

        self.assertTrue(env.medicine_delivered)
        self.assertFalse(env.nurse_has_medicine)

    def test_nurse_delivers_medicine_twice_per_day(self):
        env = HospitalEnv(num_cleaners=3, seed=7)

        # Isolate the medicine schedule from unrelated random events.
        env.move_patient_randomly = lambda probability=0.05: False
        env.trigger_emergency_randomly = (
            lambda probability=0.02, cooldown_steps=20: False
        )

        # Run from the initial 00:00 delivery through 23:54.
        for _ in range(239):
            env.step_environment(garbage_interval=0)
            env.nurse_step()
            self.assert_valid_robot_positions(env)

        self.assertEqual(len(env.medicine_delivery_times), 2)
        self.assertLess(env.medicine_delivery_times[0], 120)
        self.assertGreaterEqual(env.medicine_delivery_times[1], 120)
        self.assertLess(env.medicine_delivery_times[1], 240)

    def test_nurse_prioritizes_and_resolves_emergency(self):
        env = HospitalEnv(num_cleaners=3, seed=7)
        env.emergency_active = True
        env.emergency_start_time = env.time_step

        for _ in range(40):
            env.time_step += 1
            env.nurse_step()
            self.assert_valid_robot_positions(env)

            if not env.emergency_active:
                break

        self.assertFalse(env.emergency_active)
        self.assertEqual(len(env.patient_waiting_times), 1)
        self.assertGreater(env.patient_waiting_times[0], 0)

    def test_cleaners_collect_garbage(self):
        env = HospitalEnv(num_cleaners=3, seed=7)
        garbage_collected = False

        for _ in range(60):
            env.step_environment(garbage_interval=5)
            dirty_before_actions = len(env.dirty_tiles)

            for cleaner_name in env.cleaner_positions:
                env.cleaner_step(cleaner_name)

            self.assert_valid_robot_positions(env)

            if len(env.dirty_tiles) < dirty_before_actions:
                garbage_collected = True

        self.assertTrue(garbage_collected)

    def test_robots_avoid_walls_and_collisions(self):
        env = HospitalEnv(num_cleaners=3, seed=7)

        for _ in range(80):
            env.step_environment(garbage_interval=5)
            env.nurse_step()

            for cleaner_name in env.cleaner_positions:
                env.cleaner_step(cleaner_name)

            self.assert_valid_robot_positions(env)


if __name__ == "__main__":
    unittest.main()