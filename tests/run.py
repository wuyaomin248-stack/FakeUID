"""Build and run the existing watermark apply/restore boundary checks."""
from pathlib import Path
import argparse
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
parser = argparse.ArgumentParser()
parser.add_argument('--sdk', type=Path, default=ROOT / 'sdk/include')
args = parser.parse_args()
sdk = args.sdk.resolve()
compiler = shutil.which('cl')
assert compiler, 'Run from an x64 Native Tools Command Prompt for Visual Studio 2022'
subprocess.run([sys.executable, str(ROOT / 'build.py'), '--sdk', str(sdk)], check=True)
output = ROOT / 'out/tests/runtime_smoke.exe'
output.parent.mkdir(parents=True, exist_ok=True)
subprocess.run([compiler, '/nologo', '/std:c++20', '/O2', '/MD', '/EHsc', '/W4', '/WX',
                '/utf-8', '/DWIN32_LEAN_AND_MEAN', '/DNOMINMAX', '/I' + str(sdk),
                str(ROOT / 'tests/runtime_smoke.cpp'), '/Fe' + str(output),
                '/Fo' + str(output.with_suffix('.obj')), '/link', '/INCREMENTAL:NO',
                '/Brepro', 'kernel32.lib'], check=True, cwd=ROOT)
subprocess.run([str(output)], check=True)
print('PASS FakeUID build, display override, native restoration, input validation and cleanup')
