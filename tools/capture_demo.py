"""Regenerate docs/transcripts/*.txt by running the real application.

This is an optional documentation tool, not part of the application. It feeds
scripted answers to the exact same OrderDispatcherApp used by main.py and
saves what the program printed. The typed answers are echoed after each prompt
so the transcript reads like a normal console session.

Usage (from the repository root):
    python tools/capture_demo.py
"""

import contextlib
import io
import sys
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from main import OrderDispatcherApp  # noqa: E402


ADD_THREE = [
    "1", "101", "Aarav Sharma", "2x Paneer Wrap, 1x Masala Chai", "12 MG Road, Pune",
    "1", "102", "Diya Patel", "1x Chicken Biryani", "45 Park Street, Kolkata",
    "1", "103", "Rohan Mehta", "3x Veg Momos, 1x Cold Coffee", "8 Lake View, Bengaluru",
]

SCENARIOS = {
    "01_add_and_display.txt": (
        "Adding three orders and displaying the pending queue",
        ADD_THREE + ["4", "5", "6"],
    ),
    "02_dispatch_fifo.txt": (
        "Dispatching in FIFO order, then attempting to dispatch an empty queue",
        ADD_THREE + ["2", "2", "2", "2", "4", "6"],
    ),
    "03_search_order.txt": (
        "Searching for an existing order and a missing order",
        ADD_THREE + ["3", "102", "3", "999", "6"],
    ),
    "04_input_validation.txt": (
        "Invalid menu choices, blank fields, invalid IDs and duplicate IDs",
        [
            "abc", "9",
            "1", "abc", "0", "101", "", "Aarav Sharma", "",
            "2x Paneer Wrap, 1x Masala Chai", "", "12 MG Road, Pune",
            "1", "101", "cancel",
            "6",
        ],
    ),
    "05_empty_queue.txt": (
        "Empty queue handling: dispatch, display and pending count",
        ["2", "4", "5", "6"],
    ),
}


def capture(inputs):
    """Run the app with scripted input and return its complete output."""
    app = OrderDispatcherApp()
    answers = iter(inputs)
    output = io.StringIO()

    def scripted_input(prompt=""):
        try:
            answer = next(answers)
        except StopIteration:
            raise EOFError
        # Echo the answer so the transcript matches what a user would see.
        print("{0}{1}".format(prompt, answer))
        return answer

    with mock.patch("builtins.input", side_effect=scripted_input):
        with contextlib.redirect_stdout(output):
            app.run()

    return output.getvalue()


def main():
    transcript_dir = ROOT / "docs" / "transcripts"
    transcript_dir.mkdir(parents=True, exist_ok=True)

    for filename, (description, inputs) in SCENARIOS.items():
        body = capture(inputs)
        header = (
            "$ python main.py\n"
            "# Scenario: {0}\n"
            "# Note: scripted input; this file contains real program output.\n\n"
        ).format(description)
        path = transcript_dir / filename
        path.write_text(header + body, encoding="utf-8")
        print("Wrote {0}".format(path.relative_to(ROOT)))


if __name__ == "__main__":
    main()
