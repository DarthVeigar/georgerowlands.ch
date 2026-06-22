#!/usr/bin/env python3
"""Tiny static server with caching disabled, for prototype iteration."""
import http.server
import socketserver

PORT = 8000


class NoCache(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()


socketserver.TCPServer.allow_reuse_address = True
with socketserver.TCPServer(("127.0.0.1", PORT), NoCache) as httpd:
    print(f"serving (no-cache) on http://127.0.0.1:{PORT}")
    httpd.serve_forever()
