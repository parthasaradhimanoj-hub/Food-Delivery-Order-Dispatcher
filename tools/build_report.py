"""Build docs/Project_Report.pdf from the real project output and diagrams.

Usage (from the repository root):
    python tools/build_report.py

Requires: reportlab, pypdf (see requirements-dev.txt).
"""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    HRFlowable,
    Image,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    XPreformatted,
)

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "Project_Report.pdf"
SHOTS = ROOT / "screenshots" / "application_screenshots"
DIAGRAMS = ROOT / "docs" / "diagrams"

PAGE_WIDTH, PAGE_HEIGHT = A4
MARGIN_X = 1.9 * cm
CONTENT_WIDTH = PAGE_WIDTH - 2 * MARGIN_X

NAVY = colors.HexColor("#12355b")
BLUE = colors.HexColor("#1f4e79")
LIGHT_BLUE = colors.HexColor("#eef4fb")
GREY = colors.HexColor("#5b6b7c")
RULE = colors.HexColor("#c9d3df")
GREEN_DARK = colors.HexColor("#1b5e20")
GREEN_BG = colors.HexColor("#e6f4ea")

# ---------------------------------------------------------------------------
# Fonts (embedded so the PDF looks the same on any machine)
# ---------------------------------------------------------------------------
FONT_DIR = Path(r"C:\Windows\Fonts")
pdfmetrics.registerFont(TTFont("ReportSans", str(FONT_DIR / "arial.ttf")))
pdfmetrics.registerFont(TTFont("ReportSans-Bold", str(FONT_DIR / "arialbd.ttf")))
pdfmetrics.registerFont(TTFont("ReportSans-Italic", str(FONT_DIR / "ariali.ttf")))
pdfmetrics.registerFont(TTFont("ReportSans-BoldItalic", str(FONT_DIR / "arialbi.ttf")))
pdfmetrics.registerFont(TTFont("ReportMono", str(FONT_DIR / "consola.ttf")))
pdfmetrics.registerFontFamily(
    "ReportSans",
    normal="ReportSans",
    bold="ReportSans-Bold",
    italic="ReportSans-Italic",
    boldItalic="ReportSans-BoldItalic",
)

# ---------------------------------------------------------------------------
# Styles
# ---------------------------------------------------------------------------
BASE = getSampleStyleSheet()

