"""Optional loopback-only review server with byte ranges for video seeking.

python serve.py --directory <packaged app folder> --port 51183
Stop with Ctrl+C. Serving does not modify review files or launch a browser.
"""
import argparse
import functools
import re
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


class ReviewHandler(SimpleHTTPRequestHandler):
    def send_head(self):
        # Review iterations can have older timestamps. Never return a stale
        # cached script just because a previous candidate was served here.
        del self.headers['If-Modified-Since']
        del self.headers['If-None-Match']
        self.range_remaining = None
        path = Path(self.translate_path(self.path))
        ranges = self.headers.get('Range')
        if not ranges or not path.is_file():
            return super().send_head()
        match = re.fullmatch(r'bytes=(\d*)-(\d*)', ranges.strip())
        size = path.stat().st_size
        if not match or not any(match.groups()):
            self.send_error(416, 'Unsupported byte range')
            return None
        left, right = match.groups()
        start = int(left) if left else max(0, size - int(right))
        end = min(size - 1, int(right)) if left and right else size - 1
        if start > end or start >= size:
            self.send_response(416)
            self.send_header('Content-Range', f'bytes */{size}')
            self.send_header('Content-Length', '0')
            self.end_headers()
            return None
        stream = path.open('rb')
        stream.seek(start)
        self.range_remaining = end - start + 1
        self.send_response(206)
        self.send_header('Content-Type', self.guess_type(str(path)))
        self.send_header('Content-Range', f'bytes {start}-{end}/{size}')
        self.send_header('Content-Length', str(self.range_remaining))
        self.send_header('Accept-Ranges', 'bytes')
        self.end_headers()
        return stream

    def copyfile(self, source, outputfile):
        if self.range_remaining is None:
            return super().copyfile(source, outputfile)
        remaining = self.range_remaining
        while remaining:
            block = source.read(min(65536, remaining))
            if not block:
                break
            outputfile.write(block)
            remaining -= len(block)

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', type=Path, required=True)
    parser.add_argument('--port', type=int, default=51183)
    args = parser.parse_args()
    folder = args.directory.resolve(strict=True)
    if not (folder / 'index.html').is_file():
        raise SystemExit('Not a packaged review folder.')
    server = ThreadingHTTPServer(('127.0.0.1', args.port), functools.partial(ReviewHandler, directory=str(folder)))
    print(f'Local: http://127.0.0.1:{args.port}/', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
