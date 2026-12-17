import json
import statistics
from pathlib import Path
from shared.engine import Engine, MODEL
from shared.data import seed
from lab import execute, CASES

if __name__ == "__main__":
    seed()
    engine = Engine()
    results = []
    for i,(sid,question) in enumerate(CASES):
        record = dict(sid=sid,question=question)
        for mode in (["backend","ai"] if i%2==0 else ["ai","backend"]):
            result = execute(engine, mode, sid, question)
            record[mode] = result
            print(i,mode,result["ms"],result["answer"],flush=True)
        results.append(record)
    for mode in ("backend","ai"):
        print(mode,statistics.median(r[mode]["ms"] for r in results),sum(r[mode]["calls"] for r in results))
    Path("results.json").write_text(json.dumps(dict(model=MODEL,results=results),ensure_ascii=False,indent=2)+"\n")