STYLES = {
    "body": ParagraphStyle(
        "Body",
        parent=BASE["BodyText"],
        fontName="ReportSans",
        fontSize=9.2,
        leading=12.4,
        alignment=TA_JUSTIFY,
        spaceAfter=3.5,
    ),
    "body_small": ParagraphStyle(
        "BodySmall",
        parent=BASE["BodyText"],
        fontName="ReportSans",
        fontSize=8.5,
        leading=11.3,
        alignment=TA_JUSTIFY,
        spaceAfter=3,
    ),
    "bullet": ParagraphStyle(
        "Bullet",
        parent=BASE["BodyText"],
        fontName="ReportSans",
        fontSize=9.1,
        leading=12.0,
        leftIndent=14,
        bulletIndent=3,
        spaceAfter=1.6,
        alignment=TA_LEFT,
    ),
    "h1": ParagraphStyle(
        "H1",
        parent=BASE["Heading1"],
        fontName="ReportSans-Bold",
        fontSize=13.6,
        leading=16,
        textColor=NAVY,
        spaceBefore=8,
        spaceAfter=3,
        keepWithNext=True,
    ),
    "h2": ParagraphStyle(
        "H2",
        parent=BASE["Heading2"],
        fontName="ReportSans-Bold",
        fontSize=10.4,
        leading=12.6,
        textColor=BLUE,
        spaceBefore=6,
        spaceAfter=2,
        keepWithNext=True,
    ),
    "title_kicker": ParagraphStyle(
        "Kicker",
        fontName="ReportSans-Bold",
        fontSize=9,
        leading=12,
        textColor=colors.white,
        alignment=TA_CENTER,
    ),
    "title": ParagraphStyle(
        "TitleX",
        fontName="ReportSans-Bold",
        fontSize=27,
        leading=32,
        textColor=NAVY,
        alignment=TA_CENTER,
        spaceBefore=14,
        spaceAfter=4,
    ),
    "subtitle": ParagraphStyle(
        "Subtitle",
        fontName="ReportSans-Italic",
        fontSize=11.2,
        leading=15,
        textColor=GREY,
        alignment=TA_CENTER,
        spaceAfter=10,
    ),
    "caption": ParagraphStyle(
        "Caption",
        fontName="ReportSans-Italic",
        fontSize=7.7,
        leading=10,
        textColor=GREY,
        alignment=TA_CENTER,
        spaceBefore=2,
        spaceAfter=7,
    ),
    "code": ParagraphStyle(
        "Code",
        fontName="ReportMono",
        fontSize=7.1,
        leading=9.1,
        textColor=colors.HexColor("#1f2933"),
        alignment=TA_LEFT,
    ),
    "cell": ParagraphStyle(
        "Cell",
        fontName="ReportSans",
        fontSize=7.0,
        leading=8.6,
        textColor=colors.HexColor("#1f2933"),
        alignment=TA_LEFT,
    ),
    "cell_header": ParagraphStyle(
        "CellHeader",
        fontName="ReportSans-Bold",
        fontSize=7.0,
        leading=8.6,
        textColor=colors.white,
        alignment=TA_LEFT,
    ),
    "fact_label": ParagraphStyle(
        "FactLabel",
        fontName="ReportSans-Bold",
        fontSize=8.4,
        leading=11,
        textColor=NAVY,
    ),
    "fact_value": ParagraphStyle(
        "FactValue",
        fontName="ReportSans",
        fontSize=8.4,
        leading=11,
        textColor=colors.HexColor("#243b53"),
    ),
}


def p(text, style="body"):
    return Paragraph(text, STYLES[style])


def bullets(items):
    return [Paragraph(item, STYLES["bullet"], bulletText="\u2022") for item in items]


def image(path, width_cm):
    image_flowable = Image(str(path))
    ratio = image_flowable.imageHeight / image_flowable.imageWidth
    image_flowable.drawWidth = width_cm * cm
    image_flowable.drawHeight = width_cm * cm * ratio
    image_flowable.hAlign = "CENTER"
    return image_flowable


def caption(text):
    return p(text, "caption")


def figure(path, width_cm, caption_text):
    """Keep an image and its caption on the same page."""
    return KeepTogether([image(path, width_cm), caption(caption_text)])


def make_table(rows, widths, header=True, font_size=None, padding=2.8):
    data = []
    for row_index, row in enumerate(rows):
        style = "cell_header" if (header and row_index == 0) else "cell"
        data.append([Paragraph(str(cell), STYLES[style]) for cell in row])

    table = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    commands = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#b8c4d2")),
        ("LEFTPADDING", (0, 0), (-1, -1), 3.5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3.5),
        ("TOPPADDING", (0, 0), (-1, -1), padding),
        ("BOTTOMPADDING", (0, 0), (-1, -1), padding),
    ]
    if header:
        commands += [
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f5f8fc")]),
        ]
    else:
        commands += [("BACKGROUND", (0, 0), (-1, -1), colors.white)]
    table.setStyle(TableStyle(commands))
    return table


def code_block(source):
    preformatted = XPreformatted(source.strip("\n"), STYLES["code"])
    table = Table([[preformatted]], colWidths=[CONTENT_WIDTH])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f6f8fa")),
                ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#d0d7de")),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return table


