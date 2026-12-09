
import math
import numpy as np
import imageio.v2 as imageio
from PIL import Image, ImageDraw

# Video settings
WIDTH = 720
HEIGHT = 1280
FPS = 24
DURATION = 45
TOTAL_FRAMES = FPS * DURATION

OUTPUT = "final.mp4"

def make_frame(frame_number):
    img = Image.new("RGB", (WIDTH, HEIGHT), (8, 8, 25))
    draw = ImageDraw.Draw(img)

    cx = WIDTH // 2
    cy = HEIGHT // 2

    t = frame_number / TOTAL_FRAMES

    # Colorful hypnotic rings
    for ring in range(32):
        radius = 35 + ring * 17
        rotation = t * math.pi * 2

        color = (
            int(120 + 100 * math.sin(rotation + ring * 0.25)),
            int(120 + 100 * math.sin(rotation + ring * 0.25 + 2)),
            int(120 + 100 * math.sin(rotation + ring * 0.25 + 4))
        )

        points = []

        for i in range(180):
            angle = (i / 180) * math.pi * 2

            wave = 8 * math.sin(
                angle * 6 + rotation * 3 + ring * 0.2
            )

            r = radius + wave

            x = cx + r * math.cos(angle + rotation)
            y = cy + r * math.sin(angle + rotation)

            points.append((x, y))

        draw.line(points + [points[0]], fill=color, width=3)

    # Pulsating center
    pulse = 35 + 12 * math.sin(t * math.pi * 8)

    draw.ellipse(
        (cx-pulse, cy-pulse, cx+pulse, cy+pulse),
        fill=(255, 210, 80)
    )

    return np.array(img)

def main():
    print("Creating 45-second satisfying video...")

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
                print(f"Progress: {frame}/{TOTAL_FRAMES}")

    finally:
        writer.close()

    print("Video created:", OUTPUT)

if __name__ == "__main__":
    main()
