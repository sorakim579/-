import os
import sys
import json
import urllib.request
import urllib.parse
from http.server import HTTPServer, BaseHTTPRequestHandler

class CORSProxyHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Suppress default request logging to keep the console clean
        pass

    def end_headers(self):
        # Add CORS headers to all responses
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', '*')
        super().end_headers()

    def do_OPTIONS(self):
        # Handle CORS preflight requests
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        parsed_url = urllib.parse.urlparse(self.path)
        
        # Route: /api/stock
        if parsed_url.path == '/api/stock':
            query = urllib.parse.parse_qs(parsed_url.query)
            ticker = query.get('ticker', [''])[0]
            
            if not ticker:
                self.send_response(400)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(b'{"error": "Missing ticker parameter"}')
                return
            
            print(f"[Local Proxy] Fetching stock data for ticker: {ticker}")
            
            # Format ticker for Yahoo Finance (if it is 6 digits Korean code)
            if ticker.isdigit() and len(ticker) == 6:
                yahoo_ticker = ticker + ".KS"
            else:
                yahoo_ticker = ticker

            yahoo_url = f"https://query1.finance.yahoo.com/v8/finance/chart/{yahoo_ticker}?interval=1d&range=2y"
            
            req = urllib.request.Request(
                yahoo_url,
                headers={
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                }
            )
            
            try:
                with urllib.request.urlopen(req) as response:
                    data = response.read()
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/json')
                    self.end_headers()
                    self.wfile.write(data)
                    print(f"[Local Proxy] Successfully retrieved data for {ticker}")
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                error_msg = json.dumps({"error": str(e)}).encode('utf-8')
                self.wfile.write(error_msg)
                print(f"[Local Proxy] Error fetching data for {ticker}: {e}")
        else:
            # Simple static file or health check response
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(b'{"status": "Local Stock Proxy is Running"}')

def run(port=5000):
    server_address = ('127.0.0.1', port)
    httpd = HTTPServer(server_address, CORSProxyHandler)
    print(f"============================================================")
    print(f"  Local Stock CORS Proxy running at http://localhost:{port}")
    print(f"============================================================")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    print("\nStopping Local Stock Proxy...")

if __name__ == '__main__':
    # Use port 5000 as default
    run()
