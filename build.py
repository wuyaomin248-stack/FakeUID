"""Build the standalone FakeUID package with the existing MSVC toolchain."""
from pathlib import Path
import argparse
import tempfile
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


def msvc_environment():
    env = {key.upper(): value for key, value in os.environ.items()}
    compiler = shutil.which("cl.exe", path=env.get("PATH"))
    if compiler:
        env["VSLANG"] = "1033"
        return compiler, env

    program_files = env.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")
    vswhere = Path(program_files) / "Microsoft Visual Studio/Installer/vswhere.exe"
    if not vswhere.is_file():
        raise SystemExit("cl.exe was not found and Visual Studio Installer/vswhere.exe is unavailable")
    query = subprocess.run([
        str(vswhere), "-latest", "-products", "*", "-requires",
        "Microsoft.VisualStudio.Component.VC.Tools.x86.x64", "-property", "installationPath",
    ], check=True, capture_output=True, text=True)
    installation = query.stdout.strip()
    devcmd = Path(installation) / "Common7/Tools/VsDevCmd.bat"
    if not installation or not devcmd.is_file():
        raise SystemExit("Visual Studio x64 C++ tools or VsDevCmd.bat are missing")

    bootstrap_dir = ROOT / ".temp"
    bootstrap_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".cmd", prefix="vsdev-", dir=bootstrap_dir,
                                     encoding="mbcs", newline="", delete=False) as batch:
        batch.write("@echo off\r\n")
        batch.write(f'call "{devcmd}" -no_logo -arch=x64 -host_arch=x64 >nul\r\n')
        batch.write("if errorlevel 1 exit /b %ERRORLEVEL%\r\nset\r\n")
        bootstrap = Path(batch.name)
    try:
        setup = subprocess.run([env.get("COMSPEC", "cmd.exe"), "/d", "/c",
                                str(bootstrap.relative_to(ROOT))], cwd=ROOT,
                               capture_output=True, text=True, encoding="mbcs", errors="replace")
    finally:
        bootstrap.unlink(missing_ok=True)
    if setup.returncode:
        detail = setup.stderr.strip() or setup.stdout.strip()
        raise SystemExit(f"VsDevCmd.bat failed with exit {setup.returncode}: {detail}")
    for line in setup.stdout.splitlines():
        if line.startswith("="):
            continue
        key, separator, value = line.partition("=")
        if separator and key:
            env[key.upper()] = value
    env["VSLANG"] = "1033"
    compiler = shutil.which("cl.exe", path=env.get("PATH"))
    if not compiler:
        raise SystemExit("VsDevCmd.bat completed without exposing x64 cl.exe")
    return compiler, env


def build():
    parser = argparse.ArgumentParser()
    parser.add_argument('--sdk', type=Path, default=SDK)
    args = parser.parse_args()
    assert (args.sdk / 'cabbird/sdk/cabbird_sdk.h').is_file(), 'Provide --sdk with public headers'
    compiler, env = msvc_environment()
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
