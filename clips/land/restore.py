from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
import os

root = Path(__file__).resolve().parent
output = root / "LAND-R22-Replant.tar.xz"
expected = "02fcb4529f0f263a71f9d003abab6af703ff838a82fb9404843231984e6776ee"
total = 11128448
parts = [root / "parts" / f"land.part-{i:03}" for i in range(16)]
if output.exists():
    h = sha256()
    with output.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    if output.stat().st_size != total or h.hexdigest() != expected:
        raise SystemExit(f"Refusing to overwrite a different file: {output}")
    print(f"Verified {output.name}")
    raise SystemExit(0)
h, size = sha256(), 0
scratch = None
try:
    with NamedTemporaryFile(dir=root, prefix=".land-", delete=False) as stream:
        scratch = Path(stream.name)
        for part in parts:
            with part.open("rb") as source:
                for block in iter(lambda: source.read(1 << 20), b""):
                    size += len(block)
                    h.update(block)
                    stream.write(block)
    if size != total or h.hexdigest() != expected:
        raise SystemExit("LAND archive checksum mismatch; restore did not install any file.")
    if output.exists():
        raise SystemExit(f"Refusing to overwrite an existing file: {output}")
    os.replace(scratch, output)
    print(f"Verified {output.name}")
finally:
    if scratch is not None and scratch.exists():
        scratch.unlink()
