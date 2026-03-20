import http.server
import socketserver
import urllib.request
import re
import json
from urllib.parse import urlparse, parse_qs

PORT = 8001

class ProxyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0')
        self.send_header('Access-Control-Allow-Origin', '*')
        super().end_headers()

    def do_GET(self):
        parsed_path = urlparse(self.path)
        
        # API 1: Scrape ordinals.com for the latest IDs
        if parsed_path.path == '/api/recent':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            try:
                req = urllib.request.Request('https://ordinals.com/inscriptions', headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
                html = urllib.request.urlopen(req).read().decode('utf-8')
                
                # Extract IDs using regex
                ids = re.findall(r'href=/inscription/([a-f0-9]+i[0-9]+)', html)
                unique_ids = []
                for i in ids:
                    if len(unique_ids) >= 12: break
                    if i not in unique_ids:
                        unique_ids.append(i)
                
                self.wfile.write(json.dumps({'success': True, 'ids': unique_ids}).encode())
            except Exception as e:
                self.wfile.write(json.dumps({'success': False, 'error': str(e)}).encode())
            return
            
        # API 2: Proxy the raw image/html content to bypass Cloudflare/CORS hotlinking blocks
        elif parsed_path.path == '/api/content':
            query = parse_qs(parsed_path.query)
            inscription_id = query.get('id', [None])[0]
            if not inscription_id: return
            try:
                req = urllib.request.Request(f'https://ordinals.com/content/{inscription_id}', headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
                with urllib.request.urlopen(req) as response:
                    content_type = response.headers.get('Content-Type', 'application/octet-stream')
                    self.send_response(200)
                    self.send_header('Content-type', content_type)
                    self.end_headers()
                    self.wfile.write(response.read())
            except:
                # If content fails, try fetching the preview wrapper
                try:
                    req = urllib.request.Request(f'https://ordinals.com/preview/{inscription_id}', headers={'User-Agent': 'Mozilla/5.0'})
                    with urllib.request.urlopen(req) as response:
                        self.send_response(200)
                        self.send_header('Content-type', response.headers.get('Content-Type', 'text/html'))
                        self.end_headers()
                        self.wfile.write(response.read())
                except:
                    self.send_response(404)
                    self.end_headers()
            return
            
        return super().do_GET()

with socketserver.TCPServer(("", PORT), ProxyHTTPRequestHandler) as httpd:
    print(f"Server operational on port {PORT}. Ordinals Web3 Proxy Enabled.")
    httpd.serve_forever()
