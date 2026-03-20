from http.server import BaseHTTPRequestHandler
import urllib.request
import re
import json

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0')
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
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
