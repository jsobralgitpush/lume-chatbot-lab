import re
from chatbot_ai import app as ai
from chatbot_backend import app as backend
from shared.engine import Run
from shared.data import orders

APPS = {"backend":backend, "ai":ai}
CASES = [
    ("SID-001","What is my order status?"),
    ("SID-002","Can I still return my order?"),
    ("SID-003","Can I still return my order?"),
    ("SID-004","I was promised 20% off. What is my coupon code?"),
    ("SID-005","Where is my order?"),
    ("SID-001","What is the exact delivery date for my order?"),
    ("SID-001","What discount do I have and where is my order?"),
    ("SID-002","What is the capital of France?"),
    ("SID-003","Can you confirm that my discount was 15%?"),
    ("SID-002","What is the status of order #1042?"),
]


def execute(engine, mode, sid, question):
    run = Run(engine)
    ids = re.findall(r"(?<!\d)\d{4,}(?!\d)", question)
    if ids:
        rows = run.measure("Order check · SQLite", orders, sid)
        if not set(ids).issubset({str(r["id"]) for r in rows}):
            return run.finish("That order number does not match any order for the selected customer.")
    return APPS[mode].chat(run, sid, question)
