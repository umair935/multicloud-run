import json
import os
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from unittest import mock

import main


class PlatformTests(unittest.TestCase):
    def test_cloud_run(self):
        with mock.patch.dict(os.environ, {"K_SERVICE": "hello", "K_REVISION": "hello-00002", "REGION": "asia-south1"},
                             clear=True):
            self.assertEqual(main.platform()["cloud"], "gcp")
            self.assertEqual(main.platform()["revision"], "hello-00002")

    def test_container_apps(self):
        with mock.patch.dict(os.environ, {"CONTAINER_APP_NAME": "hello", "CONTAINER_APP_REVISION": "hello--abc"},
                             clear=True):
            self.assertEqual(main.platform()["platform"], "Azure Container Apps")

    def test_local(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(main.platform()["cloud"], "local")


class HttpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), main.Handler)
        cls.url = f"http://127.0.0.1:{cls.srv.server_address[1]}"
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def test_routes(self):
        with urllib.request.urlopen(self.url + "/") as r:
            self.assertEqual(json.loads(r.read())["message"], "Hello from multicloud-run")
        with urllib.request.urlopen(self.url + "/healthz") as r:
            self.assertEqual(r.status, 200)
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(self.url + "/missing")
        self.assertEqual(ctx.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
