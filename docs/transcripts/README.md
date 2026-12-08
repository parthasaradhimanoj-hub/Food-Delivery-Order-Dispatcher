# Captured console transcripts

Each `.txt` file in this folder is **real program output** produced by running the exact
`OrderDispatcherApp` from `main.py`. The input was scripted by `tools/capture_demo.py` so the
session is repeatable; the script echoes each answer after its prompt to make the transcript
read like a normal console session.

| Transcript | Scenario |
|---|---|
| `01_add_and_display.txt` | Add three orders, display the pending queue, view the total |
| `02_dispatch_fifo.txt` | Add three orders, dispatch all three in FIFO order, then attempt an empty dispatch |
| `03_search_order.txt` | Search for existing order 102 and missing order 999 |
| `04_input_validation.txt` | Invalid menu choices, invalid IDs, blank fields, duplicate ID, cancel |
| `05_empty_queue.txt` | Dispatch, display and count on an empty queue |

Timestamps (`Placed`) reflect the moment the transcript was generated and will differ when you
run the program yourself. Everything else is deterministic.

Regenerate with:

```bash
python tools/capture_demo.py
```

The test-run evidence used by the report is one level up in `docs/test_run_output.txt`.
