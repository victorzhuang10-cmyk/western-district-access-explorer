"""Launch the unchanged original GIS application. Python standard library only."""
import argparse,functools,json,threading,webbrowser
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse
from analysis.build_product import build
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--port',type=int,default=8000)
parser.add_argument('--no-browser',action='store_true')
args=parser.parse_args()
directory=build()
class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        path=urlparse(self.path).path
        if path=='/':
            self.send_response(302);self.send_header('Location','/map.html');self.end_headers();return
        if path=='/api/config':
            # Same effective config as the original public GitHub Pages product.
            payload=json.dumps({'google_enabled':False,'landsd_3d_enabled':False}).encode()
            self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(payload)));self.end_headers();self.wfile.write(payload);return
        return super().do_GET()
server=ThreadingHTTPServer(('127.0.0.1',args.port),functools.partial(Handler,directory=str(directory)))
url=f'http://127.0.0.1:{args.port}/map.html'
print('Original GIS application: '+url,flush=True)
print('The interface, controls, routing engine and bundled data are unchanged. Ctrl+C stops the server.',flush=True)
if not args.no_browser:threading.Timer(.5,lambda:webbrowser.open(url)).start()
try:server.serve_forever()
except KeyboardInterrupt:print('\nStopped original product server.')
finally:server.server_close()
