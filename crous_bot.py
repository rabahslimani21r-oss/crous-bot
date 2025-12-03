import requests
import time

# ========= CONFIG =========
TOKEN = "8286857233:AAGRbZo_sa0kU7D2YagZvmi82ORES8TEJy8"          # <-- Mets ton vrai token
CHANNEL = "@CrousFranceAlerte"
URL = "https://trouverunlogement.lescrous.fr/tools/42/search"
CHECK_INTERVAL = 300  # 5 min
# ==========================

sent_ids = set()

def send(msg):
    api = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    data = {"chat_id": CHANNEL, "text": msg, "parse_mode": "HTML"}
    requests.post(api, data=data)

def fetch_annonces():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Accept": "text/html",
    }

    r = requests.get(URL, headers=headers, timeout=10)
    if r.status_code != 200:
        return None

    html = r.text
    annonces = []
    blocks = html.split('class="tile__container"')

    for block in blocks[1:]:
        try:
            title = block.split('class="tile__title">')[1].split("<")[0]
            address = block.split('class="tile__address">')[1].split("<")[0]
            price = block.split('class="tile__price">')[1].split("<")[0]
            link = "https://trouverunlogement.lescrous.fr" + block.split('href="')[1].split('"')[0]

            annonces.append({
                "title": title.strip(),
                "address": address.strip(),
                "price": price.strip(),
                "link": link,
            })
        except:
            continue

    return annonces

def format_message(a):
    return (
        f"🏡 <b>{a['title']}</b>\n"
        f"📍 {a['address']}\n"
        f"💶 {a['price']}\n"
        f"🔗 {a['link']}"
    )

def main():
    send("🔍 Bot CROUS démarré (Render 24/7).")

    while True:
        annonces = fetch_annonces()

        if not annonces:
            time.sleep(CHECK_INTERVAL)
            continue

        for a in annonces:
            link = a["link"]
            if link not in sent_ids:
                sent_ids.add(link)
                send(format_message(a))

        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    main()
