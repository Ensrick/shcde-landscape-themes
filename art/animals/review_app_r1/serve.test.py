"""Exercise the actual optional server's video-range and cache contract."""
import functools
import importlib.util
import tempfile
import threading
import urllib.error
import urllib.request
from pathlib import Path

spec = importlib.util.spec_from_file_location('review_server', Path(__file__).with_name('serve.py'))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
with tempfile.TemporaryDirectory(prefix='animal-review-http-test-') as folder:
    body = bytes(range(256)) * 4
    (Path(folder) / 'sample.mp4').write_bytes(body)
    server = module.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(module.ReviewHandler, directory=folder))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    url = f'http://127.0.0.1:{server.server_port}/sample.mp4'
    try:
        for value, expected, span in [('bytes=0-9', body[:10], 'bytes 0-9/1024'), ('bytes=10-29', body[10:30], 'bytes 10-29/1024'), ('bytes=-5', body[-5:], 'bytes 1019-1023/1024')]:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'Range': value}), timeout=3) as response:
                assert response.status == 206
                assert response.headers['Content-Range'] == span
                assert response.read() == expected
        for value in ['bytes=1025-', 'bytes=20-10', 'bytes=bad']:
            try:
                urllib.request.urlopen(urllib.request.Request(url, headers={'Range': value}), timeout=3)
                raise AssertionError('Invalid range accepted')
            except urllib.error.HTTPError as error:
                assert error.code == 416
        with urllib.request.urlopen(urllib.request.Request(url, headers={'If-Modified-Since': 'Fri, 01 Jan 2100 00:00:00 GMT'}), timeout=3) as response:
            assert response.status == 200
            assert response.headers['Cache-Control'] == 'no-store'
            assert response.read() == body
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)
print('PASS: actual server bounded/suffix byte ranges, invalid-range refusal, exact bodies and stale-cache prevention')
