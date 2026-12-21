#!/usr/bin/env python3
"""Optional local helper for vcf-salt-ui.html (Python 3 standard library only).

Use it when the browser refuses to call the RaaS endpoint directly (no CORS headers, or a
self-signed certificate you don't want to trust in the browser):

    python3 salt-ui-proxy.py            # then open http://localhost:8080
    python3 salt-ui-proxy.py --port 9000

It serves vcf-salt-ui.html and forwards the UI's API calls. The page detects
the loopback proxy automatically.

Safety: binds to 127.0.0.1 only, checks the Host header, only forwards https requests whose path
ends in /raas/rpc or /token, and does NOT verify upstream TLS certificates (like curl -k).
"""
import argparse
import ssl
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE
FORWARD_HEADERS = ("Authorization", "Content-Type", "Accept")


class Handler(BaseHTTPRequestHandler):
    server_version = "salt-ui-proxy"

    def log_message(self, fmt, *args):
        print("%s %s" % (self.command, self.path), "-", args[1] if len(args) > 1 else "")

    def _send(self, code, body, ctype="text/plain"):
        data = body if isinstance(body, bytes) else body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _host_ok(self):
        return self.headers.get("Host", "") in {f"localhost:{self.server.server_port}", f"127.0.0.1:{self.server.server_port}"}

    def do_GET(self):
        if not self._host_ok():
            return self._send(403, "bad host")
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html", "/vcf-salt-ui.html", "/salt-vcf-ui.html"):
            return self._send(200, (HERE / "vcf-salt-ui.html").read_bytes(), "text/html; charset=utf-8")
        if parsed.path == "/proxy-ping":
            return self._send(200, "salt-ui-proxy")
        # Forward GET requests to RaaS endpoint for read-only operations (e.g., get_cmds)
        if parsed.path.endswith("/raas/rpc"):
            target = f"https://{parsed.netloc}{parsed.path}"
            if parsed.query:
                target += f"?{parsed.query}"
            req = urllib.request.Request(target, method="GET",
                                         headers={h: self.headers[h] for h in FORWARD_HEADERS if self.headers.get(h)})
            try:
                with urllib.request.urlopen(req, context=CTX, timeout=120) as r:
                    return self._send(r.status, r.read(), r.headers.get("Content-Type", "application/json"))
            except urllib.error.HTTPError as e:
                return self._send(e.code, e.read(), e.headers.get("Content-Type", "text/plain"))
            except Exception as e:
                return self._send(502, f"proxy could not reach {parsed.netloc}: {e}")
        return self._send(404, "not found")

    def _forward_post(self, target, allow_http):
        u = urlparse(target)
        if u.scheme not in ("https", "http"):
            return self._send(400, 'target must be https or http')
        if not allow_http and u.scheme != "https":
            return self._send(403, "only https allowed unless --allow-http")
        if not u.hostname or not (u.path.endswith("/raas/rpc") or u.path.endswith("/token")):
            return self._send(400, "target not allowed")
        # Preserve authority (including any non-default port) and query string.
        upstream = f"{u.scheme}://{u.netloc}{u.path}"
        if u.query:
            upstream += f"?{u.query}"
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        req = urllib.request.Request(upstream, data=body, method="POST",
                                     headers={h: self.headers[h] for h in FORWARD_HEADERS if self.headers.get(h)})
        try:
            with urllib.request.urlopen(req, context=CTX, timeout=120) as r:
                return self._send(r.status, r.read(), r.headers.get("Content-Type", "application/json"))
        except urllib.error.HTTPError as e:
            return self._send(e.code, e.read(), e.headers.get("Content-Type", "text/plain"))
        except Exception as e:  # DNS failure, refused, timeout, TLS error
            return self._send(502, f"proxy could not reach {u.hostname}: {e}")

    def do_POST(self):
        if not self._host_ok():
            return self._send(403, "bad host")
        parsed = urlparse(self.path)
        allow_http = getattr(self.server, "allow_http", False)
        if parsed.path == "/proxy":
            target_header = self.headers.get("X-Salt-Target", "")
            if not target_header:
                return self._send(400, 'missing X-Salt-Target header')
            return self._forward_post(target_header, allow_http)
        if parsed.path.startswith("/acs/t/"):
            # Token exchange: forward the request body/headers exactly as sent
            # (form-urlencoded grant_type + api_token), preserving the upstream
            # path given in X-Salt-Token-Target, e.g. /acs/t/CUSTOMER/token.
            target_header = self.headers.get("X-Salt-Token-Target", "")
            if not target_header:
                return self._send(400, 'missing X-Salt-Token-Target header')
            return self._forward_post(target_header, allow_http)
        return self._send(404, "not found")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--allow-http", action="store_true", help="testing only: allow plain-http upstreams")
    a = ap.parse_args()
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)
    srv.allow_http = a.allow_http
    print(f"Open http://localhost:{a.port}  (Ctrl-C to stop)")
    srv.serve_forever()