class NumberedCanvas(canvas.Canvas):
    """Canvas that writes 'Page X of Y' once the total page count is known."""

    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_footer(total_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def _draw_footer(self, total_pages):
        self.saveState()
        self.setStrokeColor(RULE)
        self.setLineWidth(0.6)
        self.line(MARGIN_X, 1.32 * cm, PAGE_WIDTH - MARGIN_X, 1.32 * cm)
        self.setFont("ReportSans", 7.4)
        self.setFillColor(GREY)
        self.drawString(
            MARGIN_X,
            0.92 * cm,
            "Food Delivery Order Dispatcher  |  Queue (FIFO) Micro-Project",
        )
        self.drawRightString(
            PAGE_WIDTH - MARGIN_X,
            0.92 * cm,
            "Page {0} of {1}".format(self._pageNumber, total_pages),
        )
        self.restoreState()


def title_page():
    story = []

    band = Table(
        [[Paragraph("MICRO-PROJECT REPORT  |  DATA STRUCTURES USING PYTHON 3", STYLES["title_kicker"])]],
        colWidths=[CONTENT_WIDTH],
    )
    band.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), NAVY),
                ("TOPPADDING", (0, 0), (-1, -1), 9),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
            ]
        )
    )
    story.append(band)
    story.append(p("Food Delivery<br/>Order Dispatcher", "title"))
    story.append(
        p(
            "A menu-driven console application that dispatches orders fairly<br/>"
            "using a manually implemented Queue (First-In, First-Out)",
            "subtitle",
        )
    )
    story.append(HRFlowable(width="100%", thickness=1.1, color=NAVY, spaceAfter=12))

    info_rows = [
        ["Student Name", "____________________________________________"],
        ["Roll Number", "____________________________________________"],
        ["Class / Division", "____________________________________________"],
        ["Course", "Data Structures and Algorithms (Python 3)"],
        ["Project Guide", "____________________________________________"],
        ["Academic Year", "2026-27"],
    ]
    info = Table(
        [
            [Paragraph(label, STYLES["fact_label"]), Paragraph(value, STYLES["fact_value"])]
            for label, value in info_rows
        ],
        colWidths=[4.2 * cm, CONTENT_WIDTH - 4.2 * cm],
    )
    info.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#dde5ee")),
                ("TOPPADDING", (0, 0), (-1, -1), 4.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
                ("LEFTPADDING", (0, 0), (-1, -1), 2),
            ]
        )
    )
    story.append(info)
    story.append(Spacer(1, 10))

    abstract = Table(
        [
            [
                p(
                    "<b>Abstract.</b> This project implements a console-based Food Delivery Order "
                    "Dispatcher in Python 3. Pending orders are stored in a singly linked queue written "
                    "from scratch, so dispatch always follows First-In, First-Out (FIFO). The menu supports "
                    "adding, dispatching, searching, displaying and counting orders, with validation for empty "
                    "queues, duplicate IDs and malformed fields. Correctness was verified with 32 automated tests.",
                    "body_small",
                )
            ]
        ],
        colWidths=[CONTENT_WIDTH],
    )
    abstract.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BLUE),
                ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#b9cde5")),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    story.append(abstract)

    story.append(p("Problem Statement", "h1"))
    story.append(
        p(
            "Food-delivery services receive orders continuously, but only a limited number of riders are "
            "available at any moment. Without an explicit rule, an order that arrived earlier can be assigned "
            "later than a newer one, which is unfair and impossible to justify to the customer. Tracking the "
            "waiting list by hand makes the problem worse: order IDs can be duplicated, queued orders can be "
            "forgotten, and there is no reliable way to state which order is next.",
        )
    )
    story.append(
        p(
            "The project solves this by storing every pending order in a <b>queue</b> and always dispatching "
            "the order at the <b>front</b>. The first valid order accepted is therefore the first order assigned "
            "to the next available rider, and the waiting position of every other order is unambiguous.",
        )
    )

    glance_rows = [
        ["Language", "Python 3.8+ (tested with Python 3.12.10)"],
        ["Central data structure", "Queue (FIFO) - singly linked nodes, implemented manually"],
        ["Menu operations", "Add, dispatch, search, display, pending count, exit"],
        ["Verification", "32 automated unit and integration tests - 32 passing"],
        ["Runtime dependencies", "None (Python standard library only)"],
    ]
    story.append(Spacer(1, 4))
    story.append(
        make_table(
            [["Project at a glance", ""]] + glance_rows,
            [4.4 * cm, CONTENT_WIDTH - 4.4 * cm],
        )
    )
    return story


