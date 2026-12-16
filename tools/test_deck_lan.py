import unittest
from unittest.mock import patch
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
    def test_registration(self):
        bridge.lan=bridge.mobile=None
        bridge.active=(0,0)
        interface=bridge.ip.ip_interface('127.0.0.1/32')
        with serve(bridge.Registration) as port, \
                patch.object(bridge,'android',return_value='127.0.0.1'), \
                patch.object(bridge,'addresses',side_effect=lambda: iter([interface])), \
                patch.object(bridge.http,'HTTPConnection') as probe, \
                patch.object(bridge,'ThreadingHTTPServer') as mobile:
            def register():
                client=HTTPConnection('127.0.0.1',port,timeout=3)
                try:
                    client.request('GET','/8765',headers={'Host':'192.168.240.1:18764'})
                    result=client.getresponse()
                    return result.status,result.read()
                finally: client.close()
            body=probe.return_value.getresponse.return_value.read
            body.return_value=b'unknown'
            self.assertEqual(register()[0],403)
            mobile.assert_not_called()
            body.return_value=b'deck-v1'
            status,url=register()
            self.assertEqual(status,200)
            self.assertTrue(url.startswith(b'http://127.0.0.1:18765/mobile?key='))
            self.assertEqual(register(),(200,url))
            mobile.assert_called_once_with(('127.0.0.1',18765),bridge.Mobile)

    def test_wechat_transfer(self):
        bridge.guest='127.0.0.1'
        bridge.lan=bridge.ip.ip_interface('127.0.0.1/32')
        bridge.token='sample'
        with serve(Backend) as backend, serve(bridge.Mobile) as port:
            bridge.host=f'127.0.0.1:{port}'
            bridge.active=(backend,bridge.time.monotonic())
            def get(path, wechat=False, cookie=''):
                c=HTTPConnection(bridge.host,timeout=3)
                try:
                    c.request('GET',path,headers={'User-Agent':'MicroMessenger' if wechat else 'Safari','Cookie':cookie})
                    return c.getresponse()
                finally: c.close()
            login=get('/mobile?key=sample',True)
            link=login.getheader('Location')
            self.assertRegex(link,r'^/join/[a-zA-Z0-9_-]{24}$')
            self.assertEqual(get(link,True,'deck=sample').read(),b'/mobile')
            self.assertFalse(bridge.redeem(link,'127.0.0.2'))
            external=get(link)
            self.assertEqual(external.status,303)
            self.assertEqual(external.getheader('Location'),'/mobile#voice')
            self.assertEqual(get('/mobile',False,external.getheader('Set-Cookie').split(';')[0]).status,200)
            self.assertEqual(get(link).status,410)
            self.assertEqual(get('/browser-link',True).status,403)
            fresh=get('/browser-link',True,'deck=sample').read().decode()
            with patch.object(bridge.time,'monotonic',return_value=bridge.time.monotonic()+301):
                self.assertFalse(bridge.redeem(fresh,'127.0.0.1'))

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
