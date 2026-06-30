import os
from typing import Any, Dict, List, Optional

import requests
from flask import Flask, jsonify, request

app = Flask(__name__)

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "8951894348:AAE_BNhWJq7Z3mbKoQcxTDUenZE84PrzTqg")
TELEGRAM_API = f"https://api.telegram.org/bot{BOT_TOKEN}" if BOT_TOKEN else ""

USDT_TRC20 = os.getenv("USDT_TRC20", "TJUG1BuzaFXY6ZceTVbdVkqo6PCQ9eGT54")
SUPPORT_URL = os.getenv("SUPPORT_URL", "https://t.me/your_support")

NOT_FOUND_TEXT_RU = os.getenv(
    "NOT_FOUND_TEXT_RU",
    "Не нашли нужное? Напишите в поддержку, поможем вручную.",
)
NOT_FOUND_TEXT_KA = os.getenv(
    "NOT_FOUND_TEXT_KA",
    "ვერ იპოვეთ სასურველი? მოგვწერეთ მხარდაჭერაში, ხელით დაგეხმარებით.",
)

USER_STATE: Dict[int, Dict[str, Any]] = {}

MESSAGES = {
    "ru": {
        "welcome": "Добро пожаловать! Это простой бот-заказчик. Выберите язык.",
        "choose_lang": "Выберите язык / აირჩიეთ ენა:",
        "main_menu": "Главное меню:",
        "choose_city": "Выберите город:",
        "city_saved": "Город выбран: {city}",
        "catalog_text": "Каталог (пример):\n- Товар 1: 50 GEL\n- Товар 2: 80 GEL\n- Товар 3: 120 GEL",
        "choose_product": "Выберите товар кнопкой ниже:",
        "product_saved": "Вы выбрали: {product}",
        "payment_text": "Оплата:\nUSDT (TRC20): {usdt}",
        "balance": "Ваш баланс: 0 GEL",
        "support": "Связь с оператором: {url}",
        "not_found": NOT_FOUND_TEXT_RU,
        "pay_done": "Нажмите кнопку после оплаты:",
    },
    "ka": {
        "welcome": "მოგესალმებით! ეს არის მარტივი შეკვეთის ბოტი. აირჩიეთ ენა.",
        "choose_lang": "აირჩიეთ ენა / Выберите язык:",
        "main_menu": "მთავარი მენიუ:",
        "choose_city": "აირჩიეთ ქალაქი:",
        "city_saved": "ქალაქი არჩეულია: {city}",
        "catalog_text": "კატალოგი (მაგალითი):\n- პროდუქტი 1: 50 GEL\n- პროდუქტი 2: 80 GEL\n- პროდუქტი 3: 120 GEL",
        "choose_product": "აირჩიეთ პროდუქტი ქვემოთ მოცემული ღილაკით:",
        "product_saved": "თქვენ აირჩიეთ: {product}",
        "payment_text": "გადახდა:\nUSDT (TRC20): {usdt}",
        "balance": "თქვენი ბალანსი: 0 GEL",
        "support": "ოპერატორთან კავშირი: {url}",
        "not_found": NOT_FOUND_TEXT_KA,
        "pay_done": "გადახდის შემდეგ დააჭირეთ ღილაკს:",
    },
}

BUTTONS = {
    "ru": {
        "catalog": "Каталог",
        "order": "Заказать",
        "payment": "Оплата",
        "support": "Поддержка",
        "balance": "Баланс",
        "paid": "Я оплатил",
        "support_btn": "Открыть поддержку",
    },
    "ka": {
        "catalog": "კატალოგი",
        "order": "შეკვეთა",
        "payment": "გადახდა",
        "support": "მხარდაჭერა",
        "balance": "ბალანსი",
        "paid": "გადავიხადე",
        "support_btn": "მხარდაჭერის გახსნა",
    },
}

CITIES = ["Тбилиси", "Батуми", "Кутаиси", "Рустави"]
PRODUCTS = ["Товар 1", "Товар 2", "Товар 3"]


def get_lang(chat_id: int) -> str:
    return USER_STATE.get(chat_id, {}).get("lang", "ru")


def set_lang(chat_id: int, lang: str) -> None:
    USER_STATE.setdefault(chat_id, {})["lang"] = lang


def t(lang: str, key: str, **kwargs: Any) -> str:
    text = MESSAGES.get(lang, MESSAGES["ru"])[key]
    return text.format(**kwargs) if kwargs else text


def main_menu_keyboard(lang: str) -> Dict[str, Any]:
    b = BUTTONS[lang]
    return {
        "keyboard": [
            [{"text": b["catalog"]}, {"text": b["order"]}],
            [{"text": b["payment"]}, {"text": b["support"]}],
            [{"text": b["balance"]}],
        ],
        "resize_keyboard": True,
    }


def language_keyboard() -> Dict[str, Any]:
    return {
        "inline_keyboard": [
            [
                {"text": "Русский", "callback_data": "lang_ru"},
                {"text": "ქართული", "callback_data": "lang_ka"},
            ]
        ]
    }


def city_keyboard() -> Dict[str, Any]:
    rows = [[{"text": city, "callback_data": f"city:{city}"}] for city in CITIES]
    return {"inline_keyboard": rows}


def product_keyboard() -> Dict[str, Any]:
    rows = [[{"text": p, "callback_data": f"product:{p}"}] for p in PRODUCTS]
    return {"inline_keyboard": rows}


def paid_keyboard(lang: str) -> Dict[str, Any]:
    return {"inline_keyboard": [[{"text": BUTTONS[lang]["paid"], "callback_data": "paid"}]]}


