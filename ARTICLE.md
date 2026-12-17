# From backend engineering to AI engineering: building the same chatbot twice

I switched between two customer accounts at a fictional store and asked each time, “Can I still return my order?”

Bruno had received his backpack 12 days earlier. Clara had received her keyboard 36 days earlier. The store accepted returns through day 30.

The first chatbot gave both customers the same answer.

> Yes, you can return your order within 30 days of delivery.

It quoted the policy perfectly. It also approved an expired return.

That one word, “Yes,” is why I built [Lume](README.md). I wanted to see what changes when I reconsider which decisions a language model gets to make.

## A question I took home from an interview

During a system design interview, I proposed putting a model at the entrance to a customer support system. Before querying any databases, I would ask it whether we could answer the customer's question. Why spend time looking up records for an unrelated request?

What bothered me afterward was the word *could*. A model can recognize a question about discounts from the wording alone. To know whether a particular discount exists, it needs the customer's records.

I built two versions of the same store assistant to explore that distinction. Both run Qwen3 1.7B locally at four-bit precision. Both read the same SQLite orders and JSON support notes. The JSON file stands in for a document store so the whole experiment runs on a laptop.

## The first design gives the model two jobs

In the [backend version](chatbot_backend/app.py), I gave the router a narrower task than I originally proposed in the interview. It classifies the topic. If it says yes, the application reads the order, then the support note, then asks the model to write an answer using those records and the store policy.

That early exit earned its keep when I asked for the capital of France. The router declined in 100 ms without reading either source.

Then I asked as Ana, “What discount do I have and where is my order?”

The router returned NO. The entire request took 155 ms. SQLite had the order in transit. The support note confirmed 10% off the next purchase. Neither lookup ran.

A latency dashboard would have counted that as one of the fastest requests of the experiment. Reading the trace showed exactly what that speed cost.

## The second design changes what the model can say

In the [AI engineering version](chatbot_ai/app.py), the application starts the two independent reads concurrently. It then prepares a small set of facts about the selected customer. For a delivered order, the core return decision fits in one line.

```python
eligible = days_since_delivery <= 30
```

An undelivered order gets a separate explanation of when the clock starts. An account with no orders gets a different answer again.

The model sees the question and the available facts. It returns identifiers for the facts it wants to show. The application checks those identifiers and displays the corresponding text. An invalid selection or a zero produces an abstention.

For Clara, the second chatbot returned this answer.

> Order #1044 was delivered 36 days ago and is outside the 30-day return window.

For Ana, it selected both the discount and the shipping status.

There is a cost to this design. I had to anticipate the kinds of facts a customer might need. The model can still select an irrelevant fact, miss half a question or decline when the answer is available. A sentence can be true and still be a poor answer.

## What the stopwatch actually measured

I ran [ten English scenarios](lab.py) once per pipeline, with the model warmed up and the execution order alternating. The timings cover server processing and exclude queueing, model startup and network time. One scenario was blocked by a shared order check before either model ran.

| Metric | Backend | AI Engineer |
| --- | ---: | ---: |
| Median latency | 347.63 ms | 261.40 ms |
| Total model calls | 15 | 9 |
| Clara's return question | 456.49 ms | 265.35 ms |
| Unrelated geography question | 100.37 ms | 260.75 ms |

I expected parallel retrieval to be a highlight. The [recorded traces](results.json) changed my mind. The slowest individual SQLite or JSON read took just 0.60 ms. For Clara, routing took 110.70 ms and answer generation took another 345.23 ms. Those two operations account for almost the entire request.

The second pipeline made fewer model calls overall and generated short identifiers. This experiment changed several things together, so it cannot isolate the benefit of any one change. To measure parallelism, I would hold the prompt and output format fixed, switch only the retrieval strategy and repeat the test against realistic remote services.

## What I would test before shipping

I would start with pairs of cases where a single fact should flip the answer. Day 30 and day 31. A recorded discount and an empty support history. The same order number under two different customers.

Then I would score routing errors, unsupported claims and unnecessary refusals separately. Each suggests a different fix. Ana's request never reached retrieval. Clara's reached the model with the right data and still led to a bad decision. Calling both failures hallucinations would hide that distinction.

These ten cases helped me develop the prompts. They are useful for debugging and too familiar to establish accuracy on unseen questions. A larger, held-out set would be my next step.

The most useful question I brought back to backend engineering was simple. If I can decide whether a return is valid with a comparison I can unit-test, what do I gain by asking a language model to make that decision again?
