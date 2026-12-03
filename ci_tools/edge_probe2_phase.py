#!/usr/bin/env python3
import subprocess, sys
r = subprocess.run([sys.executable, 'ci_tools/edge_probe2.py'], capture_output=True, text=True)
print(r.stdout[-2000:]); print(r.stderr[-1000:]); sys.exit(r.returncode)