def introduction():
    story = [p("1. Introduction and Objectives", "h1")]
    story.append(
        p(
            "Queues appear wherever work must be handled in arrival order: a printer processing jobs, a ticket "
            "counter serving customers, or a restaurant assigning orders to riders. The queue is therefore one of "
            "the first data structures studied in a Data Structures course, but its behaviour is easiest to "
            "understand when it is built from nodes and used by a real application rather than only drawn on paper.",
        )
    )
    story.append(
        p(
            "This project uses queueing to model the waiting line of a food-delivery service. The purpose is "
            "twofold: to demonstrate a genuine, manually coded FIFO queue, and to show that the same queue can "
            "support a small but complete application with validation, searching and reporting. No database, "
            "network service or external library is involved, so the queue remains the central component.",
        )
    )
    story.append(p("1.1 Objectives", "h2"))
    story.extend(
        bullets(
            [
                "Provide a menu-driven program that keeps running until the user selects Exit.",
                "Implement the Queue data structure manually using nodes, without using a built-in queue, deque or list as the queue itself.",
                "Demonstrate enqueue, dequeue, peek (front), traversal and linear search with clearly visible FIFO behaviour.",
                "Dispatch the oldest pending order first and update that order's status to Dispatched.",
                "Reject invalid menu choices, invalid or duplicate order IDs, blank fields and operations on an empty queue without crashing.",
                "Verify the queue and the application with repeatable automated tests, and document the results honestly.",
            ]
        )
    )
    story.append(p("1.2 Scope", "h2"))
    story.append(
        p(
            "The application is an in-memory console simulation. Orders exist only while the program is running; "
            "closing the program clears the queue. Rider identities, payments, authentication, maps and databases "
            "are outside the scope of this micro-project.",
        )
    )

    story.append(p("2. Data Structure and Methodology", "h1"))
    story.append(p("2.1 Queue and the FIFO principle", "h2"))
    story.append(
        p(
            "A <b>queue</b> is a linear data structure in which insertion happens at one end (the <b>rear</b>) and "
            "removal happens at the other end (the <b>front</b>). This gives <b>First-In, First-Out (FIFO)</b> "
            "behaviour: the element that has waited longest leaves first. In this project, Order 101 is enqueued "
            "before Order 102, which is enqueued before Order 103. A rider becoming available triggers a dequeue, "
            "so Order 101 is dispatched first, then 102, then 103. Order 102 can never overtake Order 101 because "
            "no operation removes a node from the middle or rear of the queue.",
        )
    )

    story.append(p("2.2 Operations and time complexity", "h2"))
    operation_rows = [
        ["Operation", "Queue method", "What it does", "Time"],
        ["Enqueue", "enqueue(order)", "Adds a new node after the rear and moves rear", "O(1)"],
        ["Dequeue", "dequeue()", "Removes the front node and moves front", "O(1)"],
        ["Peek / front", "peek()", "Returns the front order without removing it", "O(1)"],
        ["Is empty", "is_empty()", "True when the queue holds no orders", "O(1)"],
        ["Size", "size", "Number of orders currently waiting", "O(1)"],
        ["Traverse", "traverse()", "Returns all orders from front to rear", "O(n)"],
        ["Search", "search(order_id)", "Finds an order and its 1-based position", "O(n)"],
    ]
    story.append(make_table(operation_rows, [2.3 * cm, 4.1 * cm, 8.1 * cm, 1.5 * cm]))
    story.append(Spacer(1, 5))

    story.append(
        p(
            "<b>Why a linked queue instead of a Python list?</b> A list can append in O(1), but removing the first "
            "element with <font name='ReportMono' size='8'>list.pop(0)</font> shifts every remaining element, which is "
            "O(n). Python's <font name='ReportMono' size='8'>collections.deque</font> solves that, but using it would "
            "replace the data structure the project is meant to demonstrate. A singly linked queue stores an explicit "
            "<b>front</b> and <b>rear</b> pointer, so both enqueue and dequeue are O(1), and every pointer movement "
            "can be explained during evaluation. The extra memory for one pointer per order is a fair trade.",
        )
    )
    story.append(
        figure(
            DIAGRAMS / "fifo_queue.png",
            13.8,
            "Figure 1: The linked queue used in the project. Dequeue removes at the front; enqueue adds at the rear.",
        )
    )
    return story


