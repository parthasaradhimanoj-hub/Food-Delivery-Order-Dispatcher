"""Generate the queue diagram, architecture diagram and flowchart for the report.

Usage (from the repository root):
    python tools/make_diagrams.py
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "docs" / "diagrams"

ARIAL = r"C:\Windows\Fonts\arial.ttf"
ARIAL_BOLD = r"C:\Windows\Fonts\arialbd.ttf"

BORDER = "#2f3b52"
TEXT = "#14213d"
BLUE = "#e8f0fe"
GREEN = "#e6f4ea"
YELLOW = "#fff4e5"
PURPLE = "#f3e8ff"
RED = "#c62828"
ARROW = "#37474f"


def font(size, bold=False):
    try:
        return ImageFont.truetype(ARIAL_BOLD if bold else ARIAL, size)
    except OSError:
        return ImageFont.load_default()


def centred_text(draw, box, text, fnt, fill=TEXT):
    x0, y0, x1, y1 = box
    draw.multiline_text(
        ((x0 + x1) / 2, (y0 + y1) / 2),
        text,
        font=fnt,
        fill=fill,
        anchor="mm",
        align="center",
        spacing=6,
    )


def arrow(draw, start, end, label=None, label_font=None, colour=ARROW, width=4):
    draw.line([start, end], fill=colour, width=width)
    # Arrow head
    import math

    angle = math.atan2(end[1] - start[1], end[0] - start[0])
    length = 14
    for offset in (0.45, -0.45):
        draw.line(
            [
                end,
                (
                    end[0] - length * math.cos(angle - offset),
                    end[1] - length * math.sin(angle - offset),
                ),
            ],
            fill=colour,
            width=width,
        )
    if label and label_font:
        mx = (start[0] + end[0]) / 2
        my = (start[1] + end[1]) / 2
        draw.text((mx, my - 16), label, font=label_font, fill=colour, anchor="mm")


def polyline_arrow(draw, points, colour=ARROW, width=4):
    draw.line(points, fill=colour, width=width, joint="curve")
    arrow(draw, points[-2], points[-1], colour=colour, width=width)


def rounded_box(draw, box, fill, radius=18, outline=BORDER, width=3):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def make_queue_diagram():
    width, height = 1500, 560
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)

    title_font = font(34, bold=True)
    label_font = font(22)
    small_font = font(20)
    node_title = font(24, bold=True)

    draw.text((width / 2, 40), "Queue (FIFO) - linked node representation", font=title_font, fill=TEXT, anchor="mm")

    boxes = [
        (150, "Order 101\nFRONT (peek)"),
        (620, "Order 102\npending"),
        (1090, "Order 103\nREAR (last)"),
    ]

    for x, label in boxes:
        rounded_box(draw, (x, 190, x + 260, 340), BLUE)
        draw.text((x + 130, 250), label.split("\n")[0], font=node_title, fill=TEXT, anchor="mm")
        draw.text((x + 130, 292), label.split("\n")[1], font=small_font, fill="#4a5568", anchor="mm")

    # Links between nodes.
    arrow(draw, (410, 265), (620, 265))
    arrow(draw, (880, 265), (1090, 265))

    # None terminator.
    draw.text((1385, 265), "None", font=small_font, fill="#6b7280", anchor="lm")

    # Dequeue annotation above the front.
    draw.line([(280, 190), (280, 120)], fill=RED, width=5)
    arrow(draw, (280, 120), (280, 175), colour=RED, width=5)
    draw.text((300, 120), "dequeue() removes the FRONT", font=label_font, fill=RED, anchor="lm")

    # Enqueue annotation below the rear.
    draw.line([(1220, 340), (1220, 425)], fill="#2e7d32", width=5)
    arrow(draw, (1220, 425), (1220, 348), colour="#2e7d32", width=5)
    draw.text((1220, 455), "enqueue() adds at the REAR", font=label_font, fill="#2e7d32", anchor="mm")

    draw.text(
        (width / 2, 510),
        "The first order to enter is always the first order to leave: First In, First Out.",
        font=small_font,
        fill="#4a5568",
        anchor="mm",
    )

    path = OUTPUT_DIR / "fifo_queue.png"
    image.save(path)
    return path


def make_architecture_diagram():
    width, height = 1500, 760
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)

    title_font = font(34, bold=True)
    head_font = font(26, bold=True)
    body_font = font(21)

    draw.text((width / 2, 42), "System architecture", font=title_font, fill=TEXT, anchor="mm")

    # main.py
    rounded_box(draw, (70, 120, 570, 300), PURPLE)
    draw.text((320, 165), "main.py", font=head_font, fill=TEXT, anchor="mm")
    draw.text(
        (320, 215),
        "OrderDispatcherApp\nmenu loop, operations, input validation",
        font=body_font,
        fill="#3c366b",
        anchor="mm",
        align="center",
        spacing=8,
    )

    # order.py
    rounded_box(draw, (70, 430, 570, 610), YELLOW)
    draw.text((320, 475), "order.py", font=head_font, fill=TEXT, anchor="mm")
    draw.text(
        (320, 525),
        "Order model\nfield validation rules",
        font=body_font,
        fill="#7a4a00",
        anchor="mm",
        align="center",
        spacing=8,
    )

    # queue_structure.py
    rounded_box(draw, (830, 120, 1420, 310), GREEN)
    draw.text((1125, 165), "queue_structure.py", font=head_font, fill=TEXT, anchor="mm")
    draw.text(
        (1125, 220),
        "OrderQueue (manual linked queue)\nfront, rear, size\nenqueue / dequeue / peek / search",
        font=body_font,
        fill="#1b5e20",
        anchor="mm",
        align="center",
        spacing=8,
    )

    # Node chain
    rounded_box(draw, (830, 430, 1420, 610), BLUE)
    draw.text((1125, 475), "Node chain", font=head_font, fill=TEXT, anchor="mm")
    draw.text(
        (1125, 530),
        "Order 101  ->  Order 102  ->  Order 103\nfront                                      rear",
        font=body_font,
        fill="#1a365d",
        anchor="mm",
        align="center",
        spacing=8,
    )

    arrow(draw, (570, 210), (830, 210), "calls queue operations", body_font)
    arrow(draw, (570, 520), (830, 520), "each Order is stored", body_font)
    arrow(draw, (1125, 310), (1125, 430), "", body_font)

    draw.text(
        (width / 2, 700),
        "The queue is the central component: no built-in queue or deque is used.",
        font=body_font,
        fill="#4a5568",
        anchor="mm",
    )

    path = OUTPUT_DIR / "architecture.png"
    image.save(path)
    return path


def make_flowchart():
    width, height = 1500, 1120
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)

    title_font = font(34, bold=True)
    node_font = font(22)
    small_font = font(20)

    draw.text((width / 2, 40), "Program workflow", font=title_font, fill=TEXT, anchor="mm")

    def oval(box, text, fill=GREEN):
        draw.ellipse(box, fill=fill, outline=BORDER, width=3)
        centred_text(draw, box, text, node_font)

    def rect(box, text, fill=BLUE):
        rounded_box(draw, box, fill)
        centred_text(draw, box, text, node_font)

    def diamond(cx, cy, half_w, half_h, text, fill=YELLOW):
        points = [(cx, cy - half_h), (cx + half_w, cy), (cx, cy + half_h), (cx - half_w, cy)]
        draw.polygon(points, fill=fill, outline=BORDER, width=3)
        centred_text(draw, (cx - half_w, cy - half_h, cx + half_w, cy + half_h), text, node_font)

    # Nodes
    oval((620, 85, 880, 160), "Start")
    rect((520, 205, 980, 295), "Display the main menu")
    rect((520, 340, 980, 420), "Read the user's choice")
    diamond(750, 505, 210, 68, "Choice is\n1 - 6 ?")
    diamond(750, 675, 210, 68, "Choice == 6 ?\n(Exit)")
    rect((480, 790, 1020, 900), "Execute the selected operation\nenqueue / dequeue / search /\ntraverse / peek")
    oval((620, 970, 880, 1045), "End", fill="#fce8e6")
    rect((1210, 465, 1450, 560), "Show an\nerror message", fill="#fce8e6")

    # Arrows
    arrow(draw, (750, 160), (750, 205))
    arrow(draw, (750, 295), (750, 340))
    arrow(draw, (750, 420), (750, 437))
    arrow(draw, (750, 573), (750, 607))
    draw.text((765, 592), "Yes", font=small_font, fill=ARROW)
    arrow(draw, (960, 505), (1210, 505))
    draw.text((1075, 485), "No", font=small_font, fill=ARROW, anchor="mm")
    polyline_arrow(draw, [(1330, 465), (1330, 250), (980, 250)])

    # The operation box receives control from the left-hand exit of the decision.
    polyline_arrow(draw, [(540, 675), (440, 675), (440, 830), (480, 830)])
    draw.text((485, 655), "No", font=small_font, fill=ARROW)

    polyline_arrow(draw, [(960, 675), (1100, 675), (1100, 1008), (880, 1008)])
    draw.text((1015, 655), "Yes", font=small_font, fill=ARROW)

    # Loop from operation back to the menu.
    polyline_arrow(draw, [(520, 900), (400, 900), (400, 250), (520, 250)])

    draw.text(
        (300, 750),
        "loop until\nthe user exits",
        font=small_font,
        fill="#6b7280",
        anchor="mm",
        align="center",
    )

    path = OUTPUT_DIR / "flowchart.png"
    image.save(path)
    return path


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for function in (make_queue_diagram, make_architecture_diagram, make_flowchart):
        print("Wrote {0}".format(function().relative_to(ROOT)))


if __name__ == "__main__":
    main()
