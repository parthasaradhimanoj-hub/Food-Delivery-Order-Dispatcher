# Test Case Documentation

**Project:** Food Delivery Order Dispatcher
**Test framework:** Python `unittest` (standard library)
**Command used:** `python -m unittest -v test_project.py`
**Environment:** Python 3.12.10 on Windows
**Result:** 32 tests executed, 32 passed, 0 failed (`Ran 32 tests in 0.007s — OK`)
**Raw evidence:** [`test_run_output.txt`](test_run_output.txt)

Every result below comes from the executed suite, not from manual guessing. The
"Actual result" column records the assertion outcome and the observed message.

## 1. How to reproduce

```bash
cd Food-Delivery-Order-Dispatcher
python -m unittest -v test_project.py
```

## 2. Application-level test cases

| ID | Test method | Scenario | Input | Expected output | Actual output | Status |
|---|---|---|---|---|---|---|
| TC-01 | `test_add_order_through_menu` | Add one valid order | `1`, `101`, `Aarav Sharma`, `2x Paneer Wrap`, `12 MG Road, Pune`, `6` | Success message; queue size 1; front = 101 | `[SUCCESS] Order #101 added to the queue.`; size 1; front 101 | PASS |
| TC-02 | `test_display_pending_orders_shows_all_rows_in_fifo_order` | Display multiple orders | Add 101, 102, 103 → `4` | All three rows, 101 before 102 before 103; total 3 | Table contained all rows in FIFO order; `Total pending orders: 3` | PASS |
| TC-03 | `test_dispatch_orders_in_fifo_order_and_updates_status` | Dispatch in FIFO order | Add 101, 102, 103 → `2`, `2`, `2` | 101, then 102, then 103; status Dispatched | Dispatch order was 101 → 102 → 103; `Status : Dispatched`; queue empty | PASS |
| TC-04 | `test_dispatch_from_empty_queue_is_handled` | Dispatch when nothing is pending | `2` on empty queue | Friendly message, no crash, size 0 | `[INFO] There are no pending orders to dispatch.`; size 0 | PASS |
| TC-05 | `test_search_finds_existing_order_and_reports_position` | Search existing order | Add 3 → search `102` | Found at position 2 of 3, details shown, queue unchanged | `[FOUND] Order #102 is pending at position 2 of 3.`; size still 3 | PASS |
| TC-06 | `test_search_reports_missing_order` | Search non-existing order | Add 3 → search `999` | Not-found message; queue unchanged | `[NOT FOUND] No pending order with ID 999...`; size still 3 | PASS |
| TC-07 | `test_duplicate_order_id_is_rejected` | Duplicate ID | Add 101, then add 101 again | Rejection message; no second order | `Order ID 101 already exists in the pending queue (position 1)`; size 1 | PASS |
| TC-08 | `test_invalid_menu_choices_are_rejected_then_exit_works` | Invalid menu selections | `abc`, `0`, `9`, empty, then `6` | Four errors, then clean exit | Four `is not a valid choice` messages; goodbye message shown | PASS |
| TC-09 | `test_invalid_order_id_is_rejected_then_reprompted` | Invalid order IDs | `abc`, `0`, then `101` + valid fields | Two errors, then order added | `digits only` error, range error, then `[SUCCESS]` | PASS |
| TC-10 | `test_blank_customer_name_is_rejected_then_reprompted` | Blank customer name | Blank, then `Aarav Sharma` | Error, re-prompt, final name accepted | `Customer name cannot be empty.`; stored name `Aarav Sharma` | PASS |
| TC-11 | `test_blank_food_and_address_are_rejected` | Blank food and address | Blank values, then valid values | Both errors, valid values accepted | Both `cannot be empty` messages; valid data stored | PASS |
| TC-12 | `test_cancel_aborts_add_order_without_side_effects` | Cancel data entry | `1`, `cancel` | Operation cancelled; queue stays empty | `[INFO] Add order cancelled. No order was queued.`; size 0 | PASS |
| TC-13 | `test_total_pending_reports_count_and_front_order` | Count and peek | Add 3 → `5` | Count 3; front #101; FIFO reminder | `Pending orders in queue: 3`; `Next order to dispatch (front): #101 - Aarav Sharma` | PASS |
| TC-14 | `test_end_of_input_exits_without_crashing` | End of input / Ctrl+C | No further input | Graceful exit, no traceback | `[INFO] Input closed. Exiting the dispatcher.` | PASS |

