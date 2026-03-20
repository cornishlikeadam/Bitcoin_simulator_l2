from http.server import BaseHTTPRequestHandler
import urllib.request
from urllib.parse import urlparse, parse_qs

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urlparse(self.path)
        query = parse_qs(parsed_path.query)
        inscription_id = query.get('id', [None])[0]

        if not inscription_id:
            self.send_response(400)
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(b"Missing id parameter")
            return
            
        try:
            req = urllib.request.Request(f'https://ordinals.com/content/{inscription_id}', headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
            with urllib.request.urlopen(req) as response:
                content_type = response.headers.get('Content-Type', 'application/octet-stream')
                self.send_response(200)
                self.send_header('Cache-Control', 'public, max-age=31536000, immutable')
                self.send_header('Content-type', content_type)
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(response.read())
        except:
            # If content fails, try fetching the preview wrapper
            try:
                req = urllib.request.Request(f'https://ordinals.com/preview/{inscription_id}', headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(req) as response:
                    self.send_response(200)
                    self.send_header('Content-type', response.headers.get('Content-Type', 'text/html'))
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    self.wfile.write(response.read())
            except:
                self.send_response(404)
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(b"Not found")
