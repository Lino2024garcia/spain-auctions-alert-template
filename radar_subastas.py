#!/usr/bin/env python3
"""
Daily Spain Judicial & Insolvency Auctions Radar
Powered by Apify Actor: llogicalpha/spain-insolvency-auctions
Zero external dependencies (Python 3 standard library only).
"""

import csv
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ACTOR_ENDPOINT = (
    "https://api.apify.com/v2/acts/"
    "llogicalpha~spain-insolvency-auctions/run-sync-get-dataset-items"
)
STATE_FILE = Path("seen_lots.json")
CSV_FILE = Path("nuevas_subastas.csv")


def load_dotenv(path: Path = Path(".env")) -> None:
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def fetch_auctions(token: str, payload: dict) -> list[dict]:
    req = urllib.request.Request(
        ACTOR_ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=240) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore")
        sys.exit(f"Apify API error {exc.code}: {body[:400]}")


def send_telegram(bot_token: str, chat_id: str, lot: dict) -> None:
    val = lot.get("valoracion_eur")
    dep = lot.get("deposito_eur")
    val_str = f"{val:,.2f} EUR" if isinstance(val, (int, float)) else "N/A"
    dep_str = f"{dep:,.2f} EUR" if isinstance(dep, (int, float)) else "N/A"

    text = (
        f"Nueva subasta [{lot.get('portal', '').upper()}]\n"
        f"{lot.get('titulo', 'Sin titulo')}\n\n"
        f"Categoria: {lot.get('categoria') or 'N/A'}\n"
        f"Provincia: {lot.get('provincia') or 'N/A'} ({lot.get('localidad') or '-'})\n"
        f"Valoracion: {val_str}\n"
        f"Deposito: {dep_str}\n"
        f"Cierre: {lot.get('fecha_fin') or 'N/A'}\n"
        f"{lot.get('url', '')}"
    )

    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    req = urllib.request.Request(
        url,
        data=json.dumps({"chat_id": chat_id, "text": text}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20):
        pass


def main() -> None:
    load_dotenv()
    token = os.getenv("APIFY_TOKEN", "").strip()
    if not token or "REPLACE_WITH" in token:
        sys.exit("Error: configura APIFY_TOKEN en tu archivo .env o variable de entorno.")

    payload = {
        "portals": ["viasubasta", "procuradores", "eactivos"],
        "maxItemsPerPortal": int(os.getenv("MAX_ITEMS_PER_PORTAL", "30")),
        "includeDetails": True,
        "provincia": os.getenv("PROVINCIA", "").strip(),
    }
    if os.getenv("MIN_VALUATION_EUR", "").strip():
        payload["minValuationEur"] = int(os.getenv("MIN_VALUATION_EUR"))
    if os.getenv("MAX_VALUATION_EUR", "").strip():
        payload["maxValuationEur"] = int(os.getenv("MAX_VALUATION_EUR"))

    print("Consultando subastas en Apify (Viasubasta, Procuradores, Eactivos)...")
    items = fetch_auctions(token, payload)
    print(f"Lotes recibidos: {len(items)}")

    seen = set(json.loads(STATE_FILE.read_text(encoding="utf-8"))) if STATE_FILE.exists() else set()
    new_lots = []

    for item in items:
        key = f"{item.get('portal', '')}:{item.get('external_id', item.get('url', ''))}"
        if key not in seen:
            seen.add(key)
            new_lots.append(item)

    if not new_lots:
        print("Sin lotes nuevos respecto a la ultima ejecucion.")
        return

    fields = [
        "portal", "external_id", "titulo", "categoria", "provincia",
        "localidad", "valoracion_eur", "puja_minima_eur", "puja_actual_eur",
        "deposito_eur", "fecha_fin", "url",
    ]
    write_header = not CSV_FILE.exists()
    with CSV_FILE.open("a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        if write_header:
            writer.writeheader()
        writer.writerows(new_lots)

    STATE_FILE.write_text(json.dumps(sorted(seen), indent=2), encoding="utf-8")
    print(f"Guardados {len(new_lots)} lotes nuevos en {CSV_FILE}.")

    bot_token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if bot_token and chat_id:
        for lot in new_lots:
            send_telegram(bot_token, chat_id, lot)
        print(f"Enviadas {len(new_lots)} alertas a Telegram.")


if __name__ == "__main__":
    main()