def support_keyboard(lang: str) -> Optional[Dict[str, Any]]:
    if not SUPPORT_URL:
        return None
    return {
        "inline_keyboard": [
            [{"text": BUTTONS[lang]["support_btn"], "url": SUPPORT_URL}],
        ]
    }


def action_from_text(lang: str, text: str) -> Optional[str]:
    b = BUTTONS[lang]
    mapping = {
        b["catalog"]: "catalog",
        b["order"]: "order",
        b["payment"]: "payment",
        b["support"]: "support",
        b["balance"]: "balance",
    }
    return mapping.get(text)


def build_responses(update: Dict[str, Any]) -> List[Dict[str, Any]]:
    responses: List[Dict[str, Any]] = []

    if "callback_query" in update:
        callback = update["callback_query"]
        data = callback.get("data", "")
        chat_id = callback["message"]["chat"]["id"]
        lang = get_lang(chat_id)

        responses.append({
            "method": "answerCallbackQuery",
            "payload": {"callback_query_id": callback["id"]},
        })

        if data == "lang_ru":
            set_lang(chat_id, "ru")
            lang = "ru"
            responses.append({
                "method": "sendMessage",
                "chat_id": chat_id,
                "text": t(lang, "welcome") + "\n\n" + t(lang, "main_menu"),
                "reply_markup": main_menu_keyboard(lang),
            })
            return responses

        if data == "lang_ka":
            set_lang(chat_id, "ka")
            lang = "ka"
            responses.append({
                "method": "sendMessage",
                "chat_id": chat_id,
                "text": t(lang, "welcome") + "\n\n" + t(lang, "main_menu"),
                "reply_markup": main_menu_keyboard(lang),
            })
            return responses

        if data.startswith("city:"):
            city = data.split(":", 1)[1]
            USER_STATE.setdefault(chat_id, {})["city"] = city
            responses.append({
                "method": "sendMessage",
                "chat_id": chat_id,
                "text": t(lang, "city_saved", city=city),
            })
            responses.append({
                "method": "sendMessage",
                "chat_id": chat_id,
                "text": t(lang, "catalog_text") + "\n\n" + t(lang, "choose_product"),
                "reply_markup": product_keyboard(),
            })
            return responses

        if data.startswith("product:"):
            product = data.split(":", 1)[1]
            USER_STATE.setdefault(chat_id, {})["product"] = product
            responses.append({
                "method": "sendMessage",
                "chat_id": chat_id,
                "text": t(lang, "product_saved", product=product),
            })
            responses.append({
                "method": "sendMessage",
                "chat_id": chat_id,
                "text": t(lang, "payment_text", usdt=USDT_TRC20) + "\n\n" + t(lang, "pay_done"),
                "reply_markup": paid_keyboard(lang),
            })
            return responses

        if data == "paid":
            # User requested no message after payment confirmation.
            return responses

        return responses

    message = update.get("message", {})
    text = message.get("text", "").strip()
    chat = message.get("chat", {})
    chat_id = chat.get("id")
    if not chat_id:
        return responses

    lang = get_lang(chat_id)

    if text.lower() in {"/start", "start"}:
        responses.append({
            "method": "sendMessage",
            "chat_id": chat_id,
            "text": t(lang, "choose_lang"),
            "reply_markup": language_keyboard(),
        })
        return responses

    if text.lower() in {"не нашел", "не нашёл", "ver vipove", "ვერ ვიპოვე"}:
        responses.append({
            "method": "sendMessage",
            "chat_id": chat_id,
            "text": t(lang, "not_found") + f"\n{t(lang, 'support', url=SUPPORT_URL)}",
            "reply_markup": support_keyboard(lang),
        })
        return responses

    action = action_from_text(lang, text)

    if action == "catalog":
        responses.append({
            "method": "sendMessage",
            "chat_id": chat_id,
            "text": t(lang, "catalog_text") + "\n\n" + t(lang, "choose_product"),
            "reply_markup": product_keyboard(),
        })
    elif action == "order":
        responses.append({
            "method": "sendMessage",
            "chat_id": chat_id,
            "text": t(lang, "choose_city"),
            "reply_markup": city_keyboard(),
        })
    elif action == "payment":
        responses.append({
            "method": "sendMessage",
            "chat_id": chat_id,
            "text": t(lang, "payment_text", usdt=USDT_TRC20) + "\n\n" + t(lang, "pay_done"),
            "reply_markup": paid_keyboard(lang),
        })
    elif action == "support":
        responses.append({
            "method": "sendMessage",
            "chat_id": chat_id,
            "text": t(lang, "support", url=SUPPORT_URL),
            "reply_markup": support_keyboard(lang),
        })
    elif action == "balance":
        responses.append({
            "method": "sendMessage",
            "chat_id": chat_id,
            "text": t(lang, "balance"),
        })
    else:
        responses.append({
            "method": "sendMessage",
            "chat_id": chat_id,
            "text": t(lang, "main_menu"),
            "reply_markup": main_menu_keyboard(lang),
        })

    return responses


def send_to_telegram(method: str, payload: Dict[str, Any]) -> None:
    if not TELEGRAM_API:
        return
    requests.post(f"{TELEGRAM_API}/{method}", json=payload, timeout=15)


@app.route("/", methods=["GET"])
def health() -> Any:
    return jsonify({"ok": True, "service": "telegram-bot"})


@app.route("/webhook", methods=["POST"])
def webhook() -> Any:
    update = request.get_json(silent=True) or {}
    for item in build_responses(update):
        method = item["method"]
        payload = item.get("payload", {})
        if method == "sendMessage":
            payload = {
                "chat_id": item["chat_id"],
                "text": item["text"],
                **({"reply_markup": item["reply_markup"]} if item.get("reply_markup") else {}),
            }
        send_to_telegram(method, payload)
    return jsonify({"ok": True})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)

