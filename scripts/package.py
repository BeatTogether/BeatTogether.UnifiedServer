"""Create the platform ZIP with the server at the archive root."""
from pathlib import Path
import sys
import zipfile

root = Path(sys.argv[1])
rid = sys.argv[2]
windows = rid == 'win-x64'
app = 'BeatTogether.UnifiedServer' + ('.exe' if windows else '')
native = 'enet.dll' if windows else 'libenet.so'
exclude = 'libenet.so' if windows else 'enet.dll'
path = Path(rid + '.zip')
with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as archive:
    for source in sorted(root.rglob('*')):
        relative = source.relative_to(root)
        if not source.is_file() or relative.parts[0] == 'logs' or relative.as_posix() == exclude:
            continue
        entry = zipfile.ZipInfo.from_file(source, relative.as_posix())
        if not windows:
            entry.create_system = 3
            mode = 0o755 if entry.filename == app else 0o600 if entry.filename == 'key.pem' else 0o644
            entry.external_attr = (0o100000 | mode) << 16
        with source.open('rb') as stream:
            archive.writestr(entry, stream.read(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=3)

with zipfile.ZipFile(path) as archive:
    assert archive.testzip() is None
    assert {app, native, 'appsettings.json'} <= set(archive.namelist())
    if not windows:
        assert (archive.getinfo(app).external_attr >> 16) & 0o111
