# Icon Generator — Msarii Edition

A lightweight local web app to generate simple icons/emojis and export them, with a Python backend and a minimal HTML front-end. This README was written after analyzing the repository layout and adds complete, copy-paste setup for running the project offline with a local LLM (Llama-3.2-3B-Instruct-Q4_0.gguf).

> Repo structure observed:
>
> - `app.py` — Python backend server
> - `frontend.html` — Minimal web UI
> - `emoji_map.json` — Emoji / label mappings used by the app
> - `requirements.txt` — Python dependencies
> - `venv/` — (optional) local virtual environment folder
>
> If file names differ on your local machine, adapt accordingly.

---

## ✨ Features

- **Local first**: Works fully offline.
- **Simple UI**: HTML front-end for quick demo/testing.
- **Icon mapping**: Uses `emoji_map.json` for symbol/emoji categories.
- **Extendable**: Can connect with a local LLM model for intelligent suggestions.

---

🤖Enable Local LLM Suggestions

This enables automatic icon name/tag recommendation using your local AI model.

✅ llama.cpp Server + GGUF Model (recommended)
Step 1 — Download the model manually

Download from HuggingFace:

https://huggingface.co/am-as1am/Llama-3.2-3B-Instruct-Q4_0/blob/main/Llama-3.2-3B-Instruct-Q4_0.gguf

Step 2 — Create model folder
mkdir -p models


Place the .gguf file inside ./models/.

## 🧰 Prerequisites

- Python **3.10+**
- Git
- Windows/macOS/Linux supported
- Optional: llama.cpp or llama-cpp-python (for local LLM integration)

---

## 🚀 Quick Start (Run Without LLM)

### 1️⃣ Clone the repository

```bash
git clone https://github.com/am-aslam/Icon__Genarator_Msarii
cd Icon__Genarator_Msarii

2️⃣ Create a virtual environment
# Windows
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1

# macOS/Linux
python3 -m venv .venv
source .venv/bin/activate

3️⃣ Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

4️⃣ Run the backend server
python app.py


The server usually runs on:

http://127.0.0.1:5000

5️⃣ Open the frontend

Open frontend.html in a browser
OR

Serve it locally:

python -m http.server 8000


Then go to:

http://localhost:8000/frontend.html