def methodology():
    story = [p("2.3 How the queue is used in dispatching", "h2")]
    story.append(
        p(
            "Each <b>Order</b> object stores an order ID, customer name, food description, delivery address, "
            "status and creation time. The application wraps every order in a <b>Node</b>, and the "
            "<b>OrderQueue</b> keeps pointers to the first and last node. The mapping between the real-world "
            "workflow and the queue operations is direct:",
        )
    )
    workflow_rows = [
        ["Real-world action", "Application step", "Queue operation"],
        ["A customer places an order", "Validate fields and reject duplicate IDs, then add the new order", "enqueue at rear"],
        ["A rider becomes available", "Remove the oldest order, mark it Dispatched, print the receipt", "dequeue from front"],
        ["Dispatcher asks who is next", "Read the first order without changing the queue", "peek"],
        ["Dispatcher reviews the waiting list", "Walk from front to rear and print a table", "traverse"],
        ["Dispatcher looks up an order", "Walk from front until the ID matches; report its position", "search"],
    ]
    story.append(make_table(workflow_rows, [5.0 * cm, 9.2 * cm, 2.8 * cm]))
    story.append(Spacer(1, 6))
    story.append(
        p(
            "The status field makes the dispatch visible. A newly created order starts as <b>Pending</b>; "
            "<font name='ReportMono' size='8'>mark_dispatched()</font> changes it to <b>Dispatched</b> immediately "
            "after dequeue. Dispatched orders are no longer in the queue, so a search only reports pending orders.",
        )
    )

    story.append(p("2.4 System workflow", "h2"))
    story.append(
        p(
            "The program runs one main loop. It displays the menu, reads a choice, validates it and executes the "
            "matching operation. Choices 1-5 return to the menu after completing; choice 6 ends the loop. Invalid "
            "choices produce an error and return to the menu, so a typing mistake never terminates the program. "
            "The flowchart below shows this control flow.",
        )
    )
    story.append(
        figure(
            DIAGRAMS / "flowchart.png",
            10.6,
            "Figure 2: Program workflow. The menu repeats until the user selects Exit; invalid choices loop back with an error.",
        )
    )
    return story


