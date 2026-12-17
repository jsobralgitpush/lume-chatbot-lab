from concurrent.futures import ThreadPoolExecutor
from shared.data import orders, tickets


def evidence(rows, ticket):
    facts = {"policy": "The store accepts returns within 30 days of delivery.",
             "discount": ticket or "I couldn't find a discount or coupon on file for you."}
    if not rows:
        facts["status"] = facts["return"] = "I couldn't find any orders for this customer."
        return facts
    order = rows[0]
    days = order["days_since_delivery"]
    ref = f"#{order['id']}"
    age = "" if days is None else f" {days} days ago"
    facts["status"] = f"Order {ref} ({order['product']}) — {order['status']}{age}."
    if days is None:
        decision = "hasn't been delivered yet. The 30-day return window starts on delivery."
    elif days <= 30:
        decision = f"was delivered {days} days ago and is within the 30-day return window."
    else:
        decision = f"was delivered {days} days ago and is outside the 30-day return window."
    facts["return"] = f"Order {ref} {decision}"
    return facts


def chat(run, sid, question):
    with ThreadPoolExecutor(2) as pool:
        sql = pool.submit(run.measure, "Orders · SQLite", orders, sid)
        history = pool.submit(run.measure, "Support · JSON", tickets, sid)
        facts = run.measure("Store rules", evidence, sql.result(), history.result())
    options = {"1":"status","2":"discount","3":"return","4":"policy"}
    selection = run.ask("Evidence selection · LLM", """Select relevant evidence IDs for an online shop. Return ONLY numbers separated by commas.
1 = order status / location (including missing order)
2 = discount or coupon
3 = return eligibility for my order
4 = general return policy
0 = unanswerable, other topics, or exact dates (no delivery dates available)
Examples:
Where is my purchase? -> 1
What is my coupon? -> 2
When will it arrive? -> 0
Can I return it? -> 3
How long is the return window? -> 4
My delivery and discount? -> 1,2
Evidence:\n""" + "\n".join(f"{i}: {facts[k]}" for i,k in options.items()), question, 10)
    keys = [options.get(k.strip()) for k in selection.split(",")]
    if not all(k in facts for k in keys):
        return run.finish("I don't have enough information to answer. Could you rephrase?")
    return run.finish(" ".join(dict.fromkeys(facts[k] for k in keys)))
