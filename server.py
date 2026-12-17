import json
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from shared.data import seed
from shared.engine import Engine, MODEL
from lab import APPS, CASES, execute


class Handler(BaseHTTPRequestHandler):
    def reply(self, data, status=200):
        html = isinstance(data, bytes)
        body = data if html else json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", ("text/html" if html else "application/json")+"; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ["/","/backend","/ai"]:
            self.reply(Path(__file__).with_name("index.html").read_bytes())
        elif self.path == "/config":
            self.reply(dict(users=users, cases=CASES, model=MODEL))
        else:
            self.reply({},404)

    def do_POST(self):
        if self.path != "/chat" or self.headers.get("Content-Type") != "application/json":
            return self.reply({},400)
        try:
            size = int(self.headers["Content-Length"])
            if not 0 < size <= 4096:
                raise ValueError()
            payload = json.loads(self.rfile.read(size))
            sid, mode, question = payload["sid"],payload["mode"],payload["question"]
            if sid not in users or mode not in APPS or not isinstance(question,str) or not 0<len(question.strip())<=500:
                raise ValueError()
        except (ValueError,KeyError,TypeError):
            return self.reply({},400)
        self.reply(worker.submit(execute, engine, mode, sid, question.strip()).result())


if __name__ == "__main__":
    users = seed()
    with ThreadPoolExecutor(1) as worker:
        engine = worker.submit(Engine).result()
        with ThreadingHTTPServer(("127.0.0.1",8765),Handler) as server:
            print("http://127.0.0.1:8765",flush=True)
            server.serve_forever()
