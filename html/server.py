"""Dev server with clean URLs: /about serves about.html, /about.html redirects to /about.
Run: python3 server.py [port]   (default 8765)"""
import os, sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

ROOT = os.path.dirname(os.path.abspath(__file__))

class CleanURLHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache')  # dev server: always serve fresh CSS/JS
        super().end_headers()

    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def do_GET(self):
        url = urlsplit(self.path)
        query = f'?{url.query}' if url.query else ''
        # /page.html -> 301 /page  (and /index.html -> /)
        if url.path.endswith('.html'):
            target = url.path[:-5]
            if target.endswith('/index'):
                target = target[:-5]
            self.send_response(301)
            self.send_header('Location', target + query)
            self.end_headers()
            return
        # /page -> page.html when it exists
        if url.path != '/' and '.' not in os.path.basename(url.path):
            html = os.path.join(ROOT, url.path.strip('/') + '.html')
            if os.path.isfile(html):
                self.path = url.path.rstrip('/') + '.html' + query
        super().do_GET()

    def send_error(self, code, message=None, explain=None):
        page404 = os.path.join(ROOT, '404.html')
        if code == 404 and os.path.isfile(page404):
            body = open(page404, 'rb').read()
            self.send_response(404)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            super().send_error(code, message, explain)

if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    print(f'Serving {ROOT} at http://localhost:{port}/')
    ThreadingHTTPServer(('', port), CleanURLHandler).serve_forever()
