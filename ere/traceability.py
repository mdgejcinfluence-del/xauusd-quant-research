"""Tracabilite trader -> hypotheses -> experiences (correction seq547).

Chaine explicite et verifiable, construite depuis le dossier REEL du
trader (aucune donnee inventee): chaque observation porte un identifiant,
chaque hypothese cite ses observations sources, chaque experience cite
son hypothese. La selection automatique consomme cette chaine et donne
la priorite aux experiences derivees du trader non encore executees,
avant les familles generales du marche (MISSION B complementaire).
"""
from __future__ import annotations

import datetime as _dt
import json
import pathlib


def _episodes(trades: list) -> list:
    fmt = "%Y-%m-%d %H:%M:%S"
    eps = {}
    for t in trades:
        eps.setdefault(t["open_time"], []).append(t)
    out = []
    for k in sorted(eps):
        v = eps[k]
        duree = (_dt.datetime.strptime(v[0]["close_time"], fmt) - _dt.datetime.strptime(k, fmt)).total_seconds()
        out.append({"id": f"OBS-EP-{k[11:19].replace(':', '')}", "ouverture": k, "n_positions": len(v),
                    "duree_s": duree, "volumes": [t["volume"] for t in v], "resultats": [t["result"] for t in v]})
    return out


def build_chain(dossier_path: str) -> dict:
    raw = json.loads(pathlib.Path(dossier_path).read_text())
    trades = raw["trades"]
    eps = _episodes(trades)
    observations = [
        {"id": "OBS-ALLBUY", "fait": f"{len(trades)}/{len(trades)} transactions Buy observees", "niveau": "N1"},
        {"id": "OBS-BASKET", "fait": "3 episodes x 2 positions ouvertes a la meme seconde, fermees a la meme seconde",
         "niveau": "N1", "episodes": [e["id"] for e in eps]},
        {"id": "OBS-DUR", "fait": "durees d'episode: " + ", ".join(f"{e['duree_s']:.0f}s" for e in eps), "niveau": "N1"},
        {"id": "OBS-NOPRICE", "fait": "prix d'ouverture/cloture et fuseau absents du dossier", "niveau": "N1"},
        {"id": "OBS-BIO", "fait": "bio fournisseur: price-action, supports/resistances, structure (claim non verifie)",
         "niveau": "N0"},
    ]
    hypotheses = [
        {"id": "TA-1", "enonce": "entrees acheteuses groupees en panier apres impulsion haussiere courte",
         "sources": ["OBS-BASKET", "OBS-ALLBUY", "OBS-BIO"], "niveau": "N2",
         "prediction_divergente": "les impulsions haussieres 1min sont suivies d'une continuation mesurable a +1/+3min; l'hypothese nulle predit continuation ~0",
         "experience": {"id": "EXP-TA-1", "donnees": "ticks Dukascopy 20-27 nov 2026 (semaine d'activite du trader)",
                        "protocole_seq": 547}},
        {"id": "TA-2", "enonce": "gestion en panier a horizon tres court (sorties simultanees < 90s)",
         "sources": ["OBS-BASKET", "OBS-DUR"], "niveau": "N2",
         "prediction_divergente": "les paniers se ferment sur un critere commun (temps ou prix), pas position par position",
         "experience": {"id": "EXP-TA-2", "donnees": "subordonne a EXP-TA-1 et a des prix sources; non executable sans la piece discriminante",
                        "protocole_seq": None}},
        {"id": "TA-3", "enonce": "dependance au regime de volatilite lors des entrees",
         "sources": ["OBS-EP-040531", "OBS-EP-072204", "OBS-EP-101939"], "niveau": "N2",
         "prediction_divergente": "la volatilite realisee aux fenetres d'episode differe de la distribution du jour",
         "experience": {"id": "EXP-TA-3", "donnees": "fenetres des episodes sous scenarios de fuseau (officiel UNKNOWN); descriptif seulement",
                        "protocole_seq": None}},
        {"id": "TA-NULLE", "enonce": "echantillon partiel: aucune regularite identifiable", "sources": ["OBS-NOPRICE"],
         "niveau": "N2", "prediction_divergente": "toute experience derivee echoue a discriminer", "experience": None},
    ]
    return {"dossier": dossier_path, "provider_id": raw.get("provider_id"), "observations": observations,
            "episodes": eps, "hypotheses": hypotheses}


def next_trader_experiment(chain: dict, executed: set) -> dict | None:
    """Priorite MISSION A: premiere experience derivee du trader, prete et non executee."""
    for h in chain["hypotheses"]:
        exp = h.get("experience")
        if exp and exp.get("protocole_seq") and exp["id"] not in executed:
            return {"hypothese": h["id"], "experience": exp["id"], "enonce": h["enonce"],
                    "sources": h["sources"], "prediction_divergente": h["prediction_divergente"]}
    return None
