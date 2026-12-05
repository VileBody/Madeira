#!/usr/bin/env python3
"""Stage a pinned FEX tree for one Windows target without editing the shared submodule."""
import argparse
import errno
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile


def prepare(fex, patches, arch):
    revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=fex).strip()
    inputs = [*sorted(patches.glob('*.patch')), patches / 'bcd/common.patch', patches / 'bcd' / (arch + '.patch')]
    key = hashlib.sha256(revision)
    for patch in inputs:
        key.update(hashlib.sha256(patch.read_bytes()).digest())

    cache = fex / ('build-' + arch) / 'sources'
    cache.mkdir(parents=True, exist_ok=True)
    ready = cache / key.hexdigest()
    if ready.is_dir():
        return ready

    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        stage = Path(tmp) / 'source'
        stage.mkdir()
        with subprocess.Popen(['git', 'archive', revision], cwd=fex, stdout=subprocess.PIPE) as archive:
            subprocess.run(['tar', '-xf', '-'], stdin=archive.stdout, cwd=stage, check=True)
            if archive.wait():
                raise RuntimeError('FEX source archive failed')
        # The parent checkout owns the recursively pinned dependencies. The FEX
        # patches touch only FEXCore and Source/Windows, never the dependencies.
        entries = subprocess.check_output(['git', 'ls-tree', '-rz', revision], cwd=fex)
        for entry in entries.split(b'\0'):
            if entry.startswith(b'160000 '):
                relative = os.fsdecode(entry.split(b'\t', 1)[1])
                link = stage / relative
                if link.is_dir():
                    link.rmdir()
                link.symlink_to(fex / relative, target_is_directory=True)
        for patch in inputs:
            subprocess.run(['git', 'apply', '--whitespace=nowarn', str(patch)], cwd=stage,
                           env={**os.environ, 'GIT_CEILING_DIRECTORIES': str(stage.parent)}, check=True)
        try:
            stage.rename(ready)
        except OSError as error:
            if error.errno not in (errno.EEXIST, errno.ENOTEMPTY) or not ready.is_dir():
                raise
    return ready


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('arch', choices=('arm64ec', 'wow64'))
    args = parser.parse_args()
    patches = Path(__file__).resolve().parent
    print(prepare(patches.parents[1] / 'FEX', patches, args.arch))
