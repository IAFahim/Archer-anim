from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
import argparse
import os

root = Path(__file__).resolve().parent
output = root / "Land-to-crouch-R22.tar.xz"
expected = "196d122f3b08689c2b841393f0ba2c6ce6031a8f0622b382124a580ff75b22db"
size = 9154152
parts = (
    ("parts/land-to-crouch.part-000", "1352ea5a717ca9cd6b7cf81887399f04516a2c96296a27a8399ee7473ea2e940", 720000),
    ("parts/land-to-crouch.part-001", "4edea6fe92c5360739954f403cc8838acc1fcdd842d1752bdc277fb9da842c6c", 720000),
    ("parts/land-to-crouch.part-002", "407daa1e6e4cf1976aee6b490b7ad307159eb593dd33126e4800f4d503cb3ff4", 720000),
    ("parts/land-to-crouch.part-003", "41da0153a6efaa54ee54fe5c385f70fd6c7305724f5dbb5586adcfd1485ad4f9", 720000),
    ("parts/land-to-crouch.part-004", "e22ba7723968775d5f13cc3e150ebcb474106f54d4ba6277d6b4cdb113e6d76c", 720000),
    ("parts/land-to-crouch.part-005", "e5c5627130300667df3274626a4686db8b3c768e19ef1c382d325c28e7fd1683", 720000),
    ("parts/land-to-crouch.part-006", "a57c53839d32c7b8939f7372b1a6876b2a81701aeb586bccb9afd954acd2841d", 720000),
    ("parts/land-to-crouch.part-007", "1c63a1649ba2072ecdfa3afdba3e0975405f3fd9697ed2ab7b23da24f84f9eaf", 720000),
    ("parts/land-to-crouch.part-008", "87515a119d99f65da5efd0b97320f2d2850dee9de53e71e9a4168843b0b58cea", 720000),
    ("parts/land-to-crouch.part-009", "7f1ff560bb55fb7f25895f8dc2f2a1e4c65393e08716334ea3c4116ad20a6717", 720000),
    ("parts/land-to-crouch.part-010", "aa982590e3e00b5d852fb02040c66a4923767f957fd7d9ccf399a42c74986668", 720000),
    ("parts/land-to-crouch.part-011", "42db4caacd9f71357d1a9bc3dd87d20e3f56845176d92d52d4d39d884a22b7ec", 720000),
    ("parts/land-to-crouch.part-012", "2daf3961ad562495bdccec5da46cdd4a34a8482ea07ea96476e5b58995c3e4d5", 514152),
)

def digest(stream):
    for data in iter(lambda: stream.read(1 << 20), b""):
        yield data

def verify_parts(target=None):
    h, total = sha256(), 0
    for path, expected_part, size_part in parts:
        hp, n = sha256(), 0
        with (root / path).open("rb") as stream:
            for data in digest(stream):
                hp.update(data)
                h.update(data)
                n += len(data)
                total += len(data)
                if target is not None:
                    target.write(data)
        if n != size_part or hp.hexdigest() != expected_part:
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
        with NamedTemporaryFile(dir=root, prefix=".settle-", delete=False) as stream:
            scratch = Path(stream.name)
            verify_parts(stream)
        os.link(scratch, output)
        print(f"Restored and verified {output.name}")
    finally:
        if scratch is not None:
            scratch.unlink(missing_ok=True)

if __name__ == "__main__":
    main()
