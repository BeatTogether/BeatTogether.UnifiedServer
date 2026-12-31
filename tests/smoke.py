"""Run on the target platform against a self-contained publish."""
import ctypes
import json
import os
import pathlib
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
root = pathlib.Path(sys.argv[1]).resolve()
app = root / 'BeatTogether.UnifiedServer'
if sys.platform == 'win32':
    app = root / 'BeatTogether.UnifiedServer.exe'
    library = root / 'enet.dll'
    for binary in (app, library):
        with binary.open('rb') as f:
            assert f.read(2) == b'MZ'
            f.seek(0x3c)
            f.seek(int.from_bytes(f.read(4), 'little'))
            assert f.read(6) == bytes.fromhex('504500006486'), binary
else:
    library = root / 'libenet.so'
    machine = {'x64': 62, 'arm64': 183}[sys.argv[2]]
    for binary in (app, library):
        with binary.open('rb') as f:
            header = f.read(20)
        assert header[:6] == bytes.fromhex('7f454c460201') and int.from_bytes(header[18:20], 'little') == machine, binary
enet = ctypes.CDLL(str(library))
assert enet.enet_initialize() == 0
enet.enet_deinitialize()
with socket.socket() as probe:
    probe.bind(('127.0.0.1', 0))
    url = f'http://127.0.0.1:{probe.getsockname()[1]}'
proc = subprocess.Popen([str(app), '--urls', url], cwd=root, env={**os.environ, 'Urls':url})
try:
    for _ in range(120):
        if proc.poll() is not None:
            raise RuntimeError('UnifiedServer exited during startup')
        try:
            with urllib.request.urlopen(url + '/status', timeout=3) as r:
                status = json.load(r)
            break
        except urllib.error.HTTPError:
            raise
        except OSError:
            time.sleep(.25)
    else:
        raise TimeoutError('No status response')
    with urllib.request.urlopen(url + '/beat_saber_multiplayer_status', timeout=5) as r:
        assert json.load(r) == status
    assert status['status'] == 0, status
    assert status['minimum_app_version'] == '1.40.8'
    with urllib.request.urlopen(url + '/status/mp_override.json', timeout=5) as r:
        assert json.load(r)['quickPlayAvailablePacksOverride']
    request = urllib.request.Request(
        url + '/beat_saber_get_multiplayer_instance',
        data=b'{"version":"invalid"}',
        headers={'Content-Type': 'application/json'},
    )
    with urllib.request.urlopen(request, timeout=5) as r:
        assert json.load(r)['error_code'] == 50  # GameVersionUnknown
finally:
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()