def implementation():
    story = [p("3. Implementation", "h1")]
    story.append(
        p(
            "The application is written in Python 3 and runs in a terminal. It uses only the standard library: "
            "<font name='ReportMono' size='8'>datetime</font> for the order timestamp, <font name='ReportMono' size='8'>"
            "unittest</font> and <font name='ReportMono' size='8'>unittest.mock</font> for testing. The code is split "
            "into three responsibilities so that the data structure can be tested without the menu, and the menu can "
            "be tested without a real keyboard.",
        )
    )
    story.append(
        figure(
            DIAGRAMS / "architecture.png",
            13.6,
            "Figure 3: System architecture. main.py handles interaction, order.py holds and validates data, and "
            "queue_structure.py implements the FIFO queue.",
        )
    )

    file_rows = [
        ["File", "Responsibility"],
        ["queue_structure.py", "Node class and OrderQueue: enqueue, dequeue, peek, is_empty, size, traverse, search."],
        ["order.py", "Order model plus validation functions for IDs, names, food descriptions and addresses."],
        ["main.py", "OrderDispatcherApp: banner, menu loop, the five operations and all user-facing messages."],
        ["test_project.py", "32 unittest cases covering the queue, validation and full menu flows."],
    ]
    story.append(make_table(file_rows, [3.6 * cm, CONTENT_WIDTH - 3.6 * cm], padding=2.8))
    story.append(Spacer(1, 5))

    story.append(p("3.1 Key methods", "h2"))
    method_rows = [
        ["Method", "Layer", "Behaviour"],
        ["run()", "main.py", "Prints the banner, shows the menu repeatedly and dispatches to the chosen handler."],
        ["add_order()", "main.py", "Collects validated fields, rejects duplicate IDs, then calls enqueue."],
        ["dispatch_order()", "main.py", "Rejects an empty queue; otherwise dequeues, marks Dispatched and prints details."],
        ["search_order()", "main.py", "Uses the queue's linear search and prints the order or a not-found message."],
        ["display_pending_orders()", "main.py", "Traverses the queue and prints a positional table without removing orders."],
        ["enqueue() / dequeue()", "queue_structure.py", "O(1) insertion at the rear and removal from the front."],
        ["search()", "queue_structure.py", "Returns (order, position) or (None, -1) after walking front to rear."],
    ]
    story.append(make_table(method_rows, [4.0 * cm, 3.2 * cm, CONTENT_WIDTH - 7.2 * cm], padding=2.6))
    story.append(Spacer(1, 6))

    story.append(p("3.2 Core queue code", "h2"))
    story.append(
        code_block(
            """
def enqueue(self, order):
    new_node = Node(order)
    if self._rear is None:          # queue was empty
        self._front = new_node
        self._rear = new_node
    else:
        self._rear.next = new_node  # link old rear to new node
        self._rear = new_node       # move rear forward
    self._size += 1

def dequeue(self):
    if self.is_empty():
        raise IndexError("Cannot dequeue: the queue is empty.")
    node = self._front
    self._front = node.next         # move front to the next node
    if self._front is None:         # queue just became empty
        self._rear = None
    node.next = None
    self._size -= 1
    return node.order
"""
        )
    )
    story.append(Spacer(1, 5))
    story.append(
        p(
            "<b>Validation.</b> IDs must be digits only between 1 and 999999. Duplicate IDs are detected with the "
            "queue's own search before insertion. Customer names must start with a letter and may contain letters, "
            "spaces, apostrophes, hyphens and dots. The food description (3-120 characters) and address (5-120 "
            "characters) must contain at least one letter. Every prompt accepts <b>cancel</b>, which aborts the "
            "operation with no side effects. Invalid menu choices, empty-queue operations and end-of-input are "
            "handled in the menu loop rather than by crashing.",
        )
    )
    return story


