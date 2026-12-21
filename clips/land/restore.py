from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import os
from tempfile import NamedTemporaryFile

root = Path(__file__).resolve().parent
name = "Land-V11.zip"
digest = "52a157f9de929b2b7881e6f0420035399d43440abd526b38665cce742b20b7cf"
total = 28479816
parts = [('parts/land.part-000', 720000, '64892c306d97268f9b5df09ff1bf4bff188800501444f40753065f216d6f884a'), ('parts/land.part-001', 720000, '40f739b04a7edf1fd6fd3e9408a5ebe7b876d8e77bb6564692ebbe24b41903a8'), ('parts/land.part-002', 720000, '18fc14d1478ee6f6934bc3d364cf6529bb5f620479427dad0f0989cf08a6b03f'), ('parts/land.part-003', 720000, '606282126b0b92ab233cf2dd8a37c081f8ad8dc5afa08c67c63b1ab5fd4f2e36'), ('parts/land.part-004', 720000, 'b660790ac6a08989aa766134f47a8afd75de478893f69847cba65a8121e00172'), ('parts/land.part-005', 720000, 'ea8485069be1a5e6b9d69adb6cabb07a8d5ab055e2e10c8c2b19effeab09f565'), ('parts/land.part-006', 720000, 'bb511f0e8c80716a5e5eb9984cbd0bedd5e79d7153e64badc9edc6b975ca9ae7'), ('parts/land.part-007', 720000, '948927dc3d4b3ca96aa1aa37a0e6931e250adf4dbf4ee681a70795c9790fa3bb'), ('parts/land.part-008', 720000, 'ded8a26bfab5f15ca688c96a48fac338b9ee43ee2d548c89961389495f047255'), ('parts/land.part-009', 720000, 'ed91a46113ffd7939a6e7de519914c2677a577b28ce84a3573f72be92507b123'), ('parts/land.part-010', 720000, 'a7759e8057727ba9e58f09704f1b11b45cb00c8224409b8142d4701c2dd668e9'), ('parts/land.part-011', 720000, '737c59789e010cc362d4a96e8a75046a2f869d49992fac21e10ac92f462936fc'), ('parts/land.part-012', 720000, '57587753e4deec5b8c8fc36848c9d285198cfd2e27a2c044ea4fec81c4628813'), ('parts/land.part-013', 720000, 'fb686051476097d0af926b001f2cb8fbd149c88a696dc186d33635525fbf7b38'), ('parts/land.part-014', 720000, '6076408df6f89ef674c47cd3e9105e3b44b715a27120e6be892d7fea5057cbd1'), ('parts/land.part-015', 720000, '172e3fea194530769e0d41f6d0f84defae79b6cd8536bf1005bdd7f4141353e6'), ('parts/land.part-016', 720000, '31faf059ffc2731973fbb95bdca296e3e001b8810ff99342fdb145ce30a4a9ad'), ('parts/land.part-017', 720000, '82058acb173e75951870506d1046e650d17f9f18f880b56bf0fb12d498e14b77'), ('parts/land.part-018', 720000, '669922eaeba423ac2981a0eff92561472d1b289fc166d18edb7c93507c6bc229'), ('parts/land.part-019', 720000, '763765cb512bf41450741502e05198018d8aaf6a6d74fad98fbe69cb7714c794'), ('parts/land.part-020', 720000, 'f7fb810425237a25a633d14af7060ae901b408a1f994755a47158efb07ea43c4'), ('parts/land.part-021', 720000, 'd9bf42de95f66af722999b1170557b5d628b0801240d9597d84dc1122763a380'), ('parts/land.part-022', 720000, 'a3b1b2a89e10b4c7886af3f915f68f9f4bccb44a66b1b2943c883f131a2ed399'), ('parts/land.part-023', 720000, 'f46058cefdfc957fa10d2b653c826529f2b73e79f5598dbb548c72c4ee4624cd'), ('parts/land.part-024', 720000, '1ca375a7770a0b9995a53d3194060be591fa5ad452a722d9ef126f347a976053'), ('parts/land.part-025', 720000, '5249fe7f540f8e6c1c829bc4eb6cd82780973c7c40d0006c7db35a652f39541f'), ('parts/land.part-026', 720000, 'a9fe332ca5ce93996379d033bb389bdedc516177fc4325dd91d942602e5a2cb4'), ('parts/land.part-027', 720000, 'a1bedcf67732a83e64aae8d19a7413434d934759930e63413696d65023452cd6'), ('parts/land.part-028', 720000, '17daa958857057fb9fc118c1ee67b564734984ff29aeb6cdd584bfd9e222bace'), ('parts/land.part-029', 720000, '16418823196f2131b2c681389f37b11b0448133d60cc519fff9bb24bde2d96e3'), ('parts/land.part-030', 720000, '5b370dfb2a93b85a547eaaffeb20d63a87f3a32848d37ffc2ae5c4e1a99e83ba'), ('parts/land.part-031', 720000, '596a0daf21687f147433d174ef57fa925c4989c050d7267c5b7508585377128b'), ('parts/land.part-032', 720000, '7429d37a0ddecaa9d84095e32401461d05385566959c3af9bd2ed6dffd83152f'), ('parts/land.part-033', 720000, '1833cf50877da2486167c17900fbcd4a22ca22dc52d12df1d8f6f17f7977b6c8'), ('parts/land.part-034', 720000, 'f489885e190ad238dba2366cfdf756a260e20f891bb9a440732ec46f43a8e50e'), ('parts/land.part-035', 720000, '5d21fdc5af78c613e6d466e30930e0437a609144990e591c4dc34abf6775c418'), ('parts/land.part-036', 720000, '7d98793440f49653b7d303e76a161231dca492192356600acbda8bc53120c21e'), ('parts/land.part-037', 720000, 'fe9df5b671f29c176399ea193c68248729b12cb6e4e5bf340e8f21c9f739a4fe'), ('parts/land.part-038', 720000, 'bf2cd11752cdae5b8f4ed206f94498a940c33becc650ea47852de883c5db872e'), ('parts/land.part-039', 399816, 'b9fd1092cd36c48ed24e07a5a18df37a5b9c7b3b0ea55bfb4879461ebc366a00')]

parser = ArgumentParser(description="Reassemble the exact right-facing LAND editable ZIP")
parser.add_argument("--check", action="store_true", help="check transport parts without writing the ZIP")
args = parser.parse_args()
blocks = []
for part, size, expected in parts:
    raw = root.joinpath(part).read_bytes()
    if len(raw) != size or sha256(raw).hexdigest() != expected:
        parser.exit(1, f"Invalid transport part: {part}\n")
    blocks.append(raw)
archive = b"".join(blocks)
if len(archive) != total or sha256(archive).hexdigest() != digest:
    parser.exit(1, "Archive verification failed\n")
if args.check:
    print(f"{name}: all {len(parts)} parts verified")
else:
    target = root / name
    if target.exists():
        if target.read_bytes() != archive:
            parser.exit(1, f"Existing {name} differs; move it before restoring\n")
        print(f"{name}: already verified")
    else:
        temp_path = None
        try:
            with NamedTemporaryFile(dir=root, prefix=name+".", delete=False) as temp:
                temp_path=Path(temp.name)
                temp.write(archive)
                temp.flush()
                os.fsync(temp.fileno())
            os.replace(temp_path, target)
            print(f"{name}: restored and verified")
        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)
