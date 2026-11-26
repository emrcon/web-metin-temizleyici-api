import re
from flask import Flask, request, jsonify
import requests
from bs4 import BeautifulSoup

app = Flask(__name__)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def metni_temizle(soup):
    for tag in soup(["script", "style", "nav", "footer", "aside", "noscript", "svg"]):
        tag.decompose()

    satirlar = []
    for raw in soup.get_text("\n").splitlines():
        temiz = re.sub(r"\s+", " ", raw).strip()
        if len(temiz) >= 3:
            satirlar.append(temiz)

    return "\n".join(satirlar)

@app.route("/temizle", methods=["GET"])
def temizle():
    url = request.args.get("url", "").strip()
    if not url:
        return jsonify({"hata": "url parametresi zorunlu"}), 400

    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "html.parser")
        baslik = re.sub(r"\s+", " ", soup.title.string).strip() if soup.title and soup.title.string else "Baslik Yok"
        metin = metni_temizle(soup)

        return jsonify({
            "url": url,
            "baslik": baslik,
            "karakter_sayisi": len(metin),
            "metin": metin[:1500]
        })
    except Exception as e:
        return jsonify({"url": url, "hata": str(e)}), 400

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
