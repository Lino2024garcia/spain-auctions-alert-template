# Spain Judicial & Insolvency Auctions Alert Template (n8n + Python)

Ready-to-use automation templates to monitor active **Spanish judicial and insolvency auctions** (*subastas concursales y judiciales*) across **Subastas Procuradores**, **Viasubasta**, and **Eactivos**, deduplicate lots automatically, and receive daily alerts via **Telegram** or **CSV**.

Powered by the lightweight Apify Actor:
**[Spain Insolvency & Judicial Auctions Scraper](https://apify.com/llogicalpha/spain-insolvency-auctions)** (128 MB RAM, browserless, unified JSON schema).

---

## What is included

| File | Description |
| :--- | :--- |
| `n8n_workflow_telegram_radar.json` | Importable n8n workflow with daily schedule, province/budget filtering, built-in deduplication (`portal:external_id`), and Telegram alerts. |
| `radar_subastas.py` | Zero-dependency Python 3 script (standard library only) that queries the API, tracks seen lots in `seen_lots.json`, exports new matches to `nuevas_subastas.csv`, and optionally pings Telegram. |
| `.env.example` | Configuration template for filters and API tokens. |

---

## Option 1: n8n Workflow (No-Code / Low-Code)

1. Create a free Apify account ($5/month free credit included — enough for ~600 auction lots/month) and copy your API token from **Settings -> Integrations**.
2. Open n8n and import `n8n_workflow_telegram_radar.json`.
3. In the **Fetch Spanish Auctions (Apify)** node:
   - Replace `YOUR_APIFY_API_TOKEN` in the `Authorization` header.
   - Adjust `provincia`, `minValuationEur`, and `maxValuationEur` in the JSON body (leave `provincia` empty for all of Spain).
4. Connect your Telegram credentials in **Send Telegram Alert** and set `YOUR_TELEGRAM_CHAT_ID`.
5. Activate the workflow. It only sends notifications for brand-new auction lots.

---

## Option 2: Python Script (Zero Dependencies)

No `pip install` needed — runs on any Linux/macOS/Windows machine with Python 3.9+:

```bash
git clone https://github.com/Lino2024garcia/spain-auctions-alert-template.git
cd spain-auctions-alert-template
cp .env.example .env
# Edit .env with your APIFY_TOKEN and desired province/price range
python3 radar_subastas.py
```

Schedule it once a day with `cron` on Linux:

```bash
0 8 * * * cd /path/to/spain-auctions-alert-template && /usr/bin/python3 radar_subastas.py >> radar.log 2>&1
```

---

## Español — Plantilla de Alertas de Subastas Concursales y Judiciales en España

Automatiza un **radar diario de subastas concursales en España** unificando **Viasubasta, Subastas Procuradores y Eactivos** en un solo flujo sin duplicados:

- Filtra directamente por provincia (Madrid, Valencia, Barcelona, Málaga, Alicante, etc.) y valoración mínima/máxima en euros.
- Importa `n8n_workflow_telegram_radar.json` en **n8n** o ejecuta `radar_subastas.py` (sin librerías externas) para exportar novedades a Excel/CSV y recibir avisos en Telegram.
- Con los **$5 gratuitos mensuales** de Apify puedes rastrear en torno a **600 lotes al mes sin pagar** usando el Actor [Spain Insolvency & Judicial Auctions Scraper](https://apify.com/llogicalpha/spain-insolvency-auctions).
