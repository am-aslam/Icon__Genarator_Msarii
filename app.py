from flask import Flask, request, jsonify
from flask_cors import CORS
from PIL import Image, ImageDraw, ImageFont
from gpt4all import GPT4All
import os, json, random, base64, hashlib, difflib
from io import BytesIO

app = Flask(__name__)
CORS(app)

MODEL_DIR = r"C:\Users\91811\models"
MODEL_FILE = "Llama-3.2-3B-Instruct-Q4_0.gguf"

model_path = os.path.join(MODEL_DIR, MODEL_FILE)
model_name = os.path.splitext(MODEL_FILE)[0]

gpt_model = None
print("Checking for local model...")

if os.path.exists(model_path):
    try:
        print(f"Loading LLaMA 3 model: {MODEL_FILE}")
        gpt_model = GPT4All(model_name=model_name, model_path=MODEL_DIR)
        print("LLaMA 3 model loaded successfully!")
    except Exception as e:
        print("Failed to load model:", e)
else:
    print(f"Model file not found at {model_path}. Using fallback emoji logic only.")


EMOJI_MAP = {
    "nature": "🌿", "tree": "🌳", "leaf": "🍃", "flower": "🌸",
    "football": "⚽", "goal": "🥅", "trophy": "🏆",
    "music": "🎵", "guitar": "🎸", "microphone": "🎤",
    "code": "💻", "robot": "🤖", "rocket": "🚀",
    "art": "🎨", "paint": "🖌️", "gallery": "🖼️",
    "default": "✨"
}

SAVED_DIR = "saved_icons"
os.makedirs(SAVED_DIR, exist_ok=True)


def fuzzy_lookup_emoji(word):
    if word in EMOJI_MAP:
        return EMOJI_MAP[word]
    best_match = difflib.get_close_matches(word, EMOJI_MAP.keys(), n=1, cutoff=0.5)
    return EMOJI_MAP.get(best_match[0], None) if best_match else None


def parse_model_response_for_emojis(resp_text, n=3):
    parts = [p.strip() for p in resp_text.replace("\n", " ").split(",") if p.strip()]
    emojis = []
    for p in parts:
        if any(ord(ch) > 1000 for ch in p):
            emojis.append(p)
        else:
            emoji = fuzzy_lookup_emoji(p.lower())
            if emoji:
                emojis.append(emoji)
    while len(emojis) < n:
        emojis.append(random.choice(list(EMOJI_MAP.values())))
    return emojis[:n]


def choose_emojis(text, n=3):
    if not text:
        return [EMOJI_MAP["default"]] * n

    if gpt_model:
        prompt = f"You are an emoji suggestion assistant.\nSuggest {n} emojis for the phrase: '{text}'.\nRespond only with emojis or single keywords separated by commas.\n and must want the icon relevant to the text.\nmake all icon deffernt from each other.\n make every icon relevant to the text.\n and every icon in the center of the image."
        try:
            with gpt_model.chat_session():
                response = gpt_model.generate(prompt, max_tokens=50, temp=0.6)
            return parse_model_response_for_emojis(response, n)
        except Exception as e:
            print("LLaMA 3 generation failed:", e)


    found = []
    for w in text.lower().split():
        emoji = fuzzy_lookup_emoji(w)
        if emoji and emoji not in found:
            found.append(emoji)
    while len(found) < n:
        found.append(random.choice(list(EMOJI_MAP.values())))
    return found[:n]


def create_icon_image(text, emoji, variant_index=0):
    size = 512
    img = Image.new("RGBA", (size, size), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)

    hash_val = int(hashlib.md5(f"{text}_{variant_index}".encode()).hexdigest(), 16)
    bg_color = ((hash_val >> 0) % 256, (hash_val >> 8) % 256, (hash_val >> 16) % 256)
    draw.ellipse([(0, 0), (size, size)], fill=bg_color)

    try:
        font = ImageFont.truetype("seguiemj.ttf", 300)
    except:
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), emoji, font=font)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((size - w) / 2, (size - h) / 2 - 20), emoji, font=font, fill=(255, 255, 255))
    return img


@app.route("/generate-icon", methods=["POST"])
def generate_icon_api():
    data = request.get_json()
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "Text required"}), 400

    emojis = choose_emojis(text)
    icons = []
    for idx, emoji in enumerate(emojis):
        img = create_icon_image(text, emoji, idx)
        buf = BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)
        data_url = "data:image/png;base64," + base64.b64encode(buf.read()).decode()
        icons.append({"emoji": emoji, "data_url": data_url})

    return jsonify({"text": text, "icons": icons})


@app.route("/save-icon", methods=["POST"])
def save_icon():
    data = request.get_json()
    text = data.get("text")
    data_url = data.get("icon_data_url")
    emoji = data.get("emoji")

    if not text or not data_url:
        return jsonify({"error": "Missing fields"}), 400

    img_bytes = base64.b64decode(data_url.split(",")[1])
    fname = hashlib.sha1(f"{text}_{emoji}".encode()).hexdigest() + ".png"
    path = os.path.join(SAVED_DIR, fname)
    with open(path, "wb") as f:
        f.write(img_bytes)

    return jsonify({"message": f"Icon saved for '{text}'", "file_name": fname})


if __name__ == "__main__":
    app.run(debug=True)