def testing():
    story = [p("4. Testing and Results", "h1")]
    story.append(
        p(
            "Testing used Python's built-in <b>unittest</b> framework. Queue internals and validation rules are "
            "tested directly, while the complete menu flow is tested by replacing keyboard input with scripted "
            "answers and capturing everything the program prints. This makes the tests repeatable and lets them "
            "assert on user-visible behaviour. The suite is run with:",
        )
    )
    story.append(
        code_block("python -m unittest -v test_project.py")
    )
    story.append(Spacer(1, 8))

    result_banner = Table(
        [
            [
                p("<b>32 tests executed</b>", "body_small"),
                p("<b>32 passed</b>", "body_small"),
                p("<b>0 failed</b>", "body_small"),
                p("<b>Ran 32 tests in 0.007s - OK</b>", "body_small"),
            ]
        ],
        colWidths=[CONTENT_WIDTH / 4.0] * 4,
    )
    result_banner.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), GREEN_BG),
                ("BOX", (0, 0), (-1, -1), 0.7, colors.HexColor("#8fc99a")),
                ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#b7ddbf")),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(result_banner)
    story.append(Spacer(1, 7))

    test_rows = [
        ["ID", "Test scenario", "Input (summary)", "Expected result", "Actual result", "Status"],
        ["TC-01", "Add order", "Menu 1, ID 101, valid fields", "Order queued; size 1", "Order #101 added; size 1", "PASS"],
        ["TC-02", "Display pending", "Add 101, 102, 103; menu 4", "Rows in FIFO order; total 3", "Rows 101, 102, 103; total 3", "PASS"],
        ["TC-03", "Dispatch FIFO", "Add 3 orders; dispatch x3", "101, then 102, then 103", "101, 102, 103; status Dispatched", "PASS"],
        ["TC-04", "Empty dispatch", "Menu 2 on empty queue", "Friendly message; no crash", "No pending orders message; size 0", "PASS"],
        ["TC-05", "Search found", "Add 3; search 102", "Found at position 2 of 3", "Found; position 2 of 3", "PASS"],
        ["TC-06", "Search missing", "Search ID 999", "Not-found message", "Not found; queue unchanged", "PASS"],
        ["TC-07", "Duplicate ID", "Add 101 twice", "Second add rejected", "Rejected at position 1; size 1", "PASS"],
        ["TC-08", "Invalid menu", "abc, 0, 9, blank", "Error; menu repeats", "Error each time; 4 messages", "PASS"],
        ["TC-09", "Invalid ID", "abc, 0, then 101", "Errors, then accepted", "2 errors, then success", "PASS"],
        ["TC-10", "Blank fields", "Blank name/food/address", "Errors; re-prompt", "Errors; valid values accepted", "PASS"],
        ["TC-11", "Cancel entry", "Type cancel while adding", "No order queued", "Cancelled; size 0", "PASS"],
        ["TC-12", "Count and peek", "Add 3; menu 5", "Count 3; next #101", "Count 3; next #101", "PASS"],
        ["TC-13", "Queue reuse", "Enqueue, dequeue, enqueue", "FIFO preserved", "New order at front; FIFO held", "PASS"],
        ["TC-14", "End of input", "Close input at menu", "Graceful exit", "Exit message; no traceback", "PASS"],
    ]
    widths = [1.15 * cm, 2.55 * cm, 4.0 * cm, 3.8 * cm, 4.1 * cm, 1.6 * cm]
    story.append(make_table(test_rows, widths, padding=2.0))
    story.append(
        caption(
            "Representative executed test cases. Full details are in docs/Test_Cases.md; raw output is in "
            "docs/test_run_output.txt."
        )
    )

    story.append(
        p(
            "Additional queue-level tests verify that dequeue and peek on an empty queue raise IndexError, that "
            "traversal does not modify the queue, that search positions update after a dispatch, and that the queue "
            "can be reused after becoming empty. Validation tests cover blank, too short, non-numeric, zero, "
            "negative, decimal and duplicate values.",
        )
    )
    story.append(
        figure(
            SHOTS / "08_unit_test_results.png",
            10.8,
            "Figure 4: Tail of the real test run - 32 tests, all passing. Source: docs/test_run_output.txt.",
        )
    )

    story.append(p("4.1 Application screenshots", "h2"))
    story.append(
        figure(
            SHOTS / "02_display_pending_orders.png",
            11.2,
            "Figure 5: Pending orders displayed in FIFO order. Source: docs/transcripts/01_add_and_display.txt.",
        )
    )
    return story


