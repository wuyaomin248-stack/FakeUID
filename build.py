"""Build the standalone FakeUID package with the existing MSVC toolchain."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import pefile

ROOT = Path(__file__).resolve().parent
SDK = ROOT / "sdk/include"
JSON_INCLUDE = ROOT / "third_party/json/include"
OUT = ROOT / "out/FakeUID"


def build():
    parser = argparse.ArgumentParser()
    parser.add_argument('--sdk', type=Path, default=SDK)
    args = parser.parse_args()
    assert (args.sdk / 'cabbird/sdk/cabbird_sdk.h').is_file(), 'Provide --sdk with public headers'
    compiler = shutil.which('cl')
    assert compiler, 'Run from an x64 Native Tools Command Prompt for Visual Studio 2022'
    env = os.environ.copy()
    env['VSLANG'] = '1033'
    OUT.mkdir(parents=True, exist_ok=True)
    subprocess.run([
        compiler, "/nologo", "/Brepro", "/std:c++20", "/O2",
        "/MD", "/EHsc", "/W4", "/WX", "/utf-8", "/permissive-", "/LD",
        "/DWIN32_LEAN_AND_MEAN", "/DNOMINMAX",
        "/I" + os.path.relpath(args.sdk, ROOT), "/I" + os.path.relpath(JSON_INCLUDE, ROOT),
        "/Fo" + str(Path("out/FakeUID")) + os.sep,
        "plugin.cpp", "uid_runtime.cpp",
        "/link", "/OUT:out/FakeUID/plugin.dll", "/INCREMENTAL:NO", "/Brepro",
        "/IMPLIB:out/FakeUID/plugin.lib", "kernel32.lib",
    ], check=True, cwd=ROOT, env=env)
    shutil.copy2(ROOT / "manifest.json", OUT / "manifest.json")
    shutil.copytree(ROOT / "locales", OUT / "locales", dirs_exist_ok=True)
    manifest = json.loads((OUT / "manifest.json").read_text(encoding="utf-8"))
    with pefile.PE(str(OUT / "plugin.dll")) as pe:
        assert pe.FILE_HEADER.Machine == 0x8664
        assert [s.name for s in pe.DIRECTORY_ENTRY_EXPORT.symbols] == [b"CabbirdPluginEntryV1"]
        assert pe.OPTIONAL_HEADER.DATA_DIRECTORY[9].VirtualAddress == 0, "Static TLS"
        imports = [d.dll.decode() for d in pe.DIRECTORY_ENTRY_IMPORT]
        assert any(d.lower().startswith("vcruntime") for d in imports), "Dynamic CRT required"
        assert all(d.lower() in {"kernel32.dll", "msvcp140.dll", "vcruntime140.dll", "vcruntime140_1.dll"}
                   or d.lower().startswith("api-ms-win-crt-") for d in imports), imports
    print(json.dumps({
        "package": str(OUT), "version": manifest["version"],
        "bytes": (OUT / "plugin.dll").stat().st_size,
        "sha256": hashlib.sha256((OUT / "plugin.dll").read_bytes()).hexdigest(),
        "imports": imports, "strict_compile": "passed", "exports": "passed",
    }, indent=2))


if __name__ == "__main__":
    build()
