"""Local server for the practice dashboard.

Usage: python3 web/serve.py [port]
Reads runs from $PRINCIPAL_REPS_DIR/runs.jsonl. Without that variable it shows web/demo-runs.jsonl.
Binds to 127.0.0.1 only: the runs log is personal.
"""
import http.server, json, os, pathlib, sys

WEB = pathlib.Path(__file__).resolve().parent
DATA_DIR = os.environ.get("PRINCIPAL_REPS_DIR")
RUNS = pathlib.Path(DATA_DIR) / "runs.jsonl" if DATA_DIR else WEB / "demo-runs.jsonl"
SCEN = pathlib.Path(DATA_DIR) / "drills/agent-proposal-dialogue/scenarios" if DATA_DIR else None


def scenarios():
    if not SCEN or not SCEN.is_dir():
        return []
    out = []
    for d in sorted(p for p in SCEN.iterdir() if p.is_dir()):
        first = (d / "proposal.md").read_text().splitlines()[0] if (d / "proposal.md").exists() else d.name
        out.append({"id": d.name, "title": first.lstrip("# ").removeprefix("Proposal: ")})
    return out


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(WEB), **k)

    def do_GET(self):
        if self.path == "/api/data":
            runs = [json.loads(l) for l in RUNS.read_text().splitlines() if l.strip()]
            body = json.dumps({"runs": runs, "scenarios": scenarios(), "source": str(RUNS)}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    print(f"Runs: {RUNS}\nOpen http://127.0.0.1:{port}")
    http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
