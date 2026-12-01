# Eva — بوت تيليغرام بـ Claude

## 1. جيب التوكنات
- **Telegram**: هضر مع @BotFather → `/newbot` → خود التوكن.
- **Anthropic**: من https://console.anthropic.com → API Keys.

## 2. شغّل البوت
```bash
cd eva_bot
pip install -r requirements.txt
export TELEGRAM_BOT_TOKEN="..."
export ANTHROPIC_API_KEY="..."
export ALLOWED_USER_IDS="123456789"   # اختياري: غير نتا تقدر تهضر معاه
python bot.py
```

- الشخصية كاينة فـ `prompt.txt`، بدّل فيها اللي بغيتي.
- `/reset` كيمسح المحادثة.
- الموديل: `claude-opus-5-5` (تقدر تبدلو بـ `EVA_MODEL`).
- باش يبقى خدام 24/24 خصو سيرفر (Railway، Render، VPS…).
