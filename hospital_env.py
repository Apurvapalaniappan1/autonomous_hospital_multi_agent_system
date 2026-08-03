import random
import matplotlib.pyplot as plt
from collections import deque
from typing import Dict, Optional, Set, Tuple

Position = Tuple[int, int]


class HospitalEnv:
    DIRECTIONS = {
        "north": (0, -1),
        "south": (0, 1),
        "west": (-1, 0),
        "east": (1, 0),
    }

    STEPS_PER_HOUR = 10
    MEDICINE_HOURS = (0, 12)
    INSTRUCTION_WAIT_STEPS = 3

    def __init__(self, num_cleaners: int = 3, seed: Optional[int] = 7):
        self.width = 10
        self.height = 10
        self.rng = random.Random(seed)

        # Fixed important locations
        self.medicine_pos: Position = (1, 1)
        self.phone_pos: Position = (8, 1)
        self.patient_pos: Position = (8, 8)

        # Random nurse starting position
        self.nurse_pos: Position = self.random_free_cell()

        # Random cleaner starting positions
        self.cleaner_positions: Dict[str, Position] = {}
        for i in range(num_cleaners):
            self.cleaner_positions[f"cleaner{i + 1}"] = self.random_free_cell()

        # Dirty tiles / garbage
        self.dirty_tiles: Set[Position] = set()
        self.generate_dirty_tiles(count=4)

        # Cleaner carrying loads
        self.cleaner_loads: Dict[str, int] = {
            cleaner_name: 0 for cleaner_name in self.cleaner_positions
        }

        # One active dirty-tile reservation per cleaning robot.
        self.cleaner_targets: Dict[str, Optional[Position]] = {
            cleaner_name: None
            for cleaner_name in self.cleaner_positions
        }

        # Simulation state
        self.time_step = 0
        self.emergency_active = False
        self.emergency_phase = None
        self.emergency_start_time = None
        self.staff_called_time = None
        self.last_emergency_time = -100
        self.patient_waiting_times = []
        self.emergency_event_times = []
        self.interrupted_nurse_goal = None
        self.nurse_has_medicine = False
        self.cleanliness_history = []
        self.nurse_goal = None

        # Medicine is first due at 00:00, then every 12 simulation hours.
        self.medicine_due = True
        self.medicine_delivered = False
        self.medicine_delivery_times = []
        self.last_medicine_schedule_step = 0
        # The nurse discovers the patient through local perception.
        self.nurse_known_patient_pos = None
        self.patient_search_index = 0
        self.patient_search_route = self.build_patient_search_route()

    @property
    def current_hour(self) -> int:
        return (self.time_step // self.STEPS_PER_HOUR) % 24

    @property
    def current_minute(self) -> int:
        step_within_hour = self.time_step % self.STEPS_PER_HOUR
        return step_within_hour * (60 // self.STEPS_PER_HOUR)

    @property
    def current_time(self) -> str:
        return f"{self.current_hour:02d}:{self.current_minute:02d}"

    def update_medicine_schedule(self) -> bool:
        medicine_time_reached = (
            self.current_hour in self.MEDICINE_HOURS
            and self.current_minute == 0
        )
        new_schedule = self.time_step != self.last_medicine_schedule_step

        if medicine_time_reached and new_schedule:
            self.medicine_due = True
            self.medicine_delivered = False
            self.last_medicine_schedule_step = self.time_step
            return True

        return False

    def build_patient_search_route(self) -> list[Position]:
        route = []

        # Serpentine coverage visits every walkable interior cell.
        for y in range(1, self.height - 1):
            x_values = range(1, self.width - 1)

            if y % 2 == 0:
                x_values = reversed(range(1, self.width - 1))

            for x in x_values:
                position = (x, y)

                if not self.is_wall(position):
                    route.append(position)

        return route

    @property
    def walls(self) -> Set[Position]:
        walls = set()

        # Outer boundary walls
        for x in range(self.width):
            walls.add((x, 0))
            walls.add((x, self.height - 1))

        for y in range(self.height):
            walls.add((0, y))
            walls.add((self.width - 1, y))

        # Upper central vertical wall between top-left and top-right rooms
        for y in range(1, 4):
            walls.add((4, y))

        # Lower central vertical wall between bottom-left and bottom-right rooms
        for y in range(6, 9):
            walls.add((5, y))

        # Middle horizontal wall separating upper and lower rooms
        # with a central corridor/opening.
        # The opening is intentionally wide enough to allow navigation
        # between medicine room, phone room, and patient room.
        for x in range(1, 9):
            if x not in (3, 4, 5, 6):
                walls.add((x, 5))


        return walls

    def all_robot_positions(self) -> Set[Position]:
        positions = set()

        if hasattr(self, "nurse_pos"):
            positions.add(self.nurse_pos)

        if hasattr(self, "cleaner_positions"):
            positions.update(self.cleaner_positions.values())

        return positions

    def is_wall(self, pos: Position) -> bool:
        return pos in self.walls

    def is_inside(self, pos: Position) -> bool:
        x, y = pos
        return 0 <= x < self.width and 0 <= y < self.height

    def is_free_cell(self, pos: Position) -> bool:
        if not self.is_inside(pos):
            return False
        if self.is_wall(pos):
            return False
        if pos in self.all_robot_positions():
            return False
        if pos in {self.medicine_pos, self.phone_pos, self.patient_pos}:
            return False
        if pos in self.dirty_tiles:
            return False
        return True

    def random_free_cell(self) -> Position:
        candidates = []

        for y in range(self.height):
            for x in range(self.width):
                pos = (x, y)

                if (
                    self.is_inside(pos)
                    and not self.is_wall(pos)
                    and pos not in self.all_robot_positions()
                    and pos not in {self.medicine_pos, self.phone_pos, self.patient_pos}
                    and (not hasattr(self, "dirty_tiles") or pos not in self.dirty_tiles)
                ):
                    candidates.append(pos)

        if not candidates:
            raise RuntimeError("No free cells available")

        return self.rng.choice(candidates)

    def generate_dirty_tiles(self, count: int = 1) -> None:
        for _ in range(count):
            pos = self.random_free_cell()
            self.dirty_tiles.add(pos)

    def get_robot_position(self, robot_name: str) -> Position:
        if robot_name == "nurse":
            return self.nurse_pos

        if robot_name in self.cleaner_positions:
            return self.cleaner_positions[robot_name]

        raise ValueError(f"Unknown robot name: {robot_name}")

    def set_robot_position(self, robot_name: str, pos: Position) -> None:
        if robot_name == "nurse":
            self.nurse_pos = pos
            return

        if robot_name in self.cleaner_positions:
            self.cleaner_positions[robot_name] = pos
            return

        raise ValueError(f"Unknown robot name: {robot_name}")

    def can_move_to(self, robot_name: str, pos: Position) -> bool:
        if not self.is_inside(pos):
            return False

        if self.is_wall(pos):
            return False

        # Avoid collisions with other robots
        # The phone/trash position is allowed as a shared service location
        # so multiple robots can use it for emergency calls or garbage drop-off.
        if pos != self.phone_pos:
            for other_name, other_pos in self.get_all_robot_positions_dict().items():
                if other_name != robot_name and other_pos == pos:
                    return False

        return True

    def get_all_robot_positions_dict(self) -> Dict[str, Position]:
        positions = {"nurse": self.nurse_pos}
        positions.update(self.cleaner_positions)
        return positions

    def move_robot(self, robot_name: str, direction: str) -> bool:
        if direction not in self.DIRECTIONS:
            raise ValueError(f"Unknown direction: {direction}")

        current_x, current_y = self.get_robot_position(robot_name)
        dx, dy = self.DIRECTIONS[direction]
        new_pos = (current_x + dx, current_y + dy)

        if self.can_move_to(robot_name, new_pos):
            self.set_robot_position(robot_name, new_pos)
            return True

        return False

    # Nurse actions
    def pickup_medicine(self) -> bool:
        if (
            self.nurse_pos == self.medicine_pos
            and self.medicine_due
            and not self.nurse_has_medicine
        ):
            self.nurse_has_medicine = True
            return True

        return False

    def deliver_medicine(self) -> bool:
        if self.nurse_pos == self.patient_pos and self.nurse_has_medicine:
            self.nurse_has_medicine = False
            self.medicine_due = False
            self.medicine_delivered = True
            self.medicine_delivery_times.append(self.time_step)
            return True

        return False

    def call_staff(self) -> bool:
        if (
            self.nurse_pos == self.phone_pos
            and self.emergency_active
            and self.emergency_phase == "responding"
        ):
            self.emergency_phase = "waiting"
            self.staff_called_time = self.time_step
            print(
                f"[EMERGENCY] Nurse called staff from phone "
                f"at {self.nurse_pos}"
            )
            return True

        return False

    def wait_for_instructions(self) -> bool:
        if (
            not self.emergency_active
            or self.emergency_phase != "waiting"
            or self.staff_called_time is None
        ):
            return False

        waited_steps = self.time_step - self.staff_called_time

        if waited_steps >= self.INSTRUCTION_WAIT_STEPS:
            return self.resolve_emergency()

        return True

    # Cleaner actions
    def pickup_garbage(self, cleaner_name: str) -> bool:
        if cleaner_name not in self.cleaner_positions:
            raise ValueError(f"Unknown cleaner name: {cleaner_name}")

        pos = self.cleaner_positions[cleaner_name]

        if pos in self.dirty_tiles and self.cleaner_loads[cleaner_name] < 2:
            self.dirty_tiles.remove(pos)
            self.cleaner_loads[cleaner_name] += 1

            for name, target in self.cleaner_targets.items():
                if target == pos:
                    self.cleaner_targets[name] = None

            return True

        return False

    def drop_garbage(self, cleaner_name: str) -> bool:
        if cleaner_name not in self.cleaner_positions:
            raise ValueError(f"Unknown cleaner name: {cleaner_name}")

        pos = self.cleaner_positions[cleaner_name]

        if pos == self.phone_pos and self.cleaner_loads[cleaner_name] > 0:
            self.cleaner_loads[cleaner_name] = 0
            return True

        return False

    def release_cleaner_target(self, cleaner_name: str) -> None:
        if cleaner_name not in self.cleaner_targets:
            raise ValueError(f"Unknown cleaner name: {cleaner_name}")

        self.cleaner_targets[cleaner_name] = None

    def assign_cleaner_target(
        self,
        cleaner_name: str,
        excluded_targets: Optional[Set[Position]] = None,
    ) -> Optional[Position]:
        if cleaner_name not in self.cleaner_positions:
            raise ValueError(f"Unknown cleaner name: {cleaner_name}")

        excluded_targets = excluded_targets or set()

        # Remove reservations for garbage that no longer exists.
        for name, target in self.cleaner_targets.items():
            if target is not None and target not in self.dirty_tiles:
                self.cleaner_targets[name] = None

        current_target = self.cleaner_targets[cleaner_name]

        if (
            current_target in self.dirty_tiles
            and current_target not in excluded_targets
        ):
            return current_target

        self.cleaner_targets[cleaner_name] = None

        reserved_by_others = {
            target
            for name, target in self.cleaner_targets.items()
            if name != cleaner_name and target is not None
        }

        candidates = (
            self.dirty_tiles
            - reserved_by_others
            - excluded_targets
        )

        cleaner_pos = self.cleaner_positions[cleaner_name]
        reachable_targets = []

        for target in sorted(candidates):
            path = self.find_path(
                cleaner_pos,
                target,
                robot_name=cleaner_name,
            )

            if path:
                reachable_targets.append((len(path), target))

        if not reachable_targets:
            return None

        _, selected_target = min(reachable_targets)
        self.cleaner_targets[cleaner_name] = selected_target
        return selected_target

    def move_cleaner_to_target(self, cleaner_name: str) -> bool:
        target = self.cleaner_targets.get(cleaner_name)

        if target is None:
            return False

        if target not in self.dirty_tiles:
            self.release_cleaner_target(cleaner_name)
            return False

        if self.cleaner_positions[cleaner_name] == target:
            return False

        return self.move_robot_towards(cleaner_name, target)

    # Perception within one grid cell in all directions
    def get_percepts(self, robot_name: str) -> list[str]:
        robot_x, robot_y = self.get_robot_position(robot_name)
        percepts = [f"at({robot_x},{robot_y})"]

        for dy in [-1, 0, 1]:
            for dx in [-1, 0, 1]:
                x = robot_x + dx
                y = robot_y + dy
                pos = (x, y)

                if not self.is_inside(pos):
                    continue

                if pos in self.walls:
                    percepts.append(f"wall({x},{y})")

                if pos == self.medicine_pos:
                    percepts.append(f"medicine({x},{y})")

                if pos == self.phone_pos:
                    percepts.append(f"phone({x},{y})")
                    percepts.append(f"trash_can({x},{y})")

                if pos == self.patient_pos:
                    percepts.append(f"patient({x},{y})")

                if pos in self.dirty_tiles:
                    percepts.append(f"dirty({x},{y})")

                for other_name, other_pos in self.get_all_robot_positions_dict().items():
                    if other_name != robot_name and other_pos == pos:
                        percepts.append(f"robot({other_name},{x},{y})")

        if robot_name in self.cleaner_loads:
            percepts.append(f"trash_load({self.cleaner_loads[robot_name]})")

        if self.emergency_active:
            percepts.append("emergency")

        percepts.append(f"time_step({self.time_step})")

        if robot_name == "nurse" and self.nurse_has_medicine:
            percepts.append("has_medicine")

        return percepts

    # Evaluation metric for cleaning mission
    def cleanliness_level(self) -> float:
        walkable_cells = 0

        for y in range(self.height):
            for x in range(self.width):
                if not self.is_wall((x, y)):
                    walkable_cells += 1

        if walkable_cells == 0:
            return 1.0

        return (walkable_cells - len(self.dirty_tiles)) / walkable_cells

    # Dynamic patient movement
    def move_patient_randomly(self, probability: float = 0.05) -> bool:
        if self.rng.random() < probability:
            old_pos = self.patient_pos

            new_pos = self.random_free_cell()

            # Avoid selecting the patient's current location again
            attempts = 0
            while new_pos == old_pos and attempts < 20:
                new_pos = self.random_free_cell()
                attempts += 1

            self.patient_pos = new_pos
            return self.patient_pos != old_pos

        return False

    # Random emergency generation
    def trigger_emergency_randomly(
        self,
        probability: float = 0.02,
        cooldown_steps: int = 20
    ) -> bool:
        emergency_cooldown_finished = (
            self.time_step - self.last_emergency_time >= cooldown_steps
       )

        if (
            not self.emergency_active
            and emergency_cooldown_finished
            and self.rng.random() < probability
        ):
            self.emergency_active = True
            self.emergency_phase = "responding"
            self.emergency_start_time = self.time_step
            self.emergency_event_times.append(self.time_step)

            if self.nurse_has_medicine:
                self.interrupted_nurse_goal = "deliver_medicine"
            elif self.medicine_due:
                self.interrupted_nurse_goal = "collect_medicine"
            else:
                self.interrupted_nurse_goal = "idle"

            print(
                f"[EMERGENCY] Emergency triggered at "
                f"time step {self.time_step}"
            )
            return True

        return False

    def resolve_emergency(self) -> bool:
        if not self.emergency_active:
            return False

        wait_time = self.time_step - self.emergency_start_time
        self.patient_waiting_times.append(wait_time)

        print(
            f"[EMERGENCY] Emergency resolved. "
            f"Patient waited {wait_time} steps."
        )
        print(
            f"[EMERGENCY] Waiting time history: "
            f"{self.patient_waiting_times}"
        )

        self.emergency_active = False
        self.emergency_phase = None
        self.emergency_start_time = None
        self.staff_called_time = None
        self.last_emergency_time = self.time_step

        self.nurse_goal = self.interrupted_nurse_goal
        self.interrupted_nurse_goal = None
        return True

    # Environment update per simulation step
    def step_environment(self, garbage_interval: int = 5) -> None:
        self.time_step += 1
        self.update_medicine_schedule()

        self.move_patient_randomly()
        self.trigger_emergency_randomly()

        if garbage_interval > 0 and self.time_step % garbage_interval == 0:
            self.generate_dirty_tiles(count=1)

        self.cleanliness_history.append(self.cleanliness_level())

    # BFS pathfinding helper functions
    def get_neighbors(self, pos: Position, robot_name: Optional[str] = None) -> list[Position]:
        neighbors = []

        for dx, dy in self.DIRECTIONS.values():
            next_pos = (pos[0] + dx, pos[1] + dy)

            if not self.is_inside(next_pos):
                continue

            if self.is_wall(next_pos):
                continue

            if robot_name is not None and next_pos != self.phone_pos:
                occupied = False

                for other_name, other_pos in self.get_all_robot_positions_dict().items():
                    if other_name != robot_name and other_pos == next_pos:
                        occupied = True
                        break

                if occupied:
                    continue

            neighbors.append(next_pos)

        return neighbors

    # Perception within one-cell radius
    def perceive(self, position: Position) -> dict:
        perception = {
            "walls": [],
            "robots": [],
            "patient": None,
            "medicine": None,
            "phone": None,
            "dirty_tiles": [],
        }

        x, y = position

        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                cell = (x + dx, y + dy)

                if not self.is_inside(cell):
                    continue

                if self.is_wall(cell):
                    perception["walls"].append(cell)

                if cell == self.patient_pos:
                    perception["patient"] = cell

                if cell == self.medicine_pos:
                    perception["medicine"] = cell

                if cell == self.phone_pos:
                    perception["phone"] = cell

                if cell in self.dirty_tiles:
                    perception["dirty_tiles"].append(cell)

                for robot_name, robot_pos in self.get_all_robot_positions_dict().items():
                    if robot_pos == cell and robot_pos != position:
                        perception["robots"].append((robot_name, cell))

        return perception

    def update_nurse_patient_knowledge(self) -> bool:
        perception = self.perceive(self.nurse_pos)
        detected_patient = perception["patient"]

        if detected_patient is not None:
            self.nurse_known_patient_pos = detected_patient
            return True

        # Forget a stale remembered position after checking its vicinity.
        if self.nurse_known_patient_pos is not None:
            known_x, known_y = self.nurse_known_patient_pos
            nurse_x, nurse_y = self.nurse_pos

            known_position_is_visible = (
                abs(known_x - nurse_x) <= 1
                and abs(known_y - nurse_y) <= 1
            )

            if known_position_is_visible:
                self.nurse_known_patient_pos = None

        return False

    def search_for_patient(self) -> bool:
        if self.nurse_known_patient_pos is not None:
            return False

        route_length = len(self.patient_search_route)

        for _ in range(route_length):
            target = self.patient_search_route[self.patient_search_index]

            if self.nurse_pos == target:
                self.patient_search_index = (
                    self.patient_search_index + 1
                ) % route_length
                continue

            path = self.find_path(
                self.nurse_pos,
                target,
                robot_name="nurse",
            )

            if len(path) >= 2:
                return self.move_robot_towards("nurse", target)

            self.patient_search_index = (
                self.patient_search_index + 1
            ) % route_length

        return False

    def find_path(
        self,
        start: Position,
        goal: Position,
        robot_name: Optional[str] = None,
    ) -> list[Position]:
        if start == goal:
            return [start]

        queue = deque([start])
        came_from = {start: None}

        while queue:
            current = queue.popleft()

            if current == goal:
                break

            for neighbor in self.get_neighbors(current, robot_name=robot_name):
                if neighbor not in came_from:
                    came_from[neighbor] = current
                    queue.append(neighbor)

        if goal not in came_from:
            return []

        path = []
        current = goal

        while current is not None:
            path.append(current)
            current = came_from[current]

        path.reverse()
        return path

    def move_robot_towards(self, robot_name: str, target: Position) -> bool:
        current = self.get_robot_position(robot_name)
        path = self.find_path(current, target, robot_name=robot_name)

        if len(path) < 2:
            return False

        next_pos = path[1]

        if self.can_move_to(robot_name, next_pos):
            self.set_robot_position(robot_name, next_pos)
            return True

        return False

    # Autonomous nurse decision function
    def nurse_step(self):
        """
        Execute one nurse decision.

        Priority:
        1. Respond to an emergency and wait for instructions.
        2. Collect medicine when a scheduled delivery is due.
        3. Locate the patient and deliver carried medicine.
        4. Remain idle when no task is pending.
        """

        if self.emergency_active:
            self.nurse_goal = "emergency"

            # Supports deterministic tests that activate an emergency directly.
            if self.emergency_phase is None:
                self.emergency_phase = "responding"

            if self.emergency_phase == "responding":
                if self.nurse_pos != self.phone_pos:
                    self.move_robot_towards("nurse", self.phone_pos)
                else:
                    self.call_staff()

            elif self.emergency_phase == "waiting":
                self.wait_for_instructions()

            return

        if self.medicine_due and not self.nurse_has_medicine:
            self.nurse_goal = "collect_medicine"

            if self.nurse_pos != self.medicine_pos:
                self.move_robot_towards("nurse", self.medicine_pos)
            else:
                self.pickup_medicine()

            return

        if self.nurse_has_medicine:
            self.update_nurse_patient_knowledge()

            if self.nurse_known_patient_pos is None:
                self.nurse_goal = "find_patient"
                self.search_for_patient()
                return

            self.nurse_goal = "deliver_medicine"

            if self.nurse_pos != self.nurse_known_patient_pos:
                self.move_robot_towards(
                    "nurse",
                    self.nurse_known_patient_pos,
                )
            elif self.nurse_pos == self.patient_pos:
                self.deliver_medicine()
            else:
                # The patient moved after being detected.
                self.nurse_known_patient_pos = None
                self.nurse_goal = "find_patient"

            return

        self.nurse_goal = "idle"

    # Autonomous cleaner decision function
    def cleaner_step(self, cleaner_name: str):
        """
        Execute one cleaner decision.

        Priority:
        1. Drop carried garbage when already at the trash station.
        2. Return to the trash station when carrying two pieces.
        3. Collect garbage from the current tile.
        4. Reserve and approach an unclaimed dirty tile.
        5. Deposit a partial load when no target remains.
        6. Remain idle when no work is pending.
        """

        if cleaner_name not in self.cleaner_positions:
            raise ValueError(f"Unknown cleaner name: {cleaner_name}")

        cleaner_pos = self.cleaner_positions[cleaner_name]
        cleaner_load = self.cleaner_loads[cleaner_name]

        if cleaner_pos == self.phone_pos and cleaner_load > 0:
            self.release_cleaner_target(cleaner_name)
            self.drop_garbage(cleaner_name)
            return

        if cleaner_load >= 2:
            self.release_cleaner_target(cleaner_name)
            self.move_robot_towards(
                cleaner_name,
                self.phone_pos,
            )
            return

        if cleaner_pos in self.dirty_tiles:
            self.pickup_garbage(cleaner_name)
            return

        target = self.assign_cleaner_target(cleaner_name)

        if target is not None:
            self.move_cleaner_to_target(cleaner_name)
            return

        if cleaner_load > 0:
            self.release_cleaner_target(cleaner_name)
            self.move_robot_towards(
                cleaner_name,
                self.phone_pos,
            )
            return

    # ASCII visualization
    def render_ascii(self) -> None:
        for y in range(self.height):
            row = []

            for x in range(self.width):
                pos = (x, y)

                if pos in self.walls:
                    row.append("#")
                elif pos == self.nurse_pos and pos == self.patient_pos:
                    row.append("NH")
                elif pos == self.nurse_pos and pos == self.medicine_pos:
                    row.append("NM")
                elif pos == self.nurse_pos and pos == self.phone_pos:
                    row.append("NP")
                elif pos == self.nurse_pos:
                    row.append("N")
                elif pos in self.cleaner_positions.values():
                    row.append("C")
                elif pos == self.medicine_pos:
                    row.append("M")
                elif pos == self.phone_pos:
                    row.append("P")
                elif pos in self.dirty_tiles:
                    row.append("D")
                elif pos == self.patient_pos:
                    row.append("H")
                else:
                    row.append(".")

            print(" ".join(f"{cell:>2}" for cell in row))

        print("-" * 25)
        print(f"Nurse position: {self.nurse_pos}")
        print(f"Cleaner positions: {self.cleaner_positions}")
        print(f"Medicine position: {self.medicine_pos}")
        print(f"Phone/trash position: {self.phone_pos}")
        print(f"Patient position: {self.patient_pos}")
        print(f"Dirty tiles: {self.dirty_tiles}")
        print(f"Cleaner loads: {self.cleaner_loads}")
        print(f"Time step: {self.time_step}")
        print(f"Emergency active: {self.emergency_active}")
        print(f"Emergency start time: {self.emergency_start_time}")
        print(f"Cleanliness level: {self.cleanliness_level():.2f}")
        print(f"Nurse has medicine: {self.nurse_has_medicine}")
        print("-" * 25)

    # Matplotlib visualization
    def render_matplotlib(self):
        fig, ax = plt.subplots(figsize=(7, 7))

        # Helper function to place symbols in grid cells
        def put_symbol(pos, text):
            x, y = pos
            ax.text(
                x + 0.5,
                self.height - y - 0.5,
                text,
                ha="center",
                va="center",
                fontsize=12,
                fontweight="bold",
            )

        # Draw grid
        for x in range(self.width + 1):
            ax.plot([x, x], [0, self.height], linewidth=1)

        for y in range(self.height + 1):
            ax.plot([0, self.width], [y, y], linewidth=1)

        # Draw walls
        for (x, y) in self.walls:
            ax.add_patch(
                plt.Rectangle((x, self.height - y - 1), 1, 1, fill=True)
            )

        # Draw objects with one combined symbol per cell
        for y in range(self.height):
            for x in range(self.width):
                pos = (x, y)

                if pos in self.walls:
                    continue

                symbol = None

                if pos == self.nurse_pos and pos == self.patient_pos:
                    symbol = "NH"
                elif pos == self.nurse_pos and pos == self.medicine_pos:
                    symbol = "NM"
                elif pos == self.nurse_pos and pos == self.phone_pos:
                    symbol = "NP"
                elif pos == self.nurse_pos:
                    symbol = "N"
                elif pos in self.cleaner_positions.values() and pos in self.dirty_tiles:
                    symbol = "CD"
                elif pos in self.cleaner_positions.values():
                    symbol = "C"
                elif pos == self.medicine_pos:
                    symbol = "M"
                elif pos == self.phone_pos:
                    symbol = "P"
                elif pos == self.patient_pos:
                    symbol = "H"
                elif pos in self.dirty_tiles:
                    symbol = "D"

                if symbol is not None:
                    put_symbol(pos, symbol)

        ax.set_xlim(0, self.width)
        ax.set_ylim(0, self.height)
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])

        plt.title("Hospital Environment")
        plt.show()

if __name__ == "__main__":
    env = HospitalEnv(num_cleaners=3, seed=7)

    print("Initial environment:")
    env.render_ascii()

    print("\n=== Integrated Hospital Simulation Test ===")

    for step in range(100):
        print(f"\nStep {step}")

        # Update dynamic environment events:
        # patient movement, emergency generation, and new garbage.
        env.step_environment(garbage_interval=5)

        # Nurse acts autonomously.
        env.nurse_step()

        # Cleaning robots act autonomously.
        for cleaner_name in list(env.cleaner_positions.keys()):
            env.cleaner_step(cleaner_name)

        env.render_ascii()

        # Stronger completion condition:
        # all dirty tiles are gone and all garbage has been delivered to trash.
        cleaning_finished = (
            not env.dirty_tiles
            and all(load == 0 for load in env.cleaner_loads.values())
        )

        nurse_finished = (
            not env.nurse_has_medicine
            and env.nurse_pos == env.patient_pos
        )

        if cleaning_finished and nurse_finished and not env.emergency_active:
            print("Integrated mission completed.")
            break

    print("\nNurse perception:")
    print(env.perceive(env.nurse_pos))

    print("\nCleaner1 perception:")
    print(env.perceive(env.cleaner_positions["cleaner1"]))

    env.render_matplotlib()
