import unittest
from contextlib import contextmanager
import threading
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
import deck_lan as bridge

@contextmanager
def serve(handler):
    with ThreadingHTTPServer(('127.0.0.1',0),handler) as server:
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try: yield server.server_port
        finally:
            server.shutdown()
            thread.join()

class Backend(bridge.Handler):
    def do_GET(self): self.reply(200,self.path.encode())

class TestBridge(unittest.TestCase):
    def test_mobile(self):
        bridge.guest='127.0.0.1'
        bridge.lan=bridge.ip.ip_interface('127.0.0.1/32')
        bridge.token='sample'
        with serve(Backend) as backend, serve(bridge.Mobile) as port:
            bridge.host=f'127.0.0.1:{port}'
            bridge.active=(backend,bridge.time.monotonic())
            def get(path, **headers):
                c=HTTPConnection(bridge.host,timeout=3)
                try:
                    c.request('GET',path,headers=headers)
                    return c.getresponse()
                finally: c.close()
            self.assertEqual(get('/mobile').status,403)
            res=get('/mobile?key=sample')
            self.assertEqual(res.status,303)
            cookie=res.getheader('Set-Cookie').split(';')[0]
            self.assertEqual(get('/mobile',Cookie=cookie).status,200)
            self.assertEqual(get('/api/v1/state',Cookie=cookie).status,200)
            self.assertEqual(get('/api/v1/state',Cookie=cookie,Origin='https://example.org').status,403)
            self.assertEqual(get('/admin',Cookie=cookie).status,404)
            bridge.active=(backend,bridge.time.monotonic()-46)
            self.assertEqual(get('/mobile',Cookie=cookie).status,503)

if __name__ == "__main__":
    unittest.main()
