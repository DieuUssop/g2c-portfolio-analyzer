"""
gain.py — Le gain réel de l'investisseur : en euros, et en pourcentage de l'argent qu'il a mis.

    argent investi  = le plus d'argent sorti de sa poche à un moment (maximum des apports nets) : une vente ou un
                      dividende réinvesti n'est pas compté deux fois ;
    déjà récupéré   = ce qui est ressorti depuis (ventes et dividendes non réinvestis) ;
    gain            = valeur actuelle + déjà récupéré − argent investi ;
    pourcentage     = gain ÷ argent investi.

Sur une période, même calcul : gain = variation de la valeur − argent ajouté (net des retraits) ; pourcentage = gain
÷ (valeur au début + argent ajouté pendant la période). « Depuis le début », la valeur de départ est nulle : on
retrouve exactement la définition ci-dessus. Aucune moyenne, aucune annualisation : ce que l'investisseur a gagné.
"""

import pandas as pd


def bilan(histo, valeur=None):
    """{"argent_investi", "argent_recupere", "gain", "rendement_reel"} depuis le premier achat. histo : résultat de
    Portfolio.historique ; valeur : valeur au dernier cours connu (par défaut, la dernière de l'historique)."""
    apports = histo["apports_nets"]
    investi = max(float(apports.max()), 0.0)
    valeur = float(histo["valeur"].iloc[-1]) if valeur is None else float(valeur)
    gain = valeur - float(apports.iloc[-1])
    return {"argent_investi": investi, "argent_recupere": investi - float(apports.iloc[-1]), "gain": gain,
            "rendement_reel": gain / investi if investi > 0.005 else None}


def suivre(histo, depuis=None):
    """Gain jour par jour depuis `depuis` (dernier jour AVANT la période ; None : depuis le premier achat).
    Tableau : valeur, apports (argent engagé), gain (euros), pct (fraction de l'argent engagé, NaN si nul)."""
    if depuis is None:
        morceau, valeur0, apports0 = histo, 0.0, 0.0
    else:
        morceau = histo.loc[pd.Timestamp(depuis):]
        valeur0, apports0 = float(morceau["valeur"].iloc[0]), float(morceau["apports_nets"].iloc[0])
    ajoute = morceau["apports_nets"] - apports0
    gain = morceau["valeur"] - valeur0 - ajoute
    base = valeur0 + ajoute.cummax().clip(lower=0)
    return pd.DataFrame({"valeur": morceau["valeur"], "apports": morceau["apports_nets"], "gain": gain,
                         "pct": gain.where(base > 0.005) / base.where(base > 0.005)})


def sur_periode(histo, debut, fin):
    """(gain en euros, part) entre deux dates ; debut : dernier jour AVANT la période. Part : None si rien n'était investi."""
    apres = histo.loc[:fin].iloc[-1]
    avant = histo.loc[:debut]
    valeur0, apports0 = (float(avant["valeur"].iloc[-1]), float(avant["apports_nets"].iloc[-1])) if len(avant) else (0.0, 0.0)
    ajoute = histo.loc[histo.index > debut].loc[:fin, "apports_nets"].max() - apports0
    gain = float(apres["valeur"]) - valeur0 - (float(apres["apports_nets"]) - apports0)
    base = valeur0 + max(float(ajoute), 0.0)
    return gain, gain / base if base > 0.005 else None


def seance(histo, valeur):
    """(gain, part) de la dernière séance : de l'avant-dernier jour connu à la valeur d'aujourd'hui. None avec moins de deux jours."""
    if len(histo) < 2:
        return None
    avant, ajoute = float(histo["valeur"].iloc[-2]), float(histo["apports_nets"].iloc[-1] - histo["apports_nets"].iloc[-2])
    base = avant + max(ajoute, 0.0)
    return (float(valeur) - avant - ajoute, (float(valeur) - avant - ajoute) / base) if base > 0.005 else None


def par_mois(histo):
    """Gain de chaque mois civil : tableau annee, mois, gain (euros), part (de la valeur au début du mois et de l'argent ajouté)."""
    lignes = []
    for periode in histo.index.to_period("M").unique():
        gain, part = sur_periode(histo, periode.start_time - pd.Timedelta(days=1), periode.end_time)
        lignes.append({"annee": periode.year, "mois": periode.month, "gain": gain, "part": part or 0.0})
    return pd.DataFrame(lignes, columns=["annee", "mois", "gain", "part"])
