#!/usr/bin/env python3
"""MISSION 007: rend le journal d'activite en page HTML auto-actualisee.
La page est un artefact commite (docs/checkpoints/LIVE_007/LIVE_ACTIVITY.html);
elle affiche uniquement les evenements du journal persistant, du plus recent
au plus ancien, avec statut des missions et derniere mise a jour."""
import html, json, pathlib, sys
sys.path.insert(0, '.')
from ere.activity import ActivityLog

R = pathlib.Path('.')
LOG = ActivityLog('reports/meta_alpha/activity/ACTIVITY.jsonl')
OUT = R / 'docs/checkpoints/LIVE_007/LIVE_ACTIVITY.html'
OUT.parent.mkdir(parents=True, exist_ok=True)

def main():
    rows = LOG.read()
    state = {}
    p = R / 'reports/meta_alpha/ere_state/STATE.json'
    if p.exists(): state = json.loads(p.read_text())
    missions = " · ".join(f"{m['mission_id']} flux {m['stream']} : {m['status']}" for m in state.get('missions', []))
    blocages = " · ".join(f"{b['id']} ({b['statut']})" for b in state.get('blocages', []))
    trs = []
    for ev in reversed(rows):
        badge = {'OK': '#1a7f37', 'ERROR': '#cf222e', 'ECHEC': '#cf222e', 'EN_COURS': '#bf8700'}.get(ev['status'], '#57606a')
        trs.append(f"<tr><td>{html.escape(ev['ts'])}</td><td>{html.escape(ev['mission'])}</td>"
                   f"<td>{html.escape(ev['engine'])}</td><td>{html.escape(ev['action'])}</td>"
                   f"<td>{html.escape(ev['resource'])}</td><td><code>{html.escape(ev['command'])}</code></td>"
                   f"<td>{html.escape(ev['result'])}</td><td style='color:{badge}'><b>{html.escape(ev['status'])}</b></td>"
                   f"<td>{html.escape(ev['error'])}</td><td>{html.escape(ev['correction'])}</td>"
                   f"<td>{html.escape(ev['evidence'])}</td><td>{html.escape(ev['next'])}</td></tr>")
    last = rows[-1]['ts'] if rows else '-'
    OUT.write_text(f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">
<meta http-equiv="refresh" content="30"><title>META ALPHA — Activite en direct</title>
<style>body{{font-family:system-ui;margin:24px;background:#0d1117;color:#e6edf3}}
table{{border-collapse:collapse;width:100%;font-size:12.5px}}td,th{{border:1px solid #30363d;padding:5px 7px;vertical-align:top}}
th{{background:#161b22}}code{{color:#79c0ff}}.dot{{display:inline-block;width:10px;height:10px;border-radius:50%;background:#1a7f37}}</style></head>
<body><h2><span class="dot"></span> META ALPHA — Journal d'activite en direct</h2>
<p>Missions : {html.escape(missions or '-')} | Derniere mise a jour : {html.escape(last)} | Evenements : {len(rows)}</p>
<p>Blocages persistants : {html.escape(blocages or '-')}</p>
<table><tr><th>Horodatage (UTC)</th><th>Mission</th><th>Moteur</th><th>Action</th><th>Ressource</th><th>Commande</th><th>Resultat</th><th>Statut</th><th>Erreur</th><th>Correction</th><th>Preuve</th><th>Prochaine operation</th></tr>
{''.join(trs)}</table>
<p style="color:#57606a">Page regeneree a chaque cycle depuis reports/meta_alpha/activity/ACTIVITY.jsonl — aucun evenement fabrique; actualisation automatique toutes les 30 s.</p>
</body></html>""")
    print('evenements rendus:', len(rows))

if __name__ == '__main__':
    main()
