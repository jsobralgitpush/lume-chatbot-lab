import json
from shared.data import orders, tickets

def chat(run, sid, question):
    route = run.ask("Routing · LLM", """Classify an online store support request.
Reply YES for any question about orders, delivery, returns, discounts or coupons.
Reply NO for unrelated topics. Answer only YES or NO.""", question, 6)
    if not route.upper().startswith("YES"):
        return run.finish("The router could not identify a question the store can answer.")
    data = {"orders": run.measure("Orders · SQLite", orders, sid),
            "support": run.measure("Support · JSON", tickets, sid)}
    answer = run.ask("Answer · LLM", """Answer the customer in English in at most two sentences.
Use only the records below. If information is missing, say there is no record.
Do not invent dates, discounts or codes. The store accepts returns within 30 days of delivery.
days_since_delivery means days since delivery. Data: """ +
                     json.dumps(data, ensure_ascii=False), question, 160)
    return run.finish(answer or "The model returned an empty answer.")
