# Lume — one question, two paths

Two customer support chatbots share a Python server, fictional store data, a plain HTML interface and Qwen3 1.7B (4-bit). Local inference requires no API key or paid service.

[Read the article — From backend engineering to AI engineering](ARTICLE.md)

## Run locally

On an Apple Silicon Mac with uv installed, run from this directory.

```sh
./run.sh
```

The first launch installs MLX and downloads about 1 GB of model files from Hugging Face. After setup, use `HF_HUB_OFFLINE=1 .venv/bin/python server.py` for offline use. Stop with Ctrl+C.

- [Compare](http://127.0.0.1:8765/) runs the two pipelines in sequence to avoid GPU contention.
- [Backend](http://127.0.0.1:8765/backend) uses [routing and free-form generation](chatbot_backend/app.py).
- [AI Engineer](http://127.0.0.1:8765/ai) uses [concurrent retrieval, rules and evidence selection](chatbot_ai/app.py). IDs 1–4 mean status, discount, return eligibility and general policy. Zero or invalid output triggers abstention.

Select Bruno, click “Can I return it?” and press Send. Repeat with Clara. Compare the answers with the records under “Execution trace”. The store accepts returns through day 30. Try Ana with “Discount and status” for a question that needs both sources, or Eva for missing data.

## Reproduce the comparison

```sh
.venv/bin/python -m unittest -v
.venv/bin/python benchmark.py
```

The second command replaces [results.json](results.json) with one run of the ten [scenarios](lab.py) after model warmup, alternating which pipeline runs first. Temperature is zero. Timings exclude queueing, network and model loading. Concurrent steps can overlap. Review answers against [orders](shared/data.py) and [support records](shared/tickets.json). Errors are not scripted. These examples informed prompt development and do not measure generalization.

## Scope

Questions are independent. Switching customers or pages clears the visible history. Each SID identifies a selectable demo customer. There is no authentication. The demo assumes at most one order per customer and treats numbers with four or more digits as order references. SQLite is seeded at startup. JSON stands in for a document store. Traces display raw records. Keep this local and use fictional data only.
