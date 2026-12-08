# Screenshots

This folder contains the visual evidence used in the README and the project report.

## Important: these are genuine outputs

The PNG files in `application_screenshots/` are terminal-style renderings of **real output**
printed by the application. The text was captured by running the actual `OrderDispatcherApp`
with scripted answers (`tools/capture_demo.py`) and saved first to `docs/transcripts/*.txt`.
`tools/make_screenshots.py` then renders those transcripts as PNG images. Nothing was typed
by hand and no output was invented.

The source transcripts are included in the repository so the images can be audited:

| Image | Transcript |
|---|---|
| `01_menu_and_add_order.png` | `docs/transcripts/01_add_and_display.txt` |
| `02_display_pending_orders.png` | `docs/transcripts/01_add_and_display.txt` |
| `03_dispatch_fifo.png` | `docs/transcripts/02_dispatch_fifo.txt` |
| `04_search_order.png` | `docs/transcripts/03_search_order.txt` |
| `05_invalid_menu_choice.png` | `docs/transcripts/04_input_validation.txt` |
| `06_field_validation_and_duplicate.png` | `docs/transcripts/04_input_validation.txt` |
| `07_empty_queue_handling.png` | `docs/transcripts/05_empty_queue.txt` |
| `08_unit_test_results.png` | `docs/test_run_output.txt` |
| `09_dispatch_first_order.png` | `docs/transcripts/02_dispatch_fifo.txt` |

## Regenerating the images

From the repository root:

```bash
python tools/capture_demo.py
python tools/make_screenshots.py
```

This requires Pillow (`pip install -r requirements-dev.txt`).

## Taking your own screenshots (optional)

You may prefer screenshots of your own terminal window:

1. Run `python main.py` in Windows Terminal, PowerShell or VS Code's terminal.
2. Use `Win + Shift + S` (Snipping Tool) to capture the window.
3. Save the image in this folder with a descriptive name.
4. Keep the honest, captured output; do not edit the text.
