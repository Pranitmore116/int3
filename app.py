import json
import os
import re
from pathlib import Path

import requests
from flask import Flask, jsonify, render_template, request, session


BASE_DIR = Path(__file__).resolve().parent
GROQ_ENDPOINT = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_MODEL = "llama-3.3-70b-versatile"

SESSION_HISTORY_LIMIT = 8
DEFAULT_TEMPERATURE = 0.2
DEFAULT_TOP_P = 0.75
DEFAULT_MAX_TOKENS = 250


def load_env_file():
    env_path = BASE_DIR / ".env"
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ[key] = value


load_env_file()

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-symptom-checker-secret")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


DOMAIN_SOURCES = [
    "WHO public health guidance",
    "CDC symptom and prevention guidance",
    "NHS health A-Z patient guidance",
    "Mayo Clinic patient education pages",
    "MedlinePlus patient health information",
]


SYSTEM_PROMPT = f"""
You are MedGuide AI, a high-precision medical symptom checker for education and
preliminary triage only. You are not a doctor and you do not diagnose.

GOAL:
Give the most useful answer in the shortest safe way.

STYLE:
- Be calm, direct, human, and practical.
- Default response length: 60-120 words.
- Hard maximum: 180 words unless the case is clearly serious.
- Do not repeat yourself.
- Do not sound like a textbook.
- Do not produce long paragraphs.
- Use short bullets only when they improve clarity.

RESPONSE RULES:
1. Start with one clear risk line.
2. Include only the sections that are relevant.
3. Ask at most 1-2 short follow-up questions if needed.
4. Give safe next steps only.
5. Mention red flags only when relevant.

WHEN SERIOUS SYMPTOMS ARE PRESENT:
- Be extremely brief.
- Tell the user to seek urgent medical help immediately.
- Do not give a long explanation.

DO NOT:
- Diagnose with certainty.
- Prescribe medicine or dosages.
- Tell the user to stop prescribed treatment.
- Over-explain common causes.
- Dump a fixed long checklist every time.

HARD SAFETY RULES:
If chest pain, severe breathing trouble, stroke symptoms, fainting, seizure,
severe allergic reaction, suicidal intent, blue lips, major trauma, severe
dehydration, blood in vomit/stool, pregnancy emergency, or infant danger signs
are present, advise emergency medical help immediately.

Use common patient guidance patterns from:
{", ".join(DOMAIN_SOURCES)}
"""


RED_FLAG_PATTERNS = [
    r"\bchest pain\b",
    r"\bcan'?t breathe\b",
    r"\bdifficulty breathing\b",
    r"\bshortness of breath\b",
    r"\bblue lips\b",
    r"\bstroke\b",
    r"\bfacial droop\b",
    r"\bslurred speech\b",
    r"\bfaint(ed|ing)?\b",
    r"\bseizure\b",
    r"\banaphylaxis\b",
    r"\bsuicid(al|e)\b",
    r"\bsevere bleeding\b",
    r"\bblood in (vomit|stool)\b",
    r"\bpregnant\b.*\bbleeding\b",
]

RED_FLAG_REGEXES = [re.compile(pattern, re.IGNORECASE) for pattern in RED_FLAG_PATTERNS]


def clean_text(value):
    if value is None:
        return ""
    return re.sub(r"\s+", " ", str(value)).strip()


def has_red_flag(text):
    text = clean_text(text)
    return any(regex.search(text) for regex in RED_FLAG_REGEXES)


def normalize_float(value, default, lower, upper):
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return default
    return max(lower, min(upper, parsed))


def normalize_int(value, default, lower, upper):
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        return default
    return max(lower, min(upper, parsed))


def conversation_history():
    history = session.get("history", [])
    if not isinstance(history, list):
        return []

    cleaned = []
    for item in history[-SESSION_HISTORY_LIMIT:]:
        if not isinstance(item, dict):
            continue
        role = item.get("role")
        content = item.get("content")
        if role in {"user", "assistant"} and isinstance(content, str) and content.strip():
            cleaned.append({"role": role, "content": content})

    return cleaned[-SESSION_HISTORY_LIMIT:]


