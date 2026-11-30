"""Owner-only diagnostic for a channel under the owner's control."""
import json
import os
import time
import urllib.request
import urllib.error

TOKEN = os.environ["BOT_TOKEN"]
OWNER = int(os.environ["OWNER_ID"])
CHANNEL = int(os.environ["TEST_CHANNEL_ID"])

def api(method, **params):
    request = urllib.request.Request(
        "https://api.telegram.org/bot" + TOKEN + "/" + method,
        data=json.dumps(params).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        return json.loads(exc.read())

def reply(message):
    api("sendMessage", chat_id=OWNER, text=message)

def run():
    me = api("getMe")
    if not me.get("ok"):
        raise RuntimeError("Bot authentication failed")
    bot_id = me["result"]["id"]
    member = api("getChatMember", chat_id=CHANNEL, user_id=OWNER)
    if not member.get("ok") or member["result"]["status"] != "creator":
        raise RuntimeError("Test channel must be owned by OWNER_ID; add bot as administrator.")
    print("Owner-only diagnostic started")
    offset = 0
    while True:
        try:
            result = api("getUpdates", offset=offset, timeout=25,
                         allowed_updates=["message", "channel_post"])
            if not result.get("ok"):
                time.sleep(5)
                continue
            for update in result["result"]:
                offset = update["update_id"] + 1
                post = update.get("channel_post")
                if post and post["chat"]["id"] == CHANNEL:
                    reply("Test channel post received. Message ID: %s; protected: %s" %
                          (post["message_id"], bool(post.get("has_protected_content"))))
                msg = update.get("message", {})
                if msg.get("chat", {}).get("type") != "private" or msg.get("from", {}).get("id") != OWNER:
                    continue
                text = msg.get("text", "").strip()
                if text == "/start":
                    reply("Owner-only diagnostic. Post your own sample media in your test channel. Use /test MESSAGE_ID to check normal Telegram forwarding.")
                elif text.startswith("/test "):
                    try:
                        mid = int(text.split()[1])
                        if mid <= 0:
                            raise ValueError()
                    except ValueError:
                        reply("Usage: /test MESSAGE_ID")
                        continue
                    result = api("forwardMessage", chat_id=OWNER, from_chat_id=CHANNEL, message_id=mid)
                    reply("Normal forwarding succeeded." if result.get("ok") else
                          "Normal forwarding rejected: " + str(result.get("description", "Unknown error")))
        except (OSError, ValueError, KeyError):
            print("Temporary polling error")
            time.sleep(5)

if __name__ == "__main__":
    run()
