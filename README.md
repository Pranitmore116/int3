# MedGuide AI Symptom Checker

Domain-specific medical chatbot for the INT428 project: **AI Symptom Checker - Domain-Specific Medical Chatbot**.

## What It Does

- Uses the Groq Chat Completions API.
- Provides medical symptom triage guidance, not diagnosis.
- Uses a safety-first medical system prompt.
- Supports session-based memory.
- Includes model configuration controls for `temperature`, `top-p`, and output length.
- Detects common red-flag phrases and prioritizes urgent guidance.
- Shows project evidence needed for evaluation: chatbot type, stack, memory, provider, and model controls.

## Where To Paste The Groq API Key

Create a file named `.env` in this project folder:

```txt
GROQ_API_KEY=your_real_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
FLASK_SECRET_KEY=any_random_secret_text
```

The backend reads this key from `.env`. Do not paste the key into `static/app.js` or `templates/index.html`, because browser files are visible to users.

## Run The Project

```bash
python app.py
```

Open:

```txt
http://127.0.0.1:5000
```

## Tech Stack

- Frontend: HTML, CSS, JavaScript
- Backend: Python Flask
- API Provider: Groq
- Model: `llama-3.3-70b-versatile`
- Memory: Flask session memory
- Data handling: User intake -> Flask backend -> Groq API -> safety-constrained response -> UI

## Suggested Evaluation Answers

- Type of chatbot: Generative LLM-based
- Platform: Web application
- API used: Groq API
- Contextual memory: Session-based memory
- Role assigned to model: Medical domain expert / symptom-checking assistant
- Thinking level: Intermediate to advanced context-aware reasoning
- Temperature: `0.2` for factual and stable responses
- Top-p: `0.75` for controlled medical language
- Output token limit: `650` balanced

## Safety Scope

This project is for educational symptom checking only. It does not diagnose, prescribe medicine, replace clinicians, or manage emergencies. Red-flag symptoms should be escalated to urgent or emergency medical help.