## 3. Queue-level test cases

| ID | Test method | Scenario | Expected result | Actual result | Status |
|---|---|---|---|---|---|
| TC-15 | `test_enqueue_increases_size_and_sets_front` | Enqueue two orders | Size 2; front is 101; not empty | Size 2; peek 101; `is_empty()` False | PASS |
| TC-16 | `test_dequeue_returns_orders_in_fifo_order` | Dequeue three orders | 101, 102, 103; queue empty | Exactly 101 → 102 → 103; size 0 | PASS |
| TC-17 | `test_peek_does_not_remove_the_front_order` | Peek twice | Same object returned; size unchanged | Same object; size 2 | PASS |
| TC-18 | `test_dequeue_on_empty_queue_raises_index_error` | Dequeue empty queue | `IndexError` raised | `IndexError` raised | PASS |
| TC-19 | `test_peek_on_empty_queue_raises_index_error` | Peek empty queue | `IndexError` raised | `IndexError` raised | PASS |
| TC-20 | `test_queue_can_be_reused_after_becoming_empty` | Empty then enqueue again | New order becomes front; size 1 | Order 202 returned by dequeue | PASS |
| TC-21 | `test_interleaved_enqueue_dequeue_keeps_fifo_order` | Mixed operations | 101, 102, 103 still leave in order | Dispatch order 101, 102, 103 | PASS |
| TC-22 | `test_traverse_returns_orders_without_removing_them` | Traverse three orders | List 101, 102, 103; size still 3 | Matched; non-destructive | PASS |
| TC-23 | `test_search_returns_order_and_one_based_position` | Search second order | Order 102 at position 2 | Matched | PASS |
| TC-24 | `test_search_position_updates_after_dispatch` | Search after a dispatch | Order 102 at position 1 | Matched | PASS |
| TC-25 | `test_search_for_missing_order_returns_none_and_minus_one` | Search unknown ID | `(None, -1)` | Matched | PASS |
| TC-26 | `test_node_stores_order_and_next_pointer` | Create a node | Stores order; `next` is None | Matched | PASS |

## 4. Validation-level test cases

| ID | Test method | Scenario | Expected result | Actual result | Status |
|---|---|---|---|---|---|
| TC-27 | `test_valid_order_ids_are_accepted` | `"101"`, `" 42 "` | 101, 42 | Matched | PASS |
| TC-28 | `test_invalid_order_ids_are_rejected` | `""`, `abc`, `0`, `-5`, `1.5`, `+7`, `10 20` | `ValidationError` for each | All seven rejected | PASS |
| TC-29 | `test_valid_customer_names_are_accepted` | `Aarav Sharma`, `O'Brien`, `Mary-Jane D.` | Accepted and trimmed | Matched | PASS |
| TC-30 | `test_invalid_customer_names_are_rejected` | `""`, `A`, `R2D2`, `123`, `!@#$` | `ValidationError` for each | All five rejected | PASS |
| TC-31 | `test_food_description_and_address_are_validated` | Short/blank values | Rejected; valid values accepted | Matched | PASS |
| TC-32 | `test_order_starts_pending_and_can_be_dispatched` | Create then dispatch an order | Status Pending → Dispatched | Matched | PASS |

## 5. Coverage summary

| Area | Tests | Passed |
|---|---:|---:|
| Menu operations (add, dispatch, search, display, count) | 14 | 14 |
| Queue internals (enqueue, dequeue, peek, traverse, search, node) | 12 | 12 |
| Field validation and status transitions | 6 | 6 |
| **Total** | **32** | **32** |

Edge cases explicitly covered: empty queue dispatch, empty queue peek, empty queue display, queue reuse after empty, duplicate ID, non-numeric ID, zero/negative/overflow ID, blank and too-short fields, invalid name characters, menu input out of range, cancel during entry, and end of input.
