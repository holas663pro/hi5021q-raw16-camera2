#!/usr/bin/env python3
"""Build the tested HI5021Q RAW16 Magisk module from a local vendor ELF."""

import argparse
import hashlib
import stat
import struct
import sys
import zipfile
from pathlib import Path


EXPECTED_INPUT_SHA256 = "cbff34e1dfaf7c4e605d608a1aa7940126b2da64b56f93bc00f316b3beb691a7"
EXPECTED_INPUT_SIZE = 458800
OUTPUT_ELF_NAME = "libmtkcam_metastore_raw16_4096x3072.so"
OUTPUT_ZIP_NAME = "hi5021q_raw16_4096x3072_magisk_module.zip"
MODULE_LIBRARY_PATH = "system/vendor/lib64/libmtkcam_metastore.so"

CAPABILITY_STUB = (
    0x52800068,  # mov w8, #3
    0xD10143A0,  # sub x0, x29, #0x50
    0x910043E1,  # add x1, sp, #0x10
    0x390043E8,  # strb w8, [sp, #0x10]
    0x97FFFD3C,  # bl IEntry::push_back
    0x528000A8,  # mov w8, #5
    0x17FEFA4F,  # b back into the HI5021Q constructor
)

DEVICE_SCALER_STUB = (
    0xAA1303E0,  # mov x0, x19
    0x97FED123,  # bl DEVICE_SCALER_COMMON
    0xD10143A0,  # sub x0, x29, #0x50
    0x17FEFBA5,  # b to the original constructor epilogue
)

RAW16_DIMENSION_STORES = (
    (0x2267C, 0xB90023F8, 0x1000, False, 0x22680),
    (0x2268C, 0xB90023FA, 0x0C00, False, 0x22690),
    (0x23130, 0xF90013F5, 0x1000, True, 0x23134),
    (0x23140, 0xF90013FA, 0x0C00, True, 0x23144),
    (0x23CD4, 0xF90013FB, 0x1000, True, 0x23CD8),
    (0x23CE4, 0xF90013F7, 0x0C00, True, 0x23CE8),
)


def branch_word(source, target):
    delta = target - source
    if delta % 4:
        raise ValueError(f"unaligned AArch64 branch: {source:#x} -> {target:#x}")
    immediate = delta // 4
    if not -(1 << 25) <= immediate < (1 << 25):
        raise ValueError(f"AArch64 branch out of range: {source:#x} -> {target:#x}")
    return 0x14000000 | (immediate & 0x03FFFFFF)


def put_word(data, offset, expected, replacement, label):
    actual = struct.unpack_from("<I", data, offset)[0]
    if actual != expected:
        raise ValueError(
            f"unexpected instruction at {offset:#x} for {label}: "
            f"{actual:#010x}, expected {expected:#010x}"
        )
    struct.pack_into("<I", data, offset, replacement)


def put_stub(data, offset, words):
    size = len(words) * 4
    if any(data[offset : offset + size]):
        raise ValueError(f"stub area is not empty at {offset:#x}")
    struct.pack_into(f"<{len(words)}I", data, offset, *words)


def patch_elf(source):
    data = bytearray(source)
    if len(data) != EXPECTED_INPUT_SIZE:
        raise ValueError(f"unexpected ELF size: {len(data)} bytes")
    if hashlib.sha256(data).hexdigest() != EXPECTED_INPUT_SHA256:
        raise ValueError(
            "unsupported vendor ELF: SHA-256 does not match the tested "
            "HI5021Q library"
        )
    if data[:6] != b"\x7fELF\x02\x01":
        raise ValueError("input is not a little-endian ELF64 file")
    if struct.unpack_from("<HH", data, 16) != (3, 183):
        raise ValueError("input is not an AArch64 shared object")

    phdr_offset = 0xB0
    if struct.unpack_from("<I", data, phdr_offset)[0] != 1:
        raise ValueError("expected executable PT_LOAD header was not found")
    if struct.unpack_from("<QQ", data, phdr_offset + 8) != (0x1E000, 0x1E000):
        raise ValueError("unexpected executable PT_LOAD mapping")
    if struct.unpack_from("<QQ", data, 0xD0) != (0x4FDD0, 0x4FDD0):
        raise ValueError("unexpected executable PT_LOAD size")
    struct.pack_into("<QQ", data, 0xD0, 0x50000, 0x50000)

    capability_hook = branch_word(0x2C720, 0x6DDD0)
    scaler_hook = branch_word(0x2CC8C, 0x6DDF0)
    put_word(data, 0x2C720, 0x528000A8, capability_hook, "RAW capability hook")
    put_word(data, 0x2CC8C, 0xD10143A0, scaler_hook, "HI5021Q scaler hook")
    put_stub(data, 0x6DDD0, CAPABILITY_STUB)
    put_stub(data, 0x6DDF0, DEVICE_SCALER_STUB)

    for index, (site, original, dimension, is_64_bit, resume) in enumerate(
        RAW16_DIMENSION_STORES
    ):
        stub = 0x6DE00 + index * 12
        register_move = (
            (0xD2800000 if is_64_bit else 0x52800000) | (dimension << 5) | 8
        )
        stack_store = 0xF90013E8 if is_64_bit else 0xB90023E8
        return_branch = branch_word(stub + 8, resume)
        put_stub(data, stub, (register_move, stack_store, return_branch))
        put_word(
            data,
            site,
            original,
            branch_word(site, stub),
            f"RAW16 dimension {dimension}",
        )

    return bytes(data)


