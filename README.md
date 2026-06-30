# Simple Telegram Bot (RU + KA) on Flask

A minimal automatic Telegram bot with two languages (Russian and Georgian), built for webhook mode and Vercel deployment.

## Features

- Language selection on `/start` (Russian / Georgian)
- Main menu with buttons:
  - Catalog
  - Order (city selection: Тбилиси, Батуми, Кутаиси, Рустави)
  - Payment (USDT TRC20)
  - Support
  - Balance (`0 GEL`)
- After city selection -> catalog + product buttons
- After product selection -> payment details
- After payment button -> bot stays silent (no extra message)
- Keyword `не нашел` / `не нашёл` -> second prewritten text + support
- No checks, no calculations, fully automatic flow

## Files

- `app.py` - Flask app + bot logic
- `requirements.txt` - Python dependencies
- `vercel.json` - Vercel routing/build config
- `test_bot.py` - small local test harness

## Environment Variables

- `TELEGRAM_BOT_TOKEN` - Telegram bot token
- `USDT_TRC20` - USDT TRC20 wallet
- `SUPPORT_URL` - operator/support link (example: `https://t.me/your_username`)
- `NOT_FOUND_TEXT_RU` - text for "не нашел"
- `NOT_FOUND_TEXT_KA` - text for Georgian not-found phrase

## Local run

```powershell
cd C:\Users\adizo\PycharmProjects\PythonProject\bot
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

## Run tests

```powershell
cd C:\Users\adizo\PycharmProjects\PythonProject\bot
python -m unittest test_bot.py -v
```

## Set Telegram webhook

```powershell
$TOKEN="<YOUR_BOT_TOKEN>"
$URL="https://<YOUR_VERCEL_DOMAIN>/webhook"
Invoke-RestMethod -Method Post -Uri "https://api.telegram.org/bot$TOKEN/setWebhook" -Body @{url=$URL}
```

After that, send `/start` to your bot.

