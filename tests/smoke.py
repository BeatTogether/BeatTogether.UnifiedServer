"""Run on the target Linux architecture against a self-contained publish."""
import ctypes
import json
import os
import pathlib
import subprocess
import sys
import time
import urllib.error
import urllib.request
root = pathlib.Path(sys.argv[1]).resolve()
machine = {'x64': 62, 'arm64': 183}[sys.argv[2]]
for name in ['BeatTogether.UnifiedServer', 'libenet.so']:
    with (root / name).open('rb') as f:
        header = f.read(20)
    assert header[:6] == b'\x7fELF\x02\x01' and int.from_bytes(header[18:20], 'little') == machine, name
enet = ctypes.CDLL(str(root / 'libenet.so'))
assert enet.enet_initialize() == 0
enet.enet_deinitialize()
url = 'http://127.0.0.1:19889'
proc = subprocess.Popen([str(root / 'BeatTogether.UnifiedServer'), '--urls', url], cwd=root, env={**os.environ, 'Urls':url})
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