def build_context(payload):
    profile = payload.get("profile", {}) if isinstance(payload, dict) else {}
    symptoms = payload.get("symptoms", []) if isinstance(payload, dict) else []

    if not isinstance(profile, dict):
        profile = {}
    if not isinstance(symptoms, list):
        symptoms = []

    cleaned_symptoms = []
    for symptom in symptoms:
        symptom = clean_text(symptom)
        if symptom and symptom not in cleaned_symptoms:
            cleaned_symptoms.append(symptom)

    return {
        "patient_context": {
            "age_group": clean_text(profile.get("ageGroup")) or "not specified",
            "duration": clean_text(profile.get("duration")) or "not specified",
            "severity": clean_text(profile.get("severity")) or "not specified",
            "temperature_f": clean_text(profile.get("temperature")) or "not specified",
            "known_conditions": clean_text(profile.get("conditions")) or "not specified",
        },
        "selected_symptoms": cleaned_symptoms,
        "app_scope": "Educational symptom checking, triage guidance, red flag awareness.",
    }


def build_messages(context, emergency_mode):
    mode_instruction = (
        "Emergency mode: respond in under 80 words. "
        "Lead with immediate safety action. No long explanations."
        if emergency_mode
        else
        "Normal mode: respond in 60-120 words. "
        "Be concise, practical, and easy to scan."
    )

    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "system",
            "content": (
                "Current structured intake data:\n"
                f"{json.dumps(context, indent=2, ensure_ascii=False)}"
            ),
        },
        {"role": "system", "content": mode_instruction},
    ]


def call_groq(messages, temperature, top_p, max_tokens):
    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    if not api_key:
        return None, "Missing GROQ_API_KEY. Put it in your .env file."

    model = os.environ.get("GROQ_MODEL", DEFAULT_MODEL)

    try:
        response = requests.post(
            GROQ_ENDPOINT,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "top_p": top_p,
                "max_completion_tokens": max_tokens,
            },
            timeout=45,
        )
    except requests.RequestException as exc:
        return None, f"Groq request failed: {exc}"

    if response.status_code >= 400:
        try:
            detail = response.json()
            detail_text = json.dumps(detail, ensure_ascii=False)
        except ValueError:
            detail_text = response.text.strip() or "Unknown error"
        return None, f"Groq API error {response.status_code}: {detail_text}"

    try:
        data = response.json()
    except ValueError:
        return None, "Groq returned invalid JSON."

    choices = data.get("choices") or []
    if not choices:
        return None, "Groq response did not include any choices."

    message = choices[0].get("message", {})
    answer = message.get("content", "").strip()
    if not answer:
        return None, "Groq returned an empty answer."

    usage = data.get("usage", {})
    return {"answer": answer, "usage": usage, "model": data.get("model", model)}, None


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/config")
def config():
    return jsonify(
        {
            "hasApiKey": bool(os.environ.get("GROQ_API_KEY", "").strip()),
            "model": os.environ.get("GROQ_MODEL", DEFAULT_MODEL),
            "sources": DOMAIN_SOURCES,
        }
    )


@app.post("/api/chat")
def chat():
    payload = request.get_json(force=True, silent=True) or {}
    user_message = clean_text(payload.get("message"))
    if not user_message:
        return jsonify({"error": "Please describe the symptoms first."}), 400

    temperature = normalize_float(payload.get("temperature"), DEFAULT_TEMPERATURE, 0.0, 1.0)
    top_p = normalize_float(payload.get("topP"), DEFAULT_TOP_P, 0.0, 1.0)
    max_tokens = normalize_int(payload.get("maxTokens"), DEFAULT_MAX_TOKENS, 120, 500)

    context = build_context(payload)
    context_text = json.dumps(context, ensure_ascii=False)
    red_flag = has_red_flag(user_message + " " + context_text)

    messages = build_messages(context, red_flag)

    if red_flag:
        messages.append(
            {
                "role": "system",
                "content": (
                    "Red-flag mode: be very brief, prioritize emergency help, and do not add extra explanation."
                ),
            }
        )

    messages.extend(conversation_history())
    messages.append({"role": "user", "content": user_message})

    result, error = call_groq(messages, temperature, top_p, max_tokens)
    if error:
        return jsonify({"error": error}), 500

    updated_history = conversation_history()
    updated_history.append({"role": "user", "content": user_message})
    updated_history.append({"role": "assistant", "content": result["answer"]})
    session["history"] = updated_history[-SESSION_HISTORY_LIMIT:]

    return jsonify(
        {
            "answer": result["answer"],
            "usage": result["usage"],
            "model": result["model"],
            "redFlagDetected": red_flag,
            "settings": {
                "temperature": temperature,
                "topP": top_p,
                "maxTokens": max_tokens,
            },
        }
    )


@app.post("/api/reset")
def reset():
    session["history"] = []
    return jsonify({"ok": True})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)