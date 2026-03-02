#!/usr/bin/env python3
"""Create a simple microphone icon"""
from PIL import Image, ImageDraw

# Create a 512x512 image with transparent background
size = 512
img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)

# Draw a simple microphone shape
center_x = size // 2
center_y = size // 2

# Microphone body (rounded rectangle)
mic_width = 120
mic_height = 180
mic_top = center_y - 120
mic_left = center_x - mic_width // 2
mic_right = center_x + mic_width // 2
mic_bottom = mic_top + mic_height

# Draw microphone capsule
draw.rounded_rectangle(
    [(mic_left, mic_top), (mic_right, mic_bottom)],
    radius=60,
    fill=(50, 50, 50, 255),
    outline=(30, 30, 30, 255),
    width=8
)

# Draw microphone grid lines
for i in range(4):
    y = mic_top + 40 + i * 30
    draw.line([(mic_left + 20, y), (mic_right - 20, y)], fill=(80, 80, 80, 255), width=4)

# Draw microphone stand arc
arc_top = mic_bottom - 20
arc_bottom = arc_top + 100
arc_left = mic_left - 40
arc_right = mic_right + 40
draw.arc([(arc_left, arc_top), (arc_right, arc_bottom)], start=0, end=180, fill=(50, 50, 50, 255), width=12)

# Draw microphone stand vertical line
stand_top = arc_top + 50
stand_bottom = stand_top + 60
draw.line([(center_x, stand_top), (center_x, stand_bottom)], fill=(50, 50, 50, 255), width=12)

# Draw microphone base
base_width = 100
base_height = 20
base_left = center_x - base_width // 2
base_right = center_x + base_width // 2
base_top = stand_bottom
base_bottom = base_top + base_height
draw.rounded_rectangle(
    [(base_left, base_top), (base_right, base_bottom)],
    radius=10,
    fill=(50, 50, 50, 255),
    outline=(30, 30, 30, 255),
    width=6
)

# Save the icon
img.save('mic_icon.png', 'PNG')
print("✅ Icon created: mic_icon.png")
