# Food Delivery Order Dispatcher

**A menu-driven Python 3 console application that dispatches food-delivery orders in strict First-In, First-Out (FIFO) order using a queue implemented from scratch.**

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)
![Tests](https://img.shields.io/badge/tests-32%20passing-brightgreen)
![Data Structure](https://img.shields.io/badge/data%20structure-Queue%20(FIFO)-orange)

---

## 1. Problem Statement

Food-delivery platforms receive orders continuously, while only a limited number of riders are available at any moment. If orders are assigned arbitrarily, customers who ordered earlier may be served later, which is unfair and hard to audit.

A dispatcher therefore needs a fair, predictable rule: **the order that arrived first must be assigned to the next available rider first.** Tracking this by hand is error-prone (duplicate IDs, missed orders, unclear queue position). This project solves that problem by modelling the waiting list as a **Queue** and implementing the queue manually, so its FIFO behaviour is visible, testable and easy to explain.

## 2. Project Objectives

1. Build a working, menu-driven console application that runs until the user chooses Exit.
2. Implement the **Queue** data structure manually (linked nodes), without using `queue.Queue`, `collections.deque`, or a Python list as the queue itself.
3. Demonstrate `enqueue`, `dequeue`, `peek`, `traverse` and linear `search` on the queue.
4. Guarantee that orders are dispatched in FIFO order and that the dispatched order's status is updated.
5. Validate all normal user mistakes so the program never crashes on bad input.
6. Provide a repeatable automated test suite covering normal and edge cases.
7. Ship complete documentation: README, test cases, screenshots and a project report.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.8+ (tested on 3.12.10) | Application language |
| Python standard library | Core queue, order validation, and console CLI (`main.py`) |
| Flask 3+ | Web frontend and JSON API (`web_app.py`) |
| HTML5, CSS3, Vanilla JS | Interactive FIFO linked-queue visualizer (`templates/`, `static/`) |
| `unittest` + `unittest.mock` | Automated tests (`test_project.py` + `test_web_app.py`) |
| Node / linked list | Manual queue implementation |
| Git + GitHub | Version control and submission |

> The console application (`main.py`) needs **no external packages**. The web frontend (`web_app.py`) uses `Flask` (`pip install -r requirements.txt`). The optional scripts in `tools/` need `reportlab`, `Pillow` and `pypdf` to regenerate the report, diagrams and screenshots.

## 4. Data Structure Explanation

The core data structure is a **singly linked queue** with pointers to both ends:

```
front (head)                                        rear (tail)
    |                                                   |
    v                                                   v
+----------+      +----------+      +----------+
| Order101 | ---> | Order102 | ---> | Order103 | ---> None
+----------+      +----------+      +----------+
```

- `front` points to the oldest waiting order (the next one to be dispatched).
- `rear` points to the newest order.
- Each `Node` stores one `Order` object and a `next` pointer.
- `enqueue` links a new node after `rear` and moves `rear` forward.
- `dequeue` removes the node at `front` and moves `front` forward.
- Because both ends are tracked directly, `enqueue` and `dequeue` are **O(1)**.
- `search` walks the chain from `front` to `rear`, so it is **O(n)**.

This is a genuine manual implementation: `queue_structure.py` imports nothing and defines `Node` and `OrderQueue` itself.

### Operations and complexity

| Operation | Method | Description | Time |
|---|---|---|---|
| Enqueue | `OrderQueue.enqueue(order)` | Add an order at the rear | O(1) |
| Dequeue | `OrderQueue.dequeue()` | Remove and return the front order | O(1) |
| Peek / Front | `OrderQueue.peek()` | Read the front order without removing it | O(1) |
| Is empty | `OrderQueue.is_empty()` | Check whether the queue has no orders | O(1) |
| Size | `OrderQueue.size` | Number of waiting orders | O(1) |
| Traverse | `OrderQueue.traverse()` | Return all orders, front to rear, without removing | O(n) |
| Search | `OrderQueue.search(order_id)` | Find an order and its 1-based position | O(n) |

## 5. FIFO Principle

**FIFO = First In, First Out.** The first order added is the first order removed.

| Step | Action | Queue contents (front → rear) | Dispatched |
|---|---|---|---|
| 1 | Add order 101 | 101 | – |
| 2 | Add order 102 | 101, 102 | – |
| 3 | Add order 103 | 101, 102, 103 | – |
| 4 | Dispatch | 102, 103 | **101** |
| 5 | Dispatch | 103 | **102** |
| 6 | Dispatch | empty | **103** |

Order 102 can never overtake order 101 because `dequeue` only removes the node at `front`, and `enqueue` only adds at `rear`.

## 6. Main Features

| # | Menu option | What it does |
|---|---|---|
| 1 | **Add New Order** | Validates and enqueues a new order (unique ID, customer, food, address) |
| 2 | **Dispatch Next Order** | Dequeues the front order, marks it `Dispatched`, shows remaining count and next order |
| 3 | **Search Order** | Linear search by ID; reports the order's 1-based queue position |
| 4 | **Display Pending Orders** | Traverses the whole queue and prints a table in FIFO order |
| 5 | **View Total Pending Orders** | Shows the queue size and peeks at the next order to dispatch |
| 6 | **Exit** | Ends the menu loop cleanly |

**Input validation highlights**

- Menu choice: any non-numeric, empty or out-of-range value is rejected and the menu repeats.
- Order ID: digits only, between 1 and 999999; duplicates are rejected with the existing position.
- Customer name: non-empty, 2–50 characters, must start with a letter; letters and common punctuation only.
- Food description: 3–120 characters, must contain a letter.
- Delivery address: 5–120 characters, must contain a letter.
- Every data-entry prompt accepts `cancel`, which aborts the operation without side effects.
- Empty queue: dispatch, display and count operations all print friendly messages instead of crashing.
- `Ctrl+C` / end-of-input during the menu exits gracefully.
- The queue and `Order` validation are also tested at unit level, including queue reuse after becoming empty.

## 7. Project Folder Structure

```
Food-Delivery-Order-Dispatcher/
│
├── main.py                     # Menu loop and all console operations
├── web_app.py                  # Flask web frontend and JSON API
├── queue_structure.py          # Node + manually implemented OrderQueue
├── order.py                    # Order model and validation functions
├── test_project.py             # 32 console & queue unittest cases
├── test_web_app.py             # Flask web API integration tests
├── README.md                   # This file
├── requirements.txt            # Runtime dependencies (Flask for web_app.py)
├── requirements-dev.txt        # Optional documentation tooling
├── .gitignore
│
├── templates/
│   └── index.html              # Web console UI with live queue visualizer
│
├── static/
│   ├── styles.css              # Web UI styling
│   └── app.js                  # Frontend API calls & DOM rendering
│
├── docs/
│   ├── Project_Report.pdf      # 4–6 page academic report
│   ├── Test_Cases.md           # Test-case documentation
│   ├── test_run_output.txt     # Real captured unittest output
│   ├── stdin_smoke_test.txt    # Real piped-input run of python main.py
│   ├── diagrams/               # Queue, architecture and workflow diagrams
│   └── transcripts/            # Real captured console sessions
│
├── screenshots/
│   └── application_screenshots/
│       ├── 01_menu_and_add_order.png
│       ├── 02_display_pending_orders.png
│       ├── 03_dispatch_fifo.png
│       ├── 04_search_order.png
│       ├── 05_invalid_menu_choice.png
│       ├── 06_field_validation_and_duplicate.png
│       ├── 07_empty_queue_handling.png
│       └── 08_unit_test_results.png
│
└── tools/                      # Optional: regenerate docs/screenshots
    ├── capture_demo.py
    ├── make_screenshots.py
    ├── make_diagrams.py
    └── build_report.py
```

## 8. Installation and Execution

### Prerequisites

- Python 3.8 or newer installed (`python --version`).

### Run the application

```bash
# 1. Get the project into a folder
cd Food-Delivery-Order-Dispatcher

# 2. (Optional) create a virtual environment
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
# source .venv/bin/activate

# 3. Run the console application (no packages required)
python main.py

# 4. Or run the Flask web frontend (requires Flask)
pip install -r requirements.txt
python web_app.py
# Then open http://127.0.0.1:5000 in your browser
```

### Run the automated tests

```bash
python -m unittest -v test_project.py test_web_app.py
```

Expected final lines:

```
----------------------------------------------------------------------
Ran 32 tests in 0.007s

OK
```

### Regenerate the report / screenshots (optional)

```bash
python -m pip install -r requirements-dev.txt
python tools/make_diagrams.py
python tools/capture_demo.py
python tools/make_screenshots.py
python tools/build_report.py
```

## 9. How to Use

1. Start `python main.py`. The banner and menu appear.
2. Choose `1` and enter an order ID, customer name, food description and address.
3. Repeat to add more orders. They are placed at the rear of the queue.
4. Choose `4` to confirm the FIFO order, or `5` to see the total and next order.
5. Choose `2`: the **oldest** order is removed, marked `Dispatched`, and shown.
6. Choose `3` and type an ID to see whether it is pending and at which position.
7. Choose `6` to exit. The program also exits cleanly on `Ctrl+C`.

## 10. Sample Output

The following is real output (see `docs/transcripts/01_add_and_display.txt`):

```
==========================================
      FOOD DELIVERY ORDER DISPATCHER
==========================================
  Queue (FIFO) | Python 3 Console App
==========================================

------------------------------------------
1. Add New Order
2. Dispatch Next Order
3. Search Order
4. Display Pending Orders
5. View Total Pending Orders
6. Exit
------------------------------------------
Enter your choice: 4

------------------------------------------------------------
PENDING ORDERS (FIFO ORDER)
------------------------------------------------------------
Pos Order ID Customer           Food / Order              Delivery Address        Status
--------------------------------------------------------------------------------------------
1   101      Aarav Sharma       2x Paneer Wrap, 1x Masa.. 12 MG Road, Pune        Pending
2   102      Diya Patel         1x Chicken Biryani        45 Park Street, Kolkata Pending
3   103      Rohan Mehta        3x Veg Momos, 1x Cold C.. 8 Lake View, Bengaluru  Pending

Total pending orders: 3
Next to dispatch (front): #101 - Aarav Sharma
```

Dispatching proves the FIFO rule (`docs/transcripts/02_dispatch_fifo.txt`):

```
Enter your choice: 2

------------------------------------------------------------
DISPATCH NEXT ORDER
------------------------------------------------------------
[SUCCESS] Order dispatched to the next available rider.
  Order ID : 101
  Customer : Aarav Sharma
  Food     : 2x Paneer Wrap, 1x Masala Chai
  Address  : 12 MG Road, Pune
  Status   : Dispatched

Remaining pending orders: 2
Next in line (front): #102 - Diya Patel
```

## 11. Test Cases

All results below were produced by actually running the suite. The full raw output is in `docs/test_run_output.txt`; detailed documentation is in `docs/Test_Cases.md`.

| ID | Scenario | Input (summary) | Expected output | Actual result | Status |
|---|---|---|---|---|---|
| TC-01 | Add one order | Menu `1`, ID `101`, valid fields | "Order #101 added", queue size 1 | Matched | **PASS** |
| TC-02 | Display three pending orders | Add 101, 102, 103 → menu `4` | Table in order 101, 102, 103 | Matched | **PASS** |
| TC-03 | Dispatch follows FIFO | Add 101, 102, 103 → dispatch ×3 | 101, then 102, then 103 | Matched | **PASS** |
| TC-04 | Dispatch empty queue | Menu `2` on empty queue | Friendly info message, no crash, size 0 | Matched | **PASS** |
| TC-05 | Search existing order | Add 3 orders → search `102` | Found at position 2 of 3 | Matched | **PASS** |
| TC-06 | Search missing order | Search `999` | "[NOT FOUND]" message, queue unchanged | Matched | **PASS** |
| TC-07 | Duplicate order ID | Add 101, then add 101 again | Rejected; queue still size 1 | Matched | **PASS** |
| TC-08 | Invalid menu choice | `abc`, `0`, `9`, empty | Error each time; menu repeats | Matched | **PASS** |
| TC-09 | Invalid order ID | `abc`, `0`, then `101` | Two errors, then accepted | Matched | **PASS** |
| TC-10 | Blank required fields | Blank name/food/address | Errors, then re-prompts and accepts | Matched | **PASS** |
| TC-11 | Cancel data entry | Type `cancel` while adding | Operation cancelled, no order queued | Matched | **PASS** |
| TC-12 | Pending count and peek | Add 3 → menu `5` | Count 3; next order #101 | Matched | **PASS** |
| TC-13 | Queue reuse after empty | Enqueue, dequeue, enqueue again | New order is front; FIFO preserved | Matched | **PASS** |
| TC-14 | End of input / Ctrl+C | Close input at menu | Graceful exit message, no traceback | Matched | **PASS** |

Additional unit tests cover `dequeue`/`peek` on an empty queue raising `IndexError`, traversal being non-destructive, search positions shifting after dispatch, and every validation boundary. **32/32 tests pass.**

## 12. Screenshots

All images are PNG renderings of **actual program output** captured by `tools/capture_demo.py` (the source text is kept in `docs/transcripts/`). No screenshot content was invented.

### Main menu and adding an order

![Main menu and add order](screenshots/application_screenshots/01_menu_and_add_order.png)

### Pending orders displayed in FIFO order

![Pending orders](screenshots/application_screenshots/02_display_pending_orders.png)

### Dispatching 101, then 102, then 103

![FIFO dispatch](screenshots/application_screenshots/03_dispatch_fifo.png)

### Searching for an existing and a missing order

![Search](screenshots/application_screenshots/04_search_order.png)

### Validation and duplicate ID handling

![Validation](screenshots/application_screenshots/06_field_validation_and_duplicate.png)

### Empty queue handling

![Empty queue](screenshots/application_screenshots/07_empty_queue_handling.png)

### Automated test result

![Unit tests](screenshots/application_screenshots/08_unit_test_results.png)

## 13. Future Enhancements

These are deliberately **not** implemented, to keep the micro-project small and reliable:

1. Persist orders to a file or SQLite database so they survive restarts.
2. Multiple riders with availability tracking, and automatic assignment to the first free rider.
3. Priority orders (e.g., express delivery) using a priority queue alongside the normal queue.
4. Estimated delivery time and distance calculation.
5. Persistent storage (SQLite) so orders survive server restarts.
6. CSV export of the dispatch log and daily reports.
7. User accounts and role-based access for dispatchers and riders.

## 14. Git and GitHub Instructions

The repository folder is ready. To publish it under your own GitHub account:

```bash
# 1. Move into the project folder
cd Food-Delivery-Order-Dispatcher

# 2. Initialise Git (only once)
git init -b main

# 3. Stage and commit everything
git add .
git commit -m "Add Food Delivery Order Dispatcher with manual FIFO queue"

# 4. Create an EMPTY repository on github.com named:
#    Food-Delivery-Order-Dispatcher
#    (do not add a README there, because this repository already has one)

# 5. Connect the remote (replace YOUR-USERNAME)
git remote add origin https://github.com/YOUR-USERNAME/Food-Delivery-Order-Dispatcher.git

# 6. Push
git push -u origin main
```

Verify afterwards:

```bash
git status          # should say "nothing to commit, working tree clean"
git log --oneline   # should show your commit
git remote -v       # should show origin
```

> **Status note:** the project was built and verified locally. It has **not** been uploaded to GitHub from this environment, because no GitHub account or remote was provided. Run the commands above after replacing `YOUR-USERNAME` to complete the upload.

## 15. Project Report

The academic report is at **`docs/Project_Report.pdf`** (6 pages) and covers the problem statement, objectives, queue methodology, FIFO explanation, workflow, implementation, testing results and future enhancements.

## 16. What to Say During Evaluation (short version)

- The queue is a **linked list with front and rear pointers**; I wrote `Node` and `OrderQueue` myself in `queue_structure.py`.
- `enqueue` attaches at the rear; `dequeue` removes from the front; therefore the first order in is the first order out.
- `peek` and `display` do not modify the queue; `search` walks from front to rear and also reports the queue position.
- Duplicate IDs are checked with the queue's own search, so invalid states cannot enter the queue.
- `main.py` only handles the menu and validation; the data structure is fully separated, which is why it can be unit-tested.
- 32 automated tests pass, including empty queue, duplicate ID, invalid input, FIFO dispatch and queue reuse.

## 17. Author

**Student Name:** ____________________
**Roll Number:** ____________________
**Course:** Data Structures and Algorithms (Python 3)
**Academic Year:** 2026–27

---

*Built as a college Data Structures micro-project. The manually implemented queue is the central component; all other code exists to demonstrate and test it.*
