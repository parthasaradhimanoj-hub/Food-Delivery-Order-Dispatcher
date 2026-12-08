"""Render terminal-style screenshots from the real captured transcripts.

The images contain only text that the application actually printed. Long
sessions are excerpted; the complete output remains in docs/transcripts/.

Usage (from the repository root):
    python tools/make_screenshots.py
"""

import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "screenshots" / "application_screenshots"

FONT_REGULAR = r"C:\Windows\Fonts\consola.ttf"
FONT_BOLD = r"C:\Windows\Fonts\consolab.ttf"

WIDTH = 1040
PADDING_X = 26
PADDING_TOP = 22
CHROME_HEIGHT = 40
FOOTER_HEIGHT = 34
FONT_SIZE = 15
LINE_HEIGHT = 21
MAX_CHARS = 112

BACKGROUND = "#0c0c0c"
CHROME = "#2b2b2b"
TEXT = "#d4d4d4"
DIM = "#7f7f7f"
CYAN = "#56b6c2"
GREEN = "#7ee787"
RED = "#ff7b72"
YELLOW = "#e3b341"
ORANGE = "#ffa657"

SHOTS = [
    (
        "01_menu_and_add_order.png",
        "docs/transcripts/01_add_and_display.txt",
        5,
        33,
    ),
    (
        "02_display_pending_orders.png",
        "docs/transcripts/01_add_and_display.txt",
        88,
        100,
    ),
    (
        "03_dispatch_fifo.png",
        "docs/transcripts/02_dispatch_fifo.txt",
        88,
        125,
    ),
    (
        "04_search_order.png",
        "docs/transcripts/03_search_order.txt",
        88,
        119,
    ),
    (
        "09_dispatch_first_order.png",
        "docs/transcripts/02_dispatch_fifo.txt",
        88,
        102,
    ),
    (
        "05_invalid_menu_choice.png",
        "docs/transcripts/04_input_validation.txt",
        19,
        33,
    ),
    (
        "06_field_validation_and_duplicate.png",
        "docs/transcripts/04_input_validation.txt",
        39,
        63,
    ),
    (
        "07_empty_queue_handling.png",
        "docs/transcripts/05_empty_queue.txt",
        19,
        55,
    ),
]


def load_font(size, bold=False):
    path = FONT_BOLD if bold else FONT_REGULAR
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def colour_for(line):
    if "[ERROR]" in line:
        return RED
    if "[SUCCESS]" in line or "[FOUND]" in line:
        return GREEN
    if "[NOT FOUND]" in line:
        return ORANGE
    if "[INFO]" in line:
        return YELLOW
    if line.startswith("$ ") or line.startswith("# "):
        return DIM
    stripped = line.strip()
    if stripped and (set(stripped) <= {"=", "-"} and len(stripped) >= 10):
        return CYAN
    if stripped.isupper() and len(stripped) > 3:
        return CYAN
    return TEXT


def wrap_line(line, font, draw, max_width):
    """Wrap a long console line so no text leaves the terminal window."""
    if draw.textlength(line, font=font) <= max_width:
        return [line]

    wrapper = textwrap.TextWrapper(
        width=MAX_CHARS, subsequent_indent="    ", break_long_words=True
    )
    return wrapper.wrap(line) or [""]


def render_terminal(lines, output_path, source_label):
    body_font = load_font(FONT_SIZE)
    bold_font = load_font(FONT_SIZE, bold=True)
    title_font = load_font(13)
    footer_font = load_font(11)

    measure = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    max_text_width = WIDTH - 2 * PADDING_X
    rendered_lines = []

    for line in lines:
        for piece in wrap_line(line.rstrip(), body_font, measure, max_text_width):
            rendered_lines.append(piece)

    body_height = len(rendered_lines) * LINE_HEIGHT
    height = CHROME_HEIGHT + PADDING_TOP + body_height + FOOTER_HEIGHT + 14

    image = Image.new("RGB", (WIDTH, height), BACKGROUND)
    draw = ImageDraw.Draw(image)

    # Window title bar with three traffic-light dots.
    draw.rectangle([0, 0, WIDTH, CHROME_HEIGHT], fill=CHROME)
    for index, colour in enumerate(("#ff5f56", "#ffbd2e", "#27c93f")):
        cx = 22 + index * 22
        draw.ellipse([cx - 6, 14, cx + 6, 26], fill=colour)
    title = "Command Prompt  -  python main.py"
    title_width = draw.textlength(title, font=title_font)
    draw.text(
        ((WIDTH - title_width) / 2, 13), title, font=title_font, fill="#c8c8c8"
    )

    y = CHROME_HEIGHT + PADDING_TOP
    for line in rendered_lines:
        font = bold_font if "[ERROR]" in line else body_font
        draw.text((PADDING_X, y), line, font=font, fill=colour_for(line))
        y += LINE_HEIGHT

    footer = "Real program output - scripted run. Source: {0}".format(source_label)
    draw.text(
        (PADDING_X, height - FOOTER_HEIGHT + 8),
        footer,
        font=footer_font,
        fill="#8a8a8a",
    )

    image.save(output_path)
    return output_path


def excerpt(path, start, end):
    lines = path.read_text(encoding="utf-8").splitlines()
    return lines[start - 1:end]


def render_test_summary():
    """Render the tail of the real unittest run as test evidence."""
    source = ROOT / "docs" / "test_run_output.txt"
    lines = source.read_text(encoding="utf-8").splitlines()
    tail = [line for line in lines if line.strip()][-13:]
    body = ["$ python -m unittest -v test_project.py", ""] + tail
    return render_terminal(
        body,
        OUTPUT_DIR / "08_unit_test_results.png",
        "docs/test_run_output.txt (tail)",
    )


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for filename, transcript, start, end in SHOTS:
        source_path = ROOT / transcript
        lines = excerpt(source_path, start, end)
        output = render_terminal(
            lines, OUTPUT_DIR / filename, transcript.replace("\\", "/")
        )
        print("Wrote {0}".format(output.relative_to(ROOT)))

    output = render_test_summary()
    print("Wrote {0}".format(output.relative_to(ROOT)))


if __name__ == "__main__":
    main()
