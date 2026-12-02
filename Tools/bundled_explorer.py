#!/usr/bin/env python3
"""Start a bundled localhost Explorer and read its fixture workspace."""
from contextlib import contextmanager
from http.cookiejar import CookieJar
import json
import select
import subprocess
import tempfile
import time
from urllib.parse import urlencode, urlsplit
from urllib.request import build_opener, HTTPCookieProcessor, Request


def wait_for(read, accept, timeout=20):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        result = read()
        if accept(result):
            return result
        time.sleep(0.1)
    raise AssertionError(result)


@contextmanager
def installed(binary, workspace, state, command_timeout=25):
    options = ['--workspace', str(workspace), '--state', str(state)]
    host = binary.parent / 'Invar_invar.bundle/Contents/Resources/architecture-host'
    assert host.is_file(), host

    def invoke(*arguments):
        result = subprocess.run([binary, *arguments, *options], capture_output=True, text=True, timeout=command_timeout)
        assert result.returncode == 0, (arguments, result.stdout, result.stderr)
        return json.loads(result.stdout)

    with tempfile.TemporaryFile(mode='w+') as errors:
        frontend = subprocess.Popen([binary, '--no-open', *options], stdout=subprocess.PIPE, stderr=errors, text=True)
        try:
            assert select.select([frontend.stdout], [], [], 25)[0]
            line = frontend.stdout.readline()
            errors.seek(0)
            assert line, errors.read()
            launch = json.loads(line)
            assert 'url' in launch, launch
            address = urlsplit(launch['url'])
            assert address.hostname == '127.0.0.1'
            origin = f'{address.scheme}://{address.netloc}'
            opener = build_opener(HTTPCookieProcessor(CookieJar()))

            def post(path, value, token=None):
                headers = {'Origin': origin, 'Content-Type': 'application/json'}
                if token:
                    headers['Authorization'] = f'Bearer {token}'
                with opener.open(Request(origin + path, json.dumps(value).encode(), headers), timeout=6) as response:
                    return json.load(response)

            def read(method, params=None):
                query = urlencode({'method': method, 'params': json.dumps(params or {})})
                with opener.open(origin + '/api?' + query, timeout=6) as response:
                    return json.load(response)

            post('/session', {'token': address.fragment.split('=', 1)[1]})
            yield invoke, read, post
        finally:
            if frontend.poll() is None:
                frontend.terminate()
                frontend.wait(timeout=8)
            status = subprocess.run([binary, 'stop', '--deadline', '2', *options], capture_output=True, timeout=14)
            assert status.returncode == 0 or b'DAEMON_UNAVAILABLE' in status.stderr, status.stderr
            stop = subprocess.run([host, 'stop', '--workspace', str(workspace)], capture_output=True, timeout=10)
            assert stop.returncode == 0 or b'CONNECTION_FAILED' in stop.stderr, stop.stderr