def file_entry(archive, name, contents, mode):
    info = zipfile.ZipInfo(name, date_time=(2020, 1, 1, 0, 0, 0))
    info.create_system = 3
    info.external_attr = (stat.S_IFREG | mode) << 16
    info.compress_type = zipfile.ZIP_DEFLATED
    archive.writestr(info, contents)


def directory_entry(archive, name):
    info = zipfile.ZipInfo(name, date_time=(2020, 1, 1, 0, 0, 0))
    info.create_system = 3
    info.external_attr = (stat.S_IFDIR | 0o755) << 16
    info.compress_type = zipfile.ZIP_STORED
    archive.writestr(info, b"")


def create_module(output_dir, patched_elf):
    module_dir = output_dir / "module"
    library_path = module_dir / MODULE_LIBRARY_PATH
    library_path.parent.mkdir(parents=True)
    library_path.write_bytes(patched_elf)
    library_path.chmod(0o644)

    module_files = {
        "module.prop": (
            "id=hi5021q_raw16_exp\n"
            "name=HI5021Q RAW16 metadata experiment\n"
            "version=0.2\n"
            "versionCode=2\n"
            "author=Fabian\n"
            "description=Experimental HI5021Q RAW16 metadata patch using "
            "4096x3072 stream dimensions. Disable if the camera HAL fails.\n"
        ),
        "customize.sh": (
            'set_perm "$MODPATH/system/vendor/lib64/libmtkcam_metastore.so" '
            "0 0 0644\n"
        ),
        "META-INF/com/google/android/update-binary": (
            "#!/sbin/sh\n"
            "umask 022\n"
            "OUTFD=$2\n"
            "ZIPFILE=$3\n"
            "mount /data 2>/dev/null\n"
            "[ -f /data/adb/magisk/util_functions.sh ] || exit 1\n"
            ". /data/adb/magisk/util_functions.sh\n"
            "install_module\n"
        ),
        "META-INF/com/google/android/updater-script": "#MAGISK\n",
    }

    for relative_path, contents in module_files.items():
        path = module_dir / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(contents, encoding="utf-8")
        path.chmod(
            0o755 if relative_path.endswith("update-binary") else 0o644
        )

    zip_path = output_dir / OUTPUT_ZIP_NAME
    directories = (
        "META-INF/",
        "META-INF/com/",
        "META-INF/com/google/",
        "META-INF/com/google/android/",
        "system/",
        "system/vendor/",
        "system/vendor/lib64/",
    )
    with zipfile.ZipFile(zip_path, "w") as archive:
        for directory in directories:
            directory_entry(archive, directory)
        for relative_path, contents in module_files.items():
            mode = 0o755 if relative_path.endswith("update-binary") else 0o644
            file_entry(
                archive,
                relative_path,
                contents.encode("utf-8"),
                mode,
            )
        file_entry(archive, MODULE_LIBRARY_PATH, patched_elf, 0o644)

    with zipfile.ZipFile(zip_path) as archive:
        bad_member = archive.testzip()
        if bad_member:
            raise OSError(f"ZIP verification failed at {bad_member}")
    return zip_path


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Build the experimental HI5021Q RAW16 Magisk module from the "
            "exact tested vendor library."
        )
    )
    parser.add_argument(
        "--input",
        required=True,
        type=Path,
        help="your extracted, unmodified libmtkcam_metastore.so",
    )
    parser.add_argument(
        "--output-dir",
        required=True,
        type=Path,
        help="new or empty directory for the patched ELF and Magisk ZIP",
    )
    args = parser.parse_args()

    input_path = args.input.expanduser().resolve()
    output_dir = args.output_dir.expanduser().resolve()
    source = input_path.read_bytes()
    patched_elf = patch_elf(source)

    if output_dir.exists() and any(output_dir.iterdir()):
        raise ValueError(f"output directory is not empty: {output_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)

    patched_path = output_dir / OUTPUT_ELF_NAME
    if patched_path.resolve() == input_path:
        raise ValueError("refusing to overwrite the input ELF")
    patched_path.write_bytes(patched_elf)
    patched_path.chmod(0o644)
    zip_path = create_module(output_dir, patched_elf)

    print(f"Patched ELF: {patched_path}")
    print(f"Magisk ZIP:  {zip_path}")
    print(f"Input SHA-256:  {EXPECTED_INPUT_SHA256}")
    print(f"Output SHA-256: {hashlib.sha256(patched_elf).hexdigest()}")
    print("The original input was not modified.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        raise SystemExit(1) from error
