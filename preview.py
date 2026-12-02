"""Local live preview: python3 preview.py."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import hashlib
import os
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
def revision():
    return hashlib.sha256(''.join(f'{p}:{p.stat().st_mtime_ns}' for p in sorted(ROOT.rglob('*')) if p.is_file() and '.git' not in p.parts and '__pycache__' not in p.parts).encode()).hexdigest()
SCRIPT=b"<script>let revision;setInterval(async()=>{try{const r=await fetch('/__revision',{cache:'no-store'});const next=await r.text();if(revision&&revision!==next)location.reload();revision=next;}catch{}},1000);</script>"
class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        path=Path(self.translate_path(self.path))
        if path.is_dir(): path=path/'index.html'
        if self.path=='/__revision':
            body=revision().encode(); content_type='text/plain'
        elif path.suffix=='.html' and path.is_file():
            body=path.read_bytes().replace(b'</body>',SCRIPT+b'</body>'); content_type='text/html; charset=utf-8'
        else:
            return super().do_GET()
        self.send_response(200)
        self.send_header('Content-Type',content_type)
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self,fmt,*args):
        if self.path!='/__revision': super().log_message(fmt,*args)
print('Live preview: http://127.0.0.1:8000',flush=True)
ThreadingHTTPServer(('127.0.0.1',8000),Handler).serve_forever()
