"""Put the generated snake SVG inside the decorative frame.

Usage: python3 frame_snake.py <frame-template.svg> <snake.svg> <output.svg>
The template contains a <!--SNAKE--> placeholder where the snake goes.
"""
import re
import sys

frame_path, snake_path, out_path = sys.argv[1:4]

frame = open(frame_path, encoding="utf-8").read()
snake = open(snake_path, encoding="utf-8").read()

# drop any XML prolog, then size the snake to fit the 880 x 192 slot in the frame
snake = re.sub(r"^\s*<\?xml[^>]*\?>", "", snake).strip()
snake = re.sub(r'\swidth="[^"]*"', "", snake, count=1)
snake = re.sub(r'\sheight="[^"]*"', "", snake, count=1)
snake = snake.replace("<svg", '<svg width="880" height="192"', 1)

if "<!--SNAKE-->" not in frame:
    sys.exit("frame template is missing the <!--SNAKE--> placeholder")

with open(out_path, "w", encoding="utf-8") as f:
    f.write(frame.replace("<!--SNAKE-->", snake, 1))
print("framed snake written to", out_path)
