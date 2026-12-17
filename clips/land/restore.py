from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import os
from tempfile import NamedTemporaryFile

root = Path(__file__).resolve().parent
name = "Land-V11.zip"
digest = "8199d863932998de1524eb9aa560e3be0698c37d0f82391e2de9bf07e36ad88d"
total = 28464573
parts = [('parts/land.part-000', 720000, '8e3481cc2961649af0e153060f3ef83e6b5f4f97d8c12956afdd3cb1b9563420'), ('parts/land.part-001', 720000, '10f9814d1c9501b62b5c377528b651cdea7f0f00ba012df4b274a0d0bab57d8c'), ('parts/land.part-002', 720000, 'c2cebcecce289964d2d5ba715ea3622108ce7ff57718ac5ea956dcf19ea633b3'), ('parts/land.part-003', 720000, '41ca7d79c526848b6db9e1e2c769e8b11eb11b3031b976b0d1732d2a6d025238'), ('parts/land.part-004', 720000, '3c0251b7fa6af610f943e4959c267151d28d54f3ad0d8cc6642c54b71268dab7'), ('parts/land.part-005', 720000, '4e78ba5b84e6502f95f02d8b68a3a1226642f4f231676c068c7cff4e6cd71dd5'), ('parts/land.part-006', 720000, '776de2e0a92aeee4626ca0bfa25291fdb5ab44b05f7f832396d91a6649fc0f6b'), ('parts/land.part-007', 720000, '1866014c2dd8434ae2c631d1b32d6a97fcd541831a8e59d0470e270c447b21b2'), ('parts/land.part-008', 720000, 'aaf5092541d9d8937d2d56390d7123d917424a9269efa44d314545ce9e82b430'), ('parts/land.part-009', 720000, '8284d48d2098f2fa1f3dd00a39f98acb4e4665e206b8a4899c0fdddd5a525ebc'), ('parts/land.part-010', 720000, '4d058cfde09d40dccbd05e7aed47906af90b65be215586da994b599cd8e9b6ec'), ('parts/land.part-011', 720000, '5f4aae24199aebbb7cb4a6bf91de61d7bccbaf32657c44b8b169471d64dbb962'), ('parts/land.part-012', 720000, '34b58c1367e3411a27373546a800570194a36a808937c64c36d45c3fc91644d4'), ('parts/land.part-013', 720000, 'cd3f32d74f6fa7817f8e364d4376a9ab34131375f96e09653b3b373810d622cb'), ('parts/land.part-014', 720000, '98fc81a3041641368e289920a91185a554e4d3405928d2e9a999b6ace5d4d926'), ('parts/land.part-015', 720000, '1fc14d01afba1aee3cd3693ad6533c8f4dc2a5a7287c6f7638ebc7f8b953efd1'), ('parts/land.part-016', 720000, '112248442ef404258ed4dffe3b5b54fc4899437f12d0fe06fa342b642d16ee17'), ('parts/land.part-017', 720000, 'd8f700cb9dac35f0397c5928174cf1728af1a55b05486f12b10e491794c50462'), ('parts/land.part-018', 720000, '0a99ab540ac661426edd40075e2155fb0993e9477be1845a2c0f03c99408da83'), ('parts/land.part-019', 720000, '60eb38b3ee77329d7fd92ba1337a86cb701cd2701f712cb2458f29ab64e84e8c'), ('parts/land.part-020', 720000, 'dc61d5d4160656684f8879f6c6e25e46f0ea5d53f24ededbd55a8934ac3c1271'), ('parts/land.part-021', 720000, '7b5ded2bdd14c2e42d306c968328e205f320e9bf85717a4ef57c367ca0837de2'), ('parts/land.part-022', 720000, 'd4e30a1dff9db40a3a0f11698de2ea5b0498714fdbc7fd8b8d6fbdeb783bfda6'), ('parts/land.part-023', 720000, '0da408c3d35941d69e281c6dda3f73c6203b1ed22851885afd85f9657a4ff312'), ('parts/land.part-024', 720000, 'a423d6588390c9acb21e83e6775e0e9ea4f9fe09b21e84f5859388a142f15d5b'), ('parts/land.part-025', 720000, '6a3169335c704203350bd085c351a8a1b6e743dc72b0df9e3b86b704ba9d0800'), ('parts/land.part-026', 720000, '0f67b7b8ddae2f668865a5058a05a3c7d64fa0bceea11e5d0db52765be1e2a9a'), ('parts/land.part-027', 720000, '8588f2155bbb4653e529723c389f34773c994e97f3faab61ddf1070b3132b7b5'), ('parts/land.part-028', 720000, '4ee9e03a6282f98f5a3b486661f9f9dc21d8d1269dcc06fc546ac698497da033'), ('parts/land.part-029', 720000, 'c92c39ac94f1ea360246bb638f7104803ce750dd9a82af66d8a48b527b1c7fdd'), ('parts/land.part-030', 720000, '8c7cb74d1d3d493a858536c9187f779976c319984a58dbf59c4da696ba8efa3d'), ('parts/land.part-031', 720000, 'dfd2519fbc5dde05fe715e3e9616f66e596d93777ada4766cc61625fc36aa1e3'), ('parts/land.part-032', 720000, '7f8e41d4846157f6257de8c016721d22ec2e1d3fe52ac2fa3a7bf7236693adad'), ('parts/land.part-033', 720000, '742fb5d9f4da002a32156d01ed737cc0dfb037e5cb94cfbee27312e78882314f'), ('parts/land.part-034', 720000, '2ea19e4f9f9d52db977528ee68fed0c7d55d527bc36a8cf9472ff557c6a8fbdc'), ('parts/land.part-035', 720000, '9509393cde3c7aba349ab160469be7c4f8430024c9d2a16a293f647d022b45d4'), ('parts/land.part-036', 720000, 'acf794ade2814007a43652a61579d040b6f4db76fef04d47e6fb0701ccf24034'), ('parts/land.part-037', 720000, '4203102fa6270c416398d60b7c204d43c857049ce48353eb12985ff35a45ea8c'), ('parts/land.part-038', 720000, 'd0ac8fe2792adbe4cc3ac31de525c681f362f3f403a0f1cf8826eac25a6b11d2'), ('parts/land.part-039', 384573, '5e967c9f6020d57242ddfeb8082b09a5f23bf20ef2b4d792905ab8c906662bae')]

parser = ArgumentParser(description="Reassemble the exact Land V11 editable ZIP")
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
