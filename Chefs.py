import urllib.request
import urllib.parse
import json
import time
from datetime import datetime, timezone, timedelta

# ЗАМЕНИТЕ НА НОВЫЙ ТОКЕН ПОСЛЕ REVOKE В @BotFather
TOKEN = "9170754173:AAF6QhE4cQZLd-GU4fankESy4DP6g_9D_oY"

# Время: Москва (UTC+3), запрет с 21:00 до 00:00
TZ = timezone(timedelta(hours=3))
START_HOUR = 21
END_HOUR = 24

BASE_URL = f"https://telegram.org{TOKEN}/"


def api_request(method, params=None):
    url = BASE_URL + method
    if params:
        data = urllib.parse.urlencode(params).encode("utf-8")
        req = urllib.request.Request(url, data=data)
    else:
        req = urllib.request.Request(url)
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            return json.loads(response.read().decode("utf-8"))
    except Exception:
        return None


def is_restricted_time():
    now = datetime.now(TZ)
    return START_HOUR <= now.hour < END_HOUR


def main():
    offset = 0
    init = api_request("getUpdates", {"offset": -1})
    if init and init.get("result"):
        offset = init["result"][-1]["update_id"] + 1

    print("Бот запущен...")

    while True:
        updates = api_request("getUpdates", {"offset": offset, "timeout": 10})
        if not updates or not updates.get("ok"):
            time.sleep(2)
            continue

        for update in updates.get("result", []):
            offset = update["update_id"] + 1
            msg = update.get("message")
            if not msg:
                continue

            if msg.get("chat", {}).get("type") not in ("group", "supergroup"):
                continue

            if is_restricted_time():
                chat_id = msg["chat"]["id"]
                msg_id = msg["message_id"]
                user_name = msg.get("from", {}).get("first_name", "Пользователь")

                # Удаляем сообщение пользователя
                api_request("deleteMessage", {
                    "chat_id": chat_id,
                    "message_id": msg_id
                })

                # Пишем предупреждение
                res = api_request("sendMessage", {
                    "chat_id": chat_id,
                    "text": f"{user_name}, после 21:00 писать в группу нельзя. Пишите в личку!"
                })

                # Удаляем предупреждение бота через 5 секунд
                if res and res.get("ok"):
                    warn_id = res["result"]["message_id"]
                    time.sleep(5)
                    api_request("deleteMessage", {
                        "chat_id": chat_id,
                        "message_id": warn_id
                    })


if __name__ == "__main__":
    main()
