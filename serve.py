import http.server
import os
import socketserver
import urllib.parse
import urllib.request

PORT = 8000


class ProxyHandler(http.server.SimpleHTTPRequestHandler):
    """Serve static files and proxy API requests to bypass CORS."""

    def end_headers(self):
        # Permissive CORS for local dev
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200, "ok")
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/proxy":
            query = urllib.parse.parse_qs(parsed.query)
            target = query.get("url", [None])[0]
            if not target:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b"Missing url parameter")
                return
            try:
                req = urllib.request.Request(
                    target,
                    headers={"User-Agent": "Mozilla/5.0 (proxy for local dev)"},
                )
                with urllib.request.urlopen(req) as resp:
                    data = resp.read()
                    self.send_response(resp.getcode())
                    content_type = resp.headers.get("Content-Type", "application/json")
                    self.send_header("Content-Type", content_type)
                    self.end_headers()
                    self.wfile.write(data)
            except Exception as exc:  # noqa: BLE001
                self.send_response(502)
                self.end_headers()
                self.wfile.write(f"Proxy error: {exc}".encode())
            return

        return super().do_GET()


def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    with socketserver.TCPServer(("", PORT), ProxyHandler) as httpd:
        print(f"Serving at http://localhost:{PORT}")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server...")


if __name__ == "__main__":
    main()
