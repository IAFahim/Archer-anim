from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
import argparse
import os

root = Path(__file__).resolve().parent
output = root / "Walk-start-R22.tar.xz"
expected = "09676004fab3a86b6f197fff9c418314685d5706dd81af3b91fafaa09e2330d7"
size = 9067564
parts = (
    ("parts/walk-start.part-000", 720000),
    ("parts/walk-start.part-001", 720000),
    ("parts/walk-start.part-002", 720000),
    ("parts/walk-start.part-003", 720000),
    ("parts/walk-start.part-004", 720000),
    ("parts/walk-start.part-005", 720000),
    ("parts/walk-start.part-006", 720000),
    ("parts/walk-start.part-007", 720000),
    ("parts/walk-start.part-008", 720000),
    ("parts/walk-start.part-009", 720000),
    ("parts/walk-start.part-010", 720000),
    ("parts/walk-start.part-011", 720000),
    ("parts/walk-start.part-012", 427564),
)

def digest(stream):
    for data in iter(lambda: stream.read(1 << 20), b""):
        yield data

def verify_parts(target=None):
    h, total = sha256(), 0
    for path, size_part in parts:
        n = 0
        with (root / path).open("rb") as stream:
            for data in digest(stream):
                h.update(data)
                n += len(data)
                total += len(data)
                if target is not None:
                    target.write(data)
        if n != size_part:
            raise SystemExit(f"Part failed verification: {path}")
    if total != size or h.hexdigest() != expected:
        raise SystemExit("Archive failed verification")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        verify_parts()
        print(f"Verified all parts of {output.name}")
        return
    if output.exists() or output.is_symlink():
        h = sha256()
        with output.open("rb") as stream:
            for data in digest(stream):
                h.update(data)
        if output.stat().st_size != size or h.hexdigest() != expected:
            raise SystemExit(f"Refusing to overwrite {output.name}")
        print(f"Verified {output.name}")
        return
    scratch = None
    try:
        with NamedTemporaryFile(dir=root, prefix=".walk-start-", delete=False) as stream:
            scratch = Path(stream.name)
            verify_parts(stream)
        os.link(scratch, output)
        print(f"Restored and verified {output.name}")
    finally:
        if scratch is not None:
            scratch.unlink(missing_ok=True)

if __name__ == "__main__":
    main()
