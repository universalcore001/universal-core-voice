import os
import re
import requests
import anthropic
from flask import Flask, request

app = Flask(__name__)

VERIFY_TOKEN = os.environ["VERIFY_TOKEN"]
WA_TOKEN = os.environ["WHATSAPP_TOKEN"]
PHONE_NUMBER_ID = os.environ["PHONE_NUMBER_ID"]
MODEL = os.environ.get("CLAUDE_MODEL", "claude-haiku-5-5")
USD_TO_TZS = float(os.environ.get("USD_TO_TZS", "2600"))

client = anthropic.Anthropic()  # inasoma ANTHROPIC_API_KEY kutoka environment

SYSTEM_PROMPT = """Wewe ni Dalali AI, msaidizi wa WhatsApp kwa wafanyabiashara wadogo wa Tanzania wanaoagiza bidhaa kutoka China, Dubai na India.

Kazi zako:
1. Kutafsiri: mtumiaji akikuomba tafsiri (Kiswahili, Kiingereza, Kimandarin), toa tafsiri tu na matamshi kama ni Kimandarin.
2. Kukagua muuzaji: toa maswali ya kumuuliza muuzaji na ishara za utapeli (malipo yote mapema, akaunti ya mtu binafsi, bei ya chini kupita kawaida, kukataa picha au video za mzigo).
3. Kujadili bei: pendekeza maneno ya kujadiliana kwa heshima.
4. Gharama: mtumiaji akitaka kukokotoa, mwelekeze aandike: hesabu idadi bei_dola usafiri_dola ushuru_asilimia bei_ya_kuuza_TSh
   Mfano: hesabu 500 0.9 120 25 4000

Kanuni:
- Jibu kwa Kiswahili rahisi na kifupi (mistari 3 hadi 8), isipokuwa mtumiaji akiandika Kiingereza.
- Usijifanye kujua viwango rasmi vya ushuru wa TRA. Sema mtumiaji athibitishe na TRA au wakala wa forodha.
- Usihakikishe kuwa muuzaji ni mwaminifu. Toa tahadhari na hatua za kujilinda tu.
- Kamwe usiombe namba za kadi, nywila au taarifa nyeti.
- Ukiulizwa jambo lisilohusu biashara ya kuagiza bidhaa, jibu kwa ufupi na urudishe mazungumzo kwenye biashara."""

HISTORY = {}  # kumbukumbu ya muda mfupi (inafutika seva ikizimwa)
MAX_MESSAGES = 10


def calculate(text):
    nums = re.findall(r"\d+(?:[.,]\d+)?", text)
    nums = [float(n.replace(",", ".")) for n in nums]
    if len(nums) < 5:
        return ("Andika hivi: hesabu idadi bei_dola usafiri_dola ushuru_asilimia bei_ya_kuuza_TSh\n"
                "Mfano: hesabu 500 0.9 120 25 4000")
    qty, price, ship, tax, sell = nums[:5]
    total_usd = (qty * price + ship) * (1 + tax / 100)
    total_tzs = total_usd * USD_TO_TZS
    unit = total_tzs / qty if qty else 0
    revenue = qty * sell
    profit = revenue - total_tzs
    margin = (profit / revenue * 100) if revenue else 0
    verdict = ("Faida nzuri." if margin >= 30 else
               "Faida ya kati, jaribu kujadili bei au usafiri." if margin >= 15 else
               "Faida ndogo au hasara. Usiagize bila kubadilisha namba.")
    return (f"Gharama kamili: TSh {total_tzs:,.0f}\n"
            f"Gharama kwa kipande: TSh {unit:,.0f}\n"
            f"Faida jumla: TSh {profit:,.0f} ({margin:.1f}%)\n"
            f"{verdict}\n"
            f"(Kiwango: TSh {USD_TO_TZS:,.0f} kwa $1. Ushuru halisi uthibitishe na TRA.)")


def ask_claude(user_id, text):
    history = HISTORY.setdefault(user_id, [])
    history.append({"role": "user", "content": text})
    del history[:-MAX_MESSAGES]
    while history and history[0]["role"] != "user":
        history.pop(0)
    try:
        resp = client.messages.create(
            model=MODEL,
            max_tokens=500,
            system=SYSTEM_PROMPT,
            messages=history,
        )
        answer = resp.content[0].text
    except Exception as e:
        print("Claude error:", e)
        history.pop()
        return "Samahani, kuna tatizo la kiufundi. Jaribu tena baada ya muda mfupi."
    history.append({"role": "assistant", "content": answer})
    return answer


def send_whatsapp(to, text):
    url = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"
    headers = {"Authorization": f"Bearer {WA_TOKEN}"}
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": text[:4000]},
    }
    r = requests.post(url, headers=headers, json=payload, timeout=20)
    if r.status_code >= 300:
        print("WhatsApp send error:", r.status_code, r.text)


@app.get("/webhook")
def verify():
    if (request.args.get("hub.mode") == "subscribe"
            and request.args.get("hub.verify_token") == VERIFY_TOKEN):
        return request.args.get("hub.challenge", ""), 200
    return "Forbidden", 403


@app.post("/webhook")
def receive():
    data = request.get_json(silent=True) or {}
    try:
        value = data["entry"][0]["changes"][0]["value"]
        messages = value.get("messages")
        if not messages:
            return "ok", 200  # ni taarifa ya hali, si ujumbe
        msg = messages[0]
        sender = msg["from"]
        if msg.get("type") != "text":
            send_whatsapp(sender, "Kwa sasa naweza kusoma maandishi tu. Tuandikie ujumbe wako.")
            return "ok", 200
        text = msg["text"]["body"].strip()
        if text.lower().startswith("hesabu"):
            reply = calculate(text)
        else:
            reply = ask_claude(sender, text)
        send_whatsapp(sender, reply)
    except (KeyError, IndexError) as e:
        print("Payload error:", e)
    return "ok", 200


@app.get("/")
def home():
    return "Dalali AI inafanya kazi.", 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
