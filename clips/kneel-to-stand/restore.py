from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
import argparse
import os

root = Path(__file__).resolve().parent
output = root / "Kneel-to-stand-R22.tar.xz"
expected = "fee14ec255abf6107a3cd4f85173f431507e8aac3b6863106fd529ce6d72842c"
size = 12897704
parts = (
    ("parts/kneel-to-stand.part-000", 720000),
    ("parts/kneel-to-stand.part-001", 720000),
    ("parts/kneel-to-stand.part-002", 720000),
    ("parts/kneel-to-stand.part-003", 720000),
    ("parts/kneel-to-stand.part-004", 720000),
    ("parts/kneel-to-stand.part-005", 720000),
    ("parts/kneel-to-stand.part-006", 720000),
    ("parts/kneel-to-stand.part-007", 720000),
    ("parts/kneel-to-stand.part-008", 720000),
    ("parts/kneel-to-stand.part-009", 720000),
    ("parts/kneel-to-stand.part-010", 720000),
    ("parts/kneel-to-stand.part-011", 720000),
    ("parts/kneel-to-stand.part-012", 720000),
    ("parts/kneel-to-stand.part-013", 720000),
    ("parts/kneel-to-stand.part-014", 720000),
    ("parts/kneel-to-stand.part-015", 720000),
    ("parts/kneel-to-stand.part-016", 720000),
    ("parts/kneel-to-stand.part-017", 657704),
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
        with NamedTemporaryFile(dir=root, prefix=".kneel-stand-", delete=False) as stream:
            scratch = Path(stream.name)
            verify_parts(stream)
        os.link(scratch, output)
        print(f"Restored and verified {output.name}")
    finally:
        if scratch is not None:
            scratch.unlink(missing_ok=True)

if __name__ == "__main__":
    main()
