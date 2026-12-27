"""
cryptos.py — Les cryptoactifs : symbole, nom, ticker Yahoo Finance (« Bitcoin », « BTC », « XBT » -> « BTC-EUR »).

Yahoo Finance cote chaque cryptoactif par paire : « BTC-EUR » en euros, « BTC-USD » en dollars. Quand deux cryptoactifs
partagent un symbole, il ajoute un numéro au moins ancien : « UNI7083-EUR » est Uniswap.
"""

import re
import unicodedata

NOMS = {
    "BTC": "Bitcoin", "ETH": "Ethereum", "SOL": "Solana", "XRP": "XRP", "BNB": "BNB", "ADA": "Cardano", "DOGE": "Dogecoin", "TRX": "TRON",
    "DOT": "Polkadot", "AVAX": "Avalanche", "LINK": "Chainlink", "LTC": "Litecoin", "BCH": "Bitcoin Cash", "XLM": "Stellar", "ATOM": "Cosmos",
    "XTZ": "Tezos", "ALGO": "Algorand", "NEAR": "NEAR Protocol", "ICP": "Internet Computer", "FIL": "Filecoin", "ETC": "Ethereum Classic",
    "AAVE": "Aave", "XMR": "Monero", "SHIB": "Shiba Inu", "VET": "VeChain", "HBAR": "Hedera", "SAND": "The Sandbox", "MANA": "Decentraland",
    "CRO": "Cronos", "ZEC": "Zcash", "DASH": "Dash", "USDT": "Tether", "USDC": "USD Coin", "EURC": "EURC", "UNI": "Uniswap", "POL": "Polygon",
    "SUI": "Sui", "TON": "Toncoin", "PEPE": "Pepe", "APT": "Aptos", "ARB": "Arbitrum", "GRT": "The Graph", "TAO": "Bittensor", "HYPE": "Hyperliquid",
}
SYMBOLES_YAHOO = {"UNI": "UNI7083", "POL": "POL28321", "SUI": "SUI20947", "TON": "TON11419", "PEPE": "PEPE24478", "APT": "APT21794", "ARB": "ARB11841",
                  "GRT": "GRT6719", "TAO": "TAO22974", "HYPE": "HYPE32196"}
AUTRES_NOMS = {"XBT": "BTC", "ETHER": "ETH", "RIPPLE": "XRP", "MATIC": "POL", "TETHER USD": "USDT", "BINANCE COIN": "BNB", "NEAR": "NEAR", "AVALANCHE AVAX": "AVAX"}
DEVISES = ("EUR", "USD", "GBP", "CHF", "CAD", "JPY", "AUD")
CLASSE = "Cryptoactifs"

_PAIRE = re.compile(r"^([A-Z0-9]{2,12})[-/: ]?(" + "|".join(DEVISES) + r")$")


def plat(texte):
    texte = unicodedata.normalize("NFKD", str(texte)).encode("ascii", "ignore").decode().upper()
    return " ".join(re.sub(r"[^A-Z0-9 ]", " ", texte).split())


_PAR_NOM = {**{plat(nom): symbole for symbole, nom in NOMS.items()}, **AUTRES_NOMS}


def ticker(symbole, devise="EUR"):
    """« BTC » -> « BTC-EUR » ; « UNI » -> « UNI7083-EUR »."""
    return f"{SYMBOLES_YAHOO.get(symbole, symbole)}-{devise if devise in DEVISES else 'EUR'}"


def est_une_crypto(code):
    """Vrai pour un ticker de cryptoactif de Yahoo Finance : « BTC-EUR », « UNI7083-USD », même absent de la table."""
    return bool(re.fullmatch(r"[A-Z0-9]{2,12}-(?:" + "|".join(DEVISES) + ")", str(code)))


def nom(code):
    """« BTC-EUR » -> « Bitcoin », ou "" si le cryptoactif n'est pas dans la table."""
    symbole = str(code).rsplit("-", 1)[0]
    return NOMS.get(next((s for s, y in SYMBOLES_YAHOO.items() if y == symbole), symbole), "")


def reconnaitre(texte, devise="EUR"):
    """(ticker, nom) d'un cryptoactif désigné sans ambiguïté : paire (« BTC/EUR », « ETHUSD »), nom (« Bitcoin », « Bitcoin
    (BTC) ») ou code de Trade Republic (« XF000BTC0017 »). None sinon : « BTC » seul est aussi un fonds coté à New York."""
    brut = str(texte or "").strip().upper()
    m = re.fullmatch(r"XF000([A-Z]{3,4})\d+", brut)
    if m and m[1] in NOMS:
        return ticker(m[1], devise), NOMS[m[1]]
    if est_une_crypto(brut):
        symbole, paire = brut.rsplit("-", 1)
        brut = ticker(symbole, paire)                                          # « UNI-EUR » -> « UNI7083-EUR »
        return brut, nom(brut)
    m = _PAIRE.match(brut)
    if m and (m[1] in NOMS or m[1] in AUTRES_NOMS):
        symbole = AUTRES_NOMS.get(m[1], m[1])
        return ticker(symbole, m[2]), NOMS[symbole]
    m = re.fullmatch(r"(.+?)\s*\(([A-Z0-9]{2,6})\)", brut)                     # « Bitcoin (BTC) »
    if m and _PAR_NOM.get(plat(m[1])) == AUTRES_NOMS.get(m[2], m[2]):
        brut = m[1]
    symbole = _PAR_NOM.get(plat(brut))
    if symbole and plat(brut) not in NOMS:                                    # « XRP », « BNB », « DASH » : symbole seul, ambigu
        return ticker(symbole, devise), NOMS[symbole]
    return None
