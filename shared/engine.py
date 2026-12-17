from time import perf_counter

MODEL = "mlx-community/Qwen3-1.7B-4bit"


class Engine:
    def __init__(self):
        from mlx_lm import load
        self.model, self.tokenizer = load(MODEL)
        self.complete("Responda SIM.", "Oi", 3)

    def complete(self, system, question, limit):
        from mlx_lm import generate
        from mlx_lm.sample_utils import make_sampler
        prompt = self.tokenizer.apply_chat_template(
            [{"role": "system", "content": system}, {"role": "user", "content": question}],
            tokenize=True, add_generation_prompt=True, enable_thinking=False)
        return generate(self.model, self.tokenizer, prompt=prompt, max_tokens=limit,
                        sampler=make_sampler(temp=0)).strip()


class Run:
    def __init__(self, engine):
        self.engine = engine
        self.start = perf_counter()
        self.steps = []
        self.calls = 0

    def measure(self, label, fn, *args):
        start = perf_counter()
        output = fn(*args)
        self.steps.append(dict(label=label, start=round((start-self.start)*1000, 2),
                               ms=round((perf_counter()-start)*1000, 2), output=output))
        return output

    def ask(self, label, prompt, question, limit=32):
        self.calls += 1
        return self.measure(label, self.engine.complete, prompt, question, limit)

    def finish(self, answer):
        return dict(answer=answer, calls=self.calls, steps=sorted(self.steps,key=lambda s:s["start"]),
                    ms=round((perf_counter()-self.start)*1000, 2))
