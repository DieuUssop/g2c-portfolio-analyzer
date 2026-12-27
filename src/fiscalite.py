"""
fiscalite.py — Quels titres peuvent être logés dans un PEA ?

Le PEA est réservé aux actions de sociétés dont le siège est dans l'Union européenne ou l'Espace économique européen, et
aux fonds éligibles. Le logiciel ne calcule pas l'impôt : il dépend de chaque situation.
"""

# Pays de l'Union européenne et de l'EEE (éligibilité PEA)
PAYS_EEE = {
    "France", "Allemagne", "Pays-Bas", "Belgique", "Luxembourg", "Italie", "Espagne", "Portugal",
    "Irlande", "Autriche", "Finlande", "Danemark", "Suède", "Grèce", "Pologne", "Tchéquie",
    "Hongrie", "Roumanie", "Bulgarie", "Croatie", "Slovénie", "Slovaquie", "Estonie", "Lettonie",
    "Lituanie", "Chypre", "Malte", "Norvège", "Islande", "Liechtenstein",
}
# Fonds indiciels connus pour être éligibles au PEA (réplication synthétique)
ETF_ELIGIBLES_PEA = {"CW8.PA", "ESE.PA"}


def eligibilite_pea(positions):
    """Part de la valeur du portefeuille éligible au PEA.

    Éligibles : actions de sociétés dont le siège est dans l'UE / l'EEE, et
    fonds éligibles connus, dont les ETF éligibles par réplication synthétique (swap) : « Amundi PEA
    S&P 500 » détient des actions européennes mais suit le S&P 500. Un ETF coté à Paris sur un indice
    hors Europe sans « PEA » dans son nom n'est pas compté éligible. Les actions américaines, britanniques (depuis le
    Brexit), suisses ou japonaises ne le sont pas, ni les fonds obligataires
    et l'or (le PEA est réservé aux actions).
    Renvoie (part éligible, liste des titres non éligibles).
    """
    from .classement import ETF_PEA_SYNTHETIQUES
    eligible = [
        (t in ETF_ELIGIBLES_PEA) or (t in ETF_PEA_SYNTHETIQUES) or bool(p.get("pea_synthetique", False))
        or (str(p.get("pays", "")) in PAYS_EEE and p.get("classe", "Actions") == "Actions"
            and p.get("region", "Europe") in ("Europe", "", None))
        for t, p in positions.iterrows()
    ]
    valeurs = positions["valeur"]
    part = float(valeurs[eligible].sum() / valeurs.sum()) if valeurs.sum() else 0.0
    non_eligibles = [t for t, e in zip(positions.index, eligible) if not e]
    return part, non_eligibles
