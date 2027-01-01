"""Download and verify the pinned official distribution before installing it."""
import argparse
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen
from generate_manifest import ROOT, MANIFEST, verify


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', type=Path, default=ROOT)
    args = parser.parse_args()
    args.directory.mkdir(parents=True, exist_ok=True)
    target = args.directory / MANIFEST['file']
    if target.exists():
        verify(target)
        return
    request = Request(MANIFEST['url'], headers={'Accept': MANIFEST['accept'], 'User-Agent': 'OAKE-audit167'})
    with tempfile.TemporaryDirectory(dir=args.directory) as tmp:
        candidate = Path(tmp) / MANIFEST['file']
        with urlopen(request, timeout=90) as response:
            data = response.read(MANIFEST['bytes'] + 1)
        candidate.write_bytes(data)
        verify(candidate)
        candidate.replace(target)
    print('Installed:', target)


if __name__ == '__main__':
    main()
