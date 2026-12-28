"""Run the native Ren'Py suite and close only its own test process on completion."""
import subprocess
import sys
from pathlib import Path

project = Path(__file__).resolve().parents[1]
scratch = Path("E:/ChatGPT/Temp/rememorial-hud-native-20261123")
scratch.mkdir(parents=True, exist_ok=True)
suite = sys.argv[1]
command = ["E:/renpy-8.5.3-sdk/lib/py3-windows-x86_64/python.exe",
           "E:/renpy-8.5.3-sdk/renpy.py", str(project), "test", suite,
           "--overwrite-screenshots", "--savedir", str(scratch / "saves")]
status = None
with (scratch / (suite.replace('.', '-') + ".log")).open("w", encoding="utf-8") as log:
    process = subprocess.Popen(command, cwd=project, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    try:
        for line in process.stdout:
            log.write(line)
            log.flush()
            if "[rpytest]" in line or "render size" in line:
                print(line.rstrip(), flush=True)
            if "[rpytest] Status:" in line:
                status = line.strip().split()[-1]
                break
    finally:
        if process.poll() is None:
            process.terminate()
        process.wait(timeout=15)
print("Test process exited:", process.pid, flush=True)
sys.exit(0 if status == "PASSED" else 1)
