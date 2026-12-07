#!/usr/bin/env python3
"""Tiny local server: serves the tagger and saves votes to votes.json."""
import json, os, http.server, socketserver
ROOT = os.path.dirname(os.path.abspath(__file__))
VOTES = os.path.join(ROOT, "votes.json")
os.chdir(ROOT)

class H(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/frames":
            d = {}
            base = os.path.join(ROOT, "frames")
            for r in sorted(os.listdir(base)):
                p = os.path.join(base, r)
                if os.path.isdir(p): d[r] = sorted(os.listdir(p))
            return self.send_json(d)
        if self.path == "/api/votes":
            return self.send_json(json.load(open(VOTES)) if os.path.exists(VOTES) else {})
        return super().do_GET()
    def do_POST(self):
        if self.path == "/api/votes":
            body = self.rfile.read(int(self.headers["Content-Length"]))
            json.dump(json.loads(body), open(VOTES, "w"), indent=2)
            return self.send_json({"ok": True})
        self.send_error(404)
    def send_json(self, o):
        b = json.dumps(o).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass

socketserver.TCPServer.allow_reuse_address = True
with socketserver.TCPServer(("127.0.0.1", 8765), H) as s:
    print("Tagger running at http://localhost:8765"); s.serve_forever()
