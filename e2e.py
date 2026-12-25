"""Checks a built blood-load against a server that keeps its own count."""
import http.server, json, statistics, subprocess, sys, threading, time

seen, took, lock = [], [], threading.Lock()

class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    # Headers and body go out in two writes, which Linux would otherwise hold apart by 40 ms.
    disable_nagle_algorithm = True
    def answer(self):
        body = self.rfile.read(int(self.headers.get("content-length", 0)))
        with lock: seen.append((self.command, self.headers.get("x-a"), body))
        began = time.monotonic()
        if self.path == "/slow": time.sleep(0.05)
        with lock: took.append((time.monotonic() - began) * 1000)
        self.send_response(503 if self.path == "/503" else 200)
        self.send_header("content-length", "2")
        if self.path == "/close":
            self.send_header("connection", "close")
            self.close_connection = True
        self.end_headers()
        self.wfile.write(b"ok")
    do_GET = do_POST = answer
    def log_message(self, *a): pass

class Server(http.server.ThreadingHTTPServer):
    daemon_threads, request_queue_size = True, 128
    def handle_error(self, *a): pass  # blood-load drops connections when time runs out

server = Server(("127.0.0.1", 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}"

def run(url, *args):
    seen.clear()
    took.clear()
    p = subprocess.run([sys.argv[1], "--json", *args, url], capture_output=True, text=True, timeout=60)
    return p.returncode, json.loads(p.stdout)

code, r = run(base + "/", "-n", "503", "-c", "7", "-w", "3", "-X", "POST", "-H", "X-A: b: c", "-b", "hi")
assert code == 0 and r["requests"] == len(seen) == 503, (code, r, len(seen))
assert set(seen) == {("POST", "b: c", b"hi")}
assert r["bytes"] == 1006 and r["connects"] == 7, r

code, r = run(base + "/close", "-n", "50", "-c", "5")
assert code == 0 and r["requests"] == len(seen) == r["connects"] == 50, r

code, r = run(base + "/503", "-n", "10", "-c", "2")
assert code == 1 and r["statuses"] == [{"name": "503", "count": 10}], r

# Four connections at 50 ms each can answer 80 a second. At 8 a second nothing queues, so the
# median should be the server's own delay plus a little. It can't be less, but the histogram
# rounds down by up to 1%, and a busy CI machine can add a lot...
code, r = run(base + "/slow", "-d", "3", "-c", "4", "-r", "8")
own = statistics.median(took)
assert 20 <= r["requests"] <= 24 and own * 0.99 <= r["p50_ms"] < own + 100, (r, own)
# ...and at 160 a second the queue has to show up as latency.
code, r = run(base + "/slow", "-d", "2", "-c", "4", "-r", "160")
own = statistics.median(took)
assert r["p50_ms"] > own + 200, (r, own)

server.shutdown()
server.server_close()
code, r = run(base + "/", "-n", "3", "-c", "1")
assert code == 1 and r["requests"] == 0 and sum(e["count"] for e in r["errors"]) == 3, (code, r)
print("e2e ok")