def conclusion():
    story = []
    story.append(
        figure(
            SHOTS / "09_dispatch_first_order.png",
            12.4,
            "Figure 6: The first dispatch returns order 101, the oldest order. "
            "Source: docs/transcripts/02_dispatch_fifo.txt.",
        )
    )

    story.append(p("5. Conclusion and Future Enhancements", "h1"))
    story.append(
        p(
            "The project delivers a complete, working Food Delivery Order Dispatcher. Pending orders are stored in "
            "a queue that is implemented manually with nodes and front/rear pointers. Every dispatch removes the "
            "order that arrived first, which was verified both by unit tests on the queue and by scripted end-to-end "
            "sessions. The application remains stable under invalid menu choices, malformed fields, duplicate IDs, "
            "empty-queue operations and interrupted input. All 32 automated tests pass, and the README, test "
            "documentation, screenshots and this report describe the same implementation.",
        )
    )
    story.append(
        p(
            "The main learning outcome was understanding why pointer bookkeeping matters. Keeping a rear pointer "
            "turns enqueue into a constant-time operation, while clearing the rear when the last node is removed "
            "prevents a stale pointer from corrupting later insertions. Separating the queue, the order model and "
            "the menu also showed that a data structure is much easier to test when it does not depend on "
            "input() or print(). Writing the tests first exposed edge cases such as queue reuse and duplicate IDs "
            "that manual clicking would have missed.",
        )
    )
    story.append(p("5.1 Future enhancements", "h2"))
    story.extend(
        bullets(
            [
                "Persist orders and dispatch history to a file or SQLite so they survive a restart.",
                "Track multiple riders and assign each dispatched order to the first available rider.",
                "Add an express/priority queue for urgent orders while retaining FIFO within each priority.",
                "Estimate delivery time from distance and display it with the dispatch receipt.",
                "Provide a Tkinter or web interface, and export daily dispatch reports to CSV.",
            ]
        )
    )
    story.append(p("References", "h2"))
    story.extend(
        bullets(
            [
                "Cormen, T. H., Leiserson, C. E., Rivest, R. L. and Stein, C., <i>Introduction to Algorithms</i>, 3rd ed., MIT Press, 2009 (Chapter 10: Elementary Data Structures).",
                "Python Software Foundation, <i>The Python 3 Tutorial and Standard Library Reference</i>, https://docs.python.org/3/.",
                "Python Software Foundation, <i>unittest - Unit testing framework</i>, https://docs.python.org/3/library/unittest.html.",
            ]
        )
    )
    story.append(Spacer(1, 6))
    story.append(
        p(
            "<b>Reproducibility.</b> The application source, tests, captured transcripts, diagrams and report generator "
            "are included in the repository. Running <font name='ReportMono' size='8'>python -m unittest -v test_project.py</font> "
            "reproduces the results reported here.",
            "body_small",
        )
    )
    return story


def build():
    document = BaseDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        leftMargin=MARGIN_X,
        rightMargin=MARGIN_X,
        topMargin=1.55 * cm,
        bottomMargin=1.75 * cm,
        title="Food Delivery Order Dispatcher - Micro-Project Report",
        author="Data Structures and Algorithms Micro-Project",
        subject="Queue (FIFO) implementation and food delivery order dispatching",
    )
    frame = Frame(
        document.leftMargin,
        document.bottomMargin,
        document.width,
        document.height,
        id="normal",
        leftPadding=0,
        rightPadding=0,
        topPadding=0,
        bottomPadding=0,
    )
    document.addPageTemplates([PageTemplate(id="main", frames=[frame])])

    story = []
    story.extend(title_page())
    story.append(PageBreak())
    story.extend(introduction())
    story.extend(methodology())
    story.extend(implementation())
    story.extend(testing())
    story.extend(conclusion())

    document.build(story, canvasmaker=NumberedCanvas)
    return OUTPUT


if __name__ == "__main__":
    path = build()
    print("Wrote {0}".format(path.relative_to(ROOT)))
