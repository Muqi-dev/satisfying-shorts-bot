
import math
import random
import secrets
import numpy as np
import imageio.v2 as imageio
from PIL import Image, ImageDraw

# VIDEO SETTINGS
WIDTH = 720
HEIGHT = 1280
FPS = 24
DURATION = 45
TOTAL_FRAMES = FPS * DURATION

OUTPUT = "final.mp4"

# New random design on every run
seed = secrets.randbelow(1000000000)
rng = random.Random(seed)

MODE = rng.choice(["rings", "spiral", "orbits", "flower"])

PALETTES = [
    [(255, 70, 100), (255, 190, 60), (100, 220, 255)],
    [(180, 80, 255), (50, 220, 200), (255, 100, 180)],
    [(50, 220, 120), (255, 220, 50), (70, 150, 255)],
    [(255, 100, 40), (255, 50, 180), (120, 100, 255)],
    [(50, 200, 255), (100, 255, 150), (255, 220, 100)]
]

COLORS = rng.choice(PALETTES)
BACKGROUND = rng.choice([
    (5, 5, 20),
    (12, 5, 25),
    (3, 15, 25),
    (20, 5, 15)
])

CX = WIDTH // 2
CY = HEIGHT // 2

ROTATION_SPEED = rng.uniform(0.5, 1.5)
WAVE_SIZE = rng.uniform(3, 9)
PHASE = rng.uniform(0, math.pi * 2)

def color_at(index):
    return COLORS[index % len(COLORS)]


def draw_rings(draw, t):
    # All rings stay inside the frame
    for ring in range(21):
        radius = 28 + ring * 12
        points = []

        rotation = t * ROTATION_SPEED + PHASE

        for i in range(120):
            angle = i * math.pi * 2 / 120

            wave = WAVE_SIZE * math.sin(
                angle * rng_wave_frequency[ring]
                + rotation * 3
                + ring * 0.2
            )

            r = radius + wave

            x = CX + r * math.cos(angle + rotation)
            y = CY + r * math.sin(angle + rotation)

            points.append((x, y))

        draw.line(
            points + [points[0]],
            fill=color_at(ring),
            width=3
        )


def draw_spiral(draw, t):
    rotation = t * ROTATION_SPEED + PHASE

    for arm in range(8):
        points = []

        for i in range(180):
            progress = i / 179
            radius = 15 + progress * 280

            angle = (
                progress * math.pi * 8
                + arm * math.pi / 4
                + rotation
            )

            x = CX + radius * math.cos(angle)
            y = CY + radius * math.sin(angle)

            points.append((x, y))

        draw.line(
            points,
            fill=color_at(arm),
            width=5
        )


def draw_orbits(draw, t):
    rotation = t * ROTATION_SPEED + PHASE

    for orbit in range(1, 12):
        radius = orbit * 24

        draw.ellipse(
            (
                CX-radius,
                CY-radius,
                CX+radius,
                CY+radius
            ),
            outline=color_at(orbit),
            width=2
        )

        for dot in range(4):
            angle = (
                rotation * (1 + orbit * 0.04)
                + dot * math.pi / 2
                + orbit * 0.2
            )

            x = CX + radius * math.cos(angle)
            y = CY + radius * math.sin(angle)

            size = 5 + orbit * 0.4

            draw.ellipse(
                (
                    x-size,
                    y-size,
                    x+size,
                    y+size
                ),
                fill=color_at(orbit + dot)
            )


def draw_flower(draw, t):
    rotation = t * ROTATION_SPEED + PHASE

    for layer in range(7):
        radius = 35 + layer * 35
        points = []

        for i in range(240):
            angle = i * math.pi * 2 / 240

            wave = 18 * math.sin(
                angle * 12 + rotation * 2 + layer
            )

            r = radius + wave

            x = CX + r * math.cos(angle + rotation)
            y = CY + r * math.sin(angle + rotation)

            points.append((x, y))

        draw.line(
            points + [points[0]],
            fill=color_at(layer),
            width=4
        )


# Different random wave frequency for each ring
rng_wave_frequency = [
    rng.randint(3, 9) for _ in range(21)
]


def make_frame(frame_number):
    img = Image.new(
        "RGB",
        (WIDTH, HEIGHT),
        BACKGROUND
    )

    draw = ImageDraw.Draw(img)

    t = frame_number / TOTAL_FRAMES

    if MODE == "rings":
        draw_rings(draw, t)

    elif MODE == "spiral":
        draw_spiral(draw, t)

    elif MODE == "orbits":
        draw_orbits(draw, t)

    elif MODE == "flower":
        draw_flower(draw, t)

    # Center pulse
    pulse = 16 + 8 * math.sin(
        t * math.pi * 8 + PHASE
    )

    draw.ellipse(
        (
            CX-pulse,
            CY-pulse,
            CX+pulse,
            CY+pulse
        ),
        fill=color_at(0)
    )

    return np.array(img)


def main():
    print("Creating original satisfying video...")
    print("Random seed:", seed)
    print("Design:", MODE)
    print("Duration:", DURATION, "seconds")

    writer = imageio.get_writer(
        OUTPUT,
        fps=FPS,
        codec="libx264",
        quality=8
    )

    try:
        for frame in range(TOTAL_FRAMES):
            writer.append_data(make_frame(frame))

            if frame % 120 == 0:
                print(
                    "Progress:",
                    round(frame / TOTAL_FRAMES * 100),
                    "%"
                )

    finally:
        writer.close()

    print("SUCCESS:", OUTPUT)


if __name__ == "__main__":
    main()
