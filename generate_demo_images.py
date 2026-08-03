from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle

from hospital_env import HospitalEnv


OUTPUT_DIR = Path("images")

COLORS = {
    "floor": "#f8fafc",
    "grid": "#cbd5e1",
    "wall": "#334155",
    "medicine": "#3b82f6",
    "phone": "#8b5cf6",
    "patient": "#ef4444",
    "dirty": "#f59e0b",
    "nurse": "#dc2626",
    "cleaner": "#16a34a",
}


def draw_environment(
    env,
    title,
    subtitle,
    output_name,
    *,
    include_agents=True,
    include_dirty=True,
):
    fig, ax = plt.subplots(figsize=(8.5, 8))

    for y in range(env.height):
        for x in range(env.width):
            position = (x, y)
            color = COLORS["floor"]

            if position in env.walls:
                color = COLORS["wall"]
            elif include_dirty and position in env.dirty_tiles:
                color = COLORS["dirty"]

            ax.add_patch(
                Rectangle(
                    (x, y),
                    1,
                    1,
                    facecolor=color,
                    edgecolor=COLORS["grid"],
                    linewidth=1,
                )
            )

    def label_cell(position, text, color, text_color="white"):
        x, y = position
        ax.add_patch(
            Rectangle(
                (x + 0.12, y + 0.12),
                0.76,
                0.76,
                facecolor=color,
                edgecolor="white",
                linewidth=1.5,
                zorder=3,
            )
        )
        ax.text(
            x + 0.5,
            y + 0.5,
            text,
            ha="center",
            va="center",
            color=text_color,
            fontsize=9,
            fontweight="bold",
            zorder=4,
        )

    label_cell(env.medicine_pos, "MED", COLORS["medicine"])
    label_cell(env.phone_pos, "PHONE\n+ BIN", COLORS["phone"])
    label_cell(env.patient_pos, "PATIENT", COLORS["patient"])

    if include_agents:
        for index, (cleaner_name, position) in enumerate(
            env.cleaner_positions.items(),
            start=1,
        ):
            x, y = position
            ax.scatter(
                x + 0.5,
                y + 0.5,
                s=620,
                color=COLORS["cleaner"],
                edgecolor="white",
                linewidth=2,
                zorder=5,
            )
            ax.text(
                x + 0.5,
                y + 0.5,
                f"C{index}",
                ha="center",
                va="center",
                color="white",
                fontsize=9,
                fontweight="bold",
                zorder=6,
            )

        nurse_x, nurse_y = env.nurse_pos
        nurse_label = "N✓" if env.nurse_pos == env.patient_pos else "N"

        ax.scatter(
            nurse_x + 0.5,
            nurse_y + 0.5,
            s=700,
            color=COLORS["nurse"],
            edgecolor="white",
            linewidth=2,
            zorder=7,
        )
        ax.text(
            nurse_x + 0.5,
            nurse_y + 0.5,
            nurse_label,
            ha="center",
            va="center",
            color="white",
            fontsize=10,
            fontweight="bold",
            zorder=8,
        )

    ax.set_xlim(0, env.width)
    ax.set_ylim(env.height, 0)
    ax.set_aspect("equal")
    ax.set_xticks([value + 0.5 for value in range(env.width)])
    ax.set_yticks([value + 0.5 for value in range(env.height)])
    ax.set_xticklabels(range(env.width), fontsize=8)
    ax.set_yticklabels(range(env.height), fontsize=8)
    ax.tick_params(length=0)
    ax.set_xlabel("x coordinate")
    ax.set_ylabel("y coordinate")
    ax.set_title(title, fontsize=17, fontweight="bold", pad=18)

    legend_items = [
        Patch(facecolor=COLORS["wall"], label="Wall"),
        Patch(facecolor=COLORS["medicine"], label="Medicine station"),
        Patch(facecolor=COLORS["phone"], label="Phone / disposal"),
        Patch(facecolor=COLORS["patient"], label="Patient"),
    ]

    if include_dirty:
        legend_items.append(
            Patch(facecolor=COLORS["dirty"], label="Dirty tile")
        )

    if include_agents:
        legend_items.extend(
            [
                Line2D(
                    [0],
                    [0],
                    marker="o",
                    color="none",
                    markerfacecolor=COLORS["nurse"],
                    markeredgecolor="white",
                    markersize=11,
                    label="Nurse",
                ),
                Line2D(
                    [0],
                    [0],
                    marker="o",
                    color="none",
                    markerfacecolor=COLORS["cleaner"],
                    markeredgecolor="white",
                    markersize=11,
                    label="Cleaner",
                ),
            ]
        )

    ax.legend(
        handles=legend_items,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.1),
        ncol=3,
        frameon=False,
        fontsize=9,
    )

    fig.text(
        0.5,
        0.015,
        subtitle,
        ha="center",
        va="bottom",
        fontsize=10,
        color="#475569",
    )

    fig.tight_layout(rect=(0.03, 0.1, 0.97, 0.95))
    OUTPUT_DIR.mkdir(exist_ok=True)
    fig.savefig(
        OUTPUT_DIR / output_name,
        dpi=200,
        bbox_inches="tight",
        facecolor="white",
    )
    plt.close(fig)


def generate_hospital_layout():
    env = HospitalEnv(num_cleaners=3, seed=7)

    draw_environment(
        env,
        "Hospital Environment Layout",
        "Static stations and walls; the patient is shown at its initial position.",
        "hospital_layout.png",
        include_agents=False,
        include_dirty=False,
    )


def generate_medicine_delivery():
    env = HospitalEnv(num_cleaners=3, seed=7)
    action_steps = 0

    for action_steps in range(1, 121):
        env.nurse_step()

        if env.medicine_delivered:
            break

    if not env.medicine_delivered:
        raise RuntimeError("Medicine-delivery scenario did not complete.")

    draw_environment(
        env,
        "Scheduled Medicine Delivery Completed",
        (
            "The nurse found the patient through local perception and "
            f"delivered the dose in {action_steps} nurse actions."
        ),
        "medicine_delivery.png",
    )


def generate_emergency_response():
    env = HospitalEnv(num_cleaners=3, seed=7)
    env.emergency_active = True
    env.emergency_phase = "responding"
    env.emergency_start_time = env.time_step

    for _ in range(40):
        env.time_step += 1
        env.nurse_step()

        if env.emergency_phase == "waiting":
            break

    if env.emergency_phase != "waiting":
        raise RuntimeError("Emergency scenario did not reach waiting phase.")

    draw_environment(
        env,
        "Emergency Response in Progress",
        (
            "The nurse interrupted its routine goal, reached the phone, "
            "called staff and is waiting for instructions."
        ),
        "emergency_response.png",
    )


if __name__ == "__main__":
    generate_hospital_layout()
    generate_medicine_delivery()
    generate_emergency_response()

    print("Generated final demonstration images:")
    print("- images/hospital_layout.png")
    print("- images/medicine_delivery.png")
    print("- images/emergency_response.png")