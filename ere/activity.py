"""Journal d'activite persistant META ALPHA (MISSION 007).

Evenements operationnels REELS uniquement, append-only, un JSON par ligne.
Le fichier vit dans Git (reports/meta_alpha/activity/ACTIVITY.jsonl): il
survit aux sessions, aux cycles CI et aux fermetures d'onglet. Aucun
evenement n'est genere sans action verifiable correspondante.
"""
from __future__ import annotations

import datetime as _dt
import json
import pathlib

FIELDS = ("ts", "mission", "task", "cycle", "engine", "action", "resource",
          "command", "result", "status", "error", "correction", "evidence", "next")


class ActivityLog:
    def __init__(self, path: str):
        self.path = pathlib.Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def emit(self, action: str, status: str = "OK", mission: str = "-", task: str = "-",
             cycle: str = "-", engine: str = "-", resource: str = "", command: str = "",
             result: str = "", error: str = "", correction: str = "",
             evidence: str = "", next_: str = "") -> dict:
        ev = {"ts": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
              "mission": mission, "task": task, "cycle": cycle, "engine": engine,
              "action": action, "resource": resource, "command": command,
              "result": result, "status": status, "error": error,
              "correction": correction, "evidence": evidence, "next": next_}
        with open(self.path, "a") as f:
            f.write(json.dumps(ev, ensure_ascii=False) + "\n")
        return ev

    def read(self, limit: int | None = None) -> list:
        if not self.path.exists():
            return []
        rows = [json.loads(l) for l in self.path.read_text().splitlines() if l.strip()]
        return rows[-limit:] if limit else rows

    def last(self) -> dict | None:
        rows = self.read(1)
        return rows[0] if rows else None
