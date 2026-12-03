#!/usr/bin/env python3
import pathlib, subprocess, sys
p = pathlib.Path('docs/checkpoints/PROGRAMME_EDGE/PROBE_LOG.txt'); p.parent.mkdir(parents=True, exist_ok=True)
r = subprocess.run([sys.executable, 'ci_tools/edge_probe.py'], capture_output=True, text=True)
p.write_text(r.stdout + r.stderr)
print(r.stdout[-2000:]); print(r.stderr[-1000:])
sys.exit(r.returncode)
