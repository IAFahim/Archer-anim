from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
import argparse
import os

root = Path(__file__).resolve().parent
output = root / "One-knee-R22.tar.xz"
expected = "645a379c3201e4809511081f472ba767f3af4948839250c30997232d9d237db1"
size = 27481920
parts = (
    ("parts/one-knee.part-000", "d6059eabc2656d5989a3d8818e6fb5a4df89953b2712d0e34b6b3145e0750a76", 720000),
    ("parts/one-knee.part-001", "ab426debd7e21e0d87d1639a3bba9ea5d3685fdc63dea4eb4055e25337e8d7b1", 720000),
    ("parts/one-knee.part-002", "eaf489e543281130c94c4e90a2747f3df2f3d8069dc7c501a954b031607716a7", 720000),
    ("parts/one-knee.part-003", "4522b3bb0a841fc40136cd801656aef12cd2b9320c4294c79c9cac82c0eca24e", 720000),
    ("parts/one-knee.part-004", "7702d2b5337003d5087891e00a6979311350406956c0639c7c998d741854a711", 720000),
    ("parts/one-knee.part-005", "470197470b2576f517014a0f420419ce2ec2728d08bcc8dcbf285f1bc7f99f90", 720000),
    ("parts/one-knee.part-006", "a4ce1fa32c657af2467f93c0779fb3f93fecc022afccf5f4d1bead4f408d199b", 720000),
    ("parts/one-knee.part-007", "bcd464c2fe5fb53993f34cce6d34a6204bb5dcc2b4db22c1a4b2b80ce239296e", 720000),
    ("parts/one-knee.part-008", "06693c2681ba7f390010df62fe3501edc72d7c5da189a5fce60aeb989ac61db2", 720000),
    ("parts/one-knee.part-009", "10cb32585315ef3624bd0fd1eaa5b3995f11e29f360dddc5e0121bb685438762", 720000),
    ("parts/one-knee.part-010", "d650fb5831f36b3a6982e33fbcf7f75163de802c2b83697f4782261f3001f0df", 720000),
    ("parts/one-knee.part-011", "fc10552c248e0b4bba83b239b503856b0250f4655fb17cc30cca99e88cbd8c24", 720000),
    ("parts/one-knee.part-012", "7bc0e6f1fb99c7bf27fc372c2b54f38b472c7ef138d39cd8e3b68980b7ef1cee", 720000),
    ("parts/one-knee.part-013", "72ba42d2245d36026f58dc482bfcf3385c819433a254d8129df58ea19b520f7a", 720000),
    ("parts/one-knee.part-014", "bbfd0741e73c18202392618980538afbcb3f47d8c0ccef80ad388adfedd5a694", 720000),
    ("parts/one-knee.part-015", "ca049fb6b01c6a65319adbadaf9331808b2cf643fc9dcd5c31fa1fed204590ca", 720000),
    ("parts/one-knee.part-016", "8622fbbd3ed99d31629ae28693a3149f59915c5e5b35e3e70e20a5ba9a386c11", 720000),
    ("parts/one-knee.part-017", "21096b8a8da33fbedb41f2598e12d5f20adf3d113df02a560ed6d13824c63a8f", 720000),
    ("parts/one-knee.part-018", "c650b019131fec3628500ad027de5aa2b1a5e5a47a798e633b07c1886fa4e3a7", 720000),
    ("parts/one-knee.part-019", "68a809a05cda1f176c6dc42faeee4c464d16a8f5b83bd1d2e681a96fd7303486", 720000),
    ("parts/one-knee.part-020", "130eb522912e7eb6ad2300a1a209c4960daa6c72afbc1afe8e1c3678c39768ca", 720000),
    ("parts/one-knee.part-021", "a43482264f2f4ed21794099803621923feea8f3e73eb70683207920e569bb8c5", 720000),
    ("parts/one-knee.part-022", "7ca053bd22e68393479f987febcdd00d4d471e59b240eaabac0af2d9267615a1", 720000),
    ("parts/one-knee.part-023", "f8735339fdf4228e205b1497a3319dcbb16802a1be8e7463acba6ec90497e1ac", 720000),
    ("parts/one-knee.part-024", "13c7266cd1b5a7eb0491a94de132c0f708c24b363170363c0c0f0afd39bbaa34", 720000),
    ("parts/one-knee.part-025", "4b836f0c318da9b6758dd647c251a5031746afe430a38b858bfa41d2b77100aa", 720000),
    ("parts/one-knee.part-026", "2d72057c0c5f10a226cbabd2e8838cfa28e3c1d6598caeb3e775c4f09c139522", 720000),
    ("parts/one-knee.part-027", "aa184f737f231b29640865f0dcde2f4129445df2b2c3849deed244b968668f60", 720000),
    ("parts/one-knee.part-028", "42a1bdb57cd73d58b6a80e430a909bf819f0aea1bd3cd365cfb8a3296c032ce6", 720000),
    ("parts/one-knee.part-029", "ba121d55fb03495b3ee4275758716a3cb336e7dde042b85c0f8f2dd5dd83fed1", 720000),
    ("parts/one-knee.part-030", "cac5fa75bd0ba03a6a42189645c3a1f9164f88b79dc92b793a3409b6ed9596d2", 720000),
    ("parts/one-knee.part-031", "ccec6fa80e32d80f6da1d69729471d28f751830830b428541912c9d9e613eac1", 720000),
    ("parts/one-knee.part-032", "c8150713d62c3787e4ae0a845437bad38ee4060075f2c97263bcfab75ab3be13", 720000),
    ("parts/one-knee.part-033", "6a2730408f0ec41af87ca91ccf11db4581e617f757ee4afb5cba6a5e859f2b5a", 720000),
    ("parts/one-knee.part-034", "f30fd64d343bfd6e4de050ec4c86c08e5d145fd2d084b8dade07dff481f1ef6d", 720000),
    ("parts/one-knee.part-035", "deaf88f500604b82e5d2707f2ad6f1dae542ed57e415b739d9cbdf59cee356df", 720000),
    ("parts/one-knee.part-036", "7ef9a70497e6fb67254bc007b6dc3d08c2397a44e26c1a12da57b9505b3c372f", 720000),
    ("parts/one-knee.part-037", "629c0bd21543c43797cdb847c82f1e784d6c8eced6944ab4b0f477285224e79d", 720000),
    ("parts/one-knee.part-038", "38e5815e481d86312e66625caf219c0c874817045b49ecc793bde1d029378ccc", 121920),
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
        with NamedTemporaryFile(dir=root, prefix=".one-knee-", delete=False) as stream:
            scratch = Path(stream.name)
            verify_parts(stream)
        os.link(scratch, output)
        print(f"Restored and verified {output.name}")
    finally:
        if scratch is not None:
            scratch.unlink(missing_ok=True)

if __name__ == "__main__":
    main()
