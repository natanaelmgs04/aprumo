# recebe os quadros que o app desenha:  python tools/filme/recebe.py PASTA_DOS_QUADROS
import os, re, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
D = os.path.dirname(os.path.abspath(__file__)); Q = sys.argv[1]
for p in 'pf': os.makedirs(os.path.join(Q, p), exist_ok=True)


class R(BaseHTTPRequestHandler):
    def cab(self, tipo='text/plain'):
        self.send_response(200); self.send_header('Access-Control-Allow-Origin', 'http://127.0.0.1:4173'); self.send_header('Content-Type', tipo); self.send_header('Cache-Control', 'no-store'); self.end_headers()
    def do_GET(self):
        f = {'/gravar.js': 'text/javascript', '/falas.json': 'application/json'}.get(self.path.split('?')[0])
        if not f: return self.send_error(404)
        self.cab(f); self.wfile.write(open(D + self.path.split('?')[0], 'rb').read())
    def do_POST(self):
        b = self.rfile.read(int(self.headers['Content-Length'])); m = re.fullmatch(r'/q/([pf])/(\d+)', self.path)
        if m: open(os.path.join(Q, m[1], f'{int(m[2]):05d}.jpg'), 'wb').write(b)
        elif self.path == '/marcas': open(os.path.join(Q, 'marcas.json'), 'wb').write(b)
        else: return self.send_error(404)
        self.cab()
    def log_message(self, *a): pass


ThreadingHTTPServer(('127.0.0.1', 4199), R).serve_forever()
