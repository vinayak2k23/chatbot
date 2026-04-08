from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
import webbrowser
import re
import os
from serpapi.google_search import GoogleSearch

load_dotenv()

app = Flask(__name__)

# ---------- Utilities ----------
def normalize_text(s: str) -> str:
    s = s.lower()
    s = re.sub(r"[^a-z0-9\s\-\+/()]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s

def build_open_url_from_text(user_text: str) -> str:
    """
    Build a URL from commands like:
    - 'open google'
    - 'open wikipedia.org'
    - 'open https://example.gov'
    - 'open youtube.com/watch?v=abc'
    """
    m = re.search(r"\bopen\b\s+(.+)$", user_text, flags=re.I)
    if not m:
        return ""
    raw = m.group(1).strip()
    raw = re.sub(r"[!?.]+$", "", raw)
    raw = re.sub(r"^(the|a|an)\s+", "", raw, flags=re.I)
    raw = re.sub(r"^(website|site)\s+", "", raw, flags=re.I)

    if re.match(r"^(https?://)", raw, flags=re.I):
        return raw

    dom_match = re.search(r"([a-z0-9\-]+(?:\.[a-z0-9\-]+)+)([/:].*)?$", raw, flags=re.I)
    if dom_match:
        domain = dom_match.group(1)
        path = dom_match.group(2) or ""
        return f"https://{domain}{path}"

    base = re.sub(r"[^a-z0-9\-]", "", raw.lower())
    if not base:
        return ""
    return f"https://www.{base}.com"

# ---------- Canned responses ----------
RESPONSES = {
    "hello": "Hello! How can I assist you today? 😊",
    "hi": "Hi there! How can I help you? 👋",
    "hey": "Hey! What can I do for you? 🙌",
    "good morning": "Good morning! ☀️ How can I help you today?",
    "good evening": "Good evening! 🌙 What would you like to know?",
    "howdy": "Howdy! 🤠 What's on your mind?",
    "bye": "Goodbye! Have a great day! 👋",
    "thank you": "You're welcome! Happy to help! 😊",
    "thanks": "No problem! Let me know if you need anything else! 🙂",
}
RESPONSES_NORM = {normalize_text(k): v for k, v in RESPONSES.items()}

GREETINGS = list(RESPONSES.keys())

def detect_greeting(text: str):
    t = text.lower().strip()
    for g in GREETINGS:
        if re.search(rf"(^|\b){re.escape(g)}\b", t, flags=re.I):
            return g
    return None

# ---------- SerpAPI Search ----------
def fetch_serpapi_results(query: str) -> str:
    """Search Google via SerpAPI and return a formatted answer."""
    try:
        api_key = os.getenv("SERPAPI_API_KEY")
        if not api_key:
            return "⚠️ SerpAPI key not configured. Please set SERPAPI_API_KEY in your .env file."

        search = GoogleSearch({
            "q": query,
            "api_key": api_key,
            "num": 5,
            "hl": "en",
            "gl": "us",
        })
        results = search.get_dict()

        # 1) Try the Answer Box / Knowledge Graph first for concise answers
        if "answer_box" in results:
            ab = results["answer_box"]
            # Direct answer (e.g. calculator, unit conversion, quick facts)
            if "answer" in ab:
                return ab["answer"]
            if "snippet" in ab:
                return ab["snippet"]
            if "snippet_highlighted_words" in ab:
                return " ".join(ab["snippet_highlighted_words"])

        if "knowledge_graph" in results:
            kg = results["knowledge_graph"]
            parts = []
            if "title" in kg:
                parts.append(f"**{kg['title']}**")
            if "type" in kg:
                parts.append(f"({kg['type']})")
            if "description" in kg:
                parts.append(f"\n{kg['description']}")
            if parts:
                return " ".join(parts)

        # 2) Organic search results
        snippets = []
        for r in results.get("organic_results", [])[:3]:
            if "snippet" in r:
                title = r.get("title", "")
                snippet = r["snippet"]
                snippets.append(f"🔹 {title}\n{snippet}")

        if snippets:
            return "\n\n".join(snippets)

        return "Sorry, I couldn't find relevant information for that query. 🤔"

    except Exception as e:
        return f"⚠️ Error while searching: {str(e)}"

# ---------- Routes ----------
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json.get("message", "").strip()
    if not user_message:
        return jsonify({"reply": "Please type a message!"})

    user_message_l = user_message.lower().strip()
    user_message_n = normalize_text(user_message)

    # 1) Open command (supports any TLD/full URL)
    if re.search(r"\bopen\b", user_message_l):
        try:
            url = build_open_url_from_text(user_message)
            if url:
                webbrowser.open(url)
                display = re.sub(r"^https?://", "", url)
                return jsonify({"reply": f"Opening {display}... 🔗"})
            else:
                return jsonify({"reply": "Sorry, I couldn't understand which site to open."})
        except Exception:
            return jsonify({"reply": "Sorry, I couldn't open that site."})

    # 2) Exact canned responses (greetings, thanks, bye)
    if user_message_n in RESPONSES_NORM:
        return jsonify({"reply": RESPONSES_NORM[user_message_n]})

    # 3) Greeting detection (partial match)
    greet = detect_greeting(user_message_l)
    if greet and len(user_message.split()) <= 4:
        reply = RESPONSES.get(greet, "Hello! How can I assist you today?")
        return jsonify({"reply": reply})

    # 4) Everything else → SerpAPI Google Search
    return jsonify({"reply": fetch_serpapi_results(user_message)})

if __name__ == "__main__":
    app.run(debug=True)