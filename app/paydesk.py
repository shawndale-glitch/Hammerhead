"""PayDesk: a small, fictional accounts-payable API that the QA pipeline tests against.

Adapted from the PayDesk demo app in figjam-process-pipeline. Data lives in memory only and every
supplier is fictional. Three releases are built in, so a run can test a real change:

  1.0.0  register, add notes, set cost centre, approve
  1.1.0  adds payment scheduling and returning an invoice to its supplier.
         It also ships a defect: the "over EUR 5,000 needs manager approval" check is typed as 50,000.
  1.1.1  fixes that check

Run it on its own:  python app/paydesk.py [--release 1.1.0] [--port 8765]
The pipeline's execution stage starts it in-process instead (see _tools/execute.py).
"""
from __future__ import annotations

import argparse
import json
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

RELEASES = ("1.0.0", "1.1.0", "1.1.1")
COST_CENTRES = {"CC-100": "Operations", "CC-200": "Marketing", "CC-300": "IT services", "CC-400": "Facilities"}
POLICY_LIMIT = 5000.00  # P2P-03 rule: an invoice over EUR 5,000 needs Finance Manager approval


class PayDesk:
    """The application state for one server: invoices in memory, one release's behaviour."""

    def __init__(self, release: str):
        if release not in RELEASES:
            raise ValueError(f"unknown release {release}; one of {', '.join(RELEASES)}")
        self.release = release
        self.reset()

    def reset(self) -> None:
        self.invoices: dict[str, dict] = {}
        self.seq = 7000

    def has(self, feature: str) -> bool:
        return feature in ("payment", "return") and self.release >= "1.1.0"

    def limit(self) -> float:
        # The 1.1.0 defect: one zero too many. 1.1.1 restores the policy value.
        return 50000.00 if self.release == "1.1.0" else POLICY_LIMIT

    def create(self, body: dict) -> dict:
        self.seq += 1
        inv = {"number": f"INV-{self.seq}", "supplier": body.get("supplier", "Demo Supplier"),
               "amount": round(float(body.get("amount", 100)), 2), "currency": "EUR",
               "po": body.get("po"), "status": "received", "cost_centre": None,
               "approved_by": None, "notes": []}
        self.invoices[inv["number"]] = inv
        return inv


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):  # quiet
        pass

    @property
    def app(self) -> PayDesk:
        return self.server.app

    def send(self, code: int, body) -> None:
        data = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("X-App-Version", self.app.release)
        self.end_headers()
        self.wfile.write(data)

    def body(self) -> dict:
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}")

    def do_GET(self):
        if self.path == "/api/version":
            return self.send(200, {"app": "PayDesk", "version": self.app.release})
        m = re.fullmatch(r"/api/invoices/([\w-]+)", self.path)
        if m and m[1] in self.app.invoices:
            return self.send(200, self.app.invoices[m[1]])
        self.send(404, {"error": "not found"})

    def do_POST(self):
        b, app = self.body(), self.app
        if self.path == "/api/reset":
            app.reset()
            return self.send(200, {"ok": True})
        if self.path == "/api/invoices":
            return self.send(201, app.create(b))
        m = re.fullmatch(r"/api/invoices/([\w-]+)/(notes|cost-centre|approval|payment|return)", self.path)
        if not m or (m[2] in ("payment", "return") and not app.has(m[2])):
            return self.send(404, {"error": "not found"})
        inv = app.invoices.get(m[1])
        if not inv:
            return self.send(404, {"error": f"invoice {m[1]} not found"})
        action = m[2]
        if action == "notes":
            if b.get("type") not in ("internal", "supplier") or not str(b.get("text", "")).strip():
                return self.send(400, {"error": "type and text are required"})
            inv["notes"].append({"type": b["type"], "text": b["text"].strip()})
        elif action == "cost-centre":
            if b.get("code") not in COST_CENTRES:
                return self.send(400, {"error": "unknown cost centre"})
            inv["cost_centre"] = b["code"]
        elif action == "approval":
            if inv["status"] != "received":
                return self.send(409, {"error": f"invoice is {inv['status']}"})
            inv.update(status="approved", approved_by="demo.manager")
        elif action == "payment":
            if inv["status"] not in ("received", "approved"):
                return self.send(409, {"error": f"invoice is {inv['status']}"})
            if inv["amount"] > app.limit() and inv["status"] != "approved":
                return self.send(409, {"error": "over the approval limit: needs manager approval"})
            inv["status"] = "scheduled"
        elif action == "return":
            if inv["status"] != "received":
                return self.send(409, {"error": f"invoice is {inv['status']}"})
            if not str(b.get("reason", "")).strip():
                return self.send(400, {"error": "a reason is required"})
            inv.update(status="returned")
            inv["notes"].append({"type": "supplier", "text": b["reason"].strip()})
        self.send(200, inv)


def start(release: str, port: int = 0) -> tuple[ThreadingHTTPServer, str]:
    """Start PayDesk in a background thread. Returns the server and its base URL."""
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    srv.app = PayDesk(release)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--release", default=RELEASES[-1], choices=RELEASES)
    ap.add_argument("--port", type=int, default=8765)
    a = ap.parse_args()
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)
    srv.app = PayDesk(a.release)
    print(f"PayDesk {a.release} on http://127.0.0.1:{a.port}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
