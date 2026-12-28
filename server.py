import http.server
import socket
import webbrowser
import os

PORT = 8080
DIRECTORY = os.path.dirname(os.path.abspath(__file__))

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Cache-Control', 'no-cache')
        super().end_headers()

    def guess_type(self, path):
        if path.endswith('.wasm'):
            return 'application/wasm'
        if path.endswith('.js'):
            return 'text/javascript'
        return super().guess_type(path)

class DualStackServer(http.server.ThreadingHTTPServer):
    address_family = socket.AF_INET6
    allow_reuse_address = True

    def server_bind(self):
        try:
            self.socket.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 0)
        except Exception:
            pass
        return super().server_bind()

def run():
    os.chdir(DIRECTORY)
    try:
        httpd = DualStackServer(("::", PORT), Handler)
    except Exception:
        http.server.ThreadingHTTPServer.allow_reuse_address = True
        httpd = http.server.ThreadingHTTPServer(("", PORT), Handler)

    with httpd:
        url = f"http://localhost:{PORT}/index.html"
        print("=" * 60, flush=True)
        print(" JEEVAN KUNDU — THE ULTIMATE CHESS BOT", flush=True)
        print(f" Server running at: {url}", flush=True)
        print(" Press Ctrl+C to stop.", flush=True)
        print("=" * 60, flush=True)
        try:
            webbrowser.open(url)
        except Exception:
            pass
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.", flush=True)

if __name__ == '__main__':
    run()
