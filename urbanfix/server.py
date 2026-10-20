#!/usr/bin/env python3
"""Simple HTTP server for urbanfix on port 8080"""
from http.server import HTTPServer, BaseHTTPRequestHandler
import sys

class UrbanfixHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-Type', 'text/html')
        self.end_headers()
        self.wfile.write(b'''<!DOCTYPE html>
<html>
<head><title>Urbanfix</title></head>
<body>
    <h1>Urbanfix Service Running</h1>
    <p>Running on host port 8080.</p>
</body>
</html>''')

    def log_message(self, format, *args):
        # Suppress logs to keep console clean
        pass

if __name__ == '__main__':
    server = HTTPServer(('0.0.0.0', 8080), UrbanfixHandler)
    print("Urbanfix server running on port 8080", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server", flush=True)
        server.server_close()
        sys.exit(0)
