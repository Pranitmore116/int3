# 🩺 MedGuide AI Symptom Checker

> **An AI-powered, safety-first medical symptom checking and triage assistant using the Groq API and Flask.**

MedGuide AI is a domain-specific generative AI chatbot designed to help users understand their symptoms, identify potential concern levels, recognize emergency red flags, and determine appropriate next steps.

The application combines **structured symptom intake**, **AI-powered conversational analysis**, **session-based memory**, and **safety-first triage** into a modern web interface.

> ⚠️ **Medical Disclaimer:** MedGuide AI is an educational and informational tool. It is **not a doctor, does not provide a medical diagnosis, and should not replace professional medical advice.** If you are experiencing severe or emergency symptoms, seek immediate help from a qualified healthcare professional or local emergency service.

---

## ✨ Features

### 🤖 AI Symptom Analysis

* Conversational AI-powered symptom checking
* Uses the **Groq Chat Completions API**
* Considers symptoms together with user-provided context
* Provides possible concern levels and recommended next steps
* Maintains session-based conversation context

### 🧾 Structured Symptom Intake

Users can provide:

* **Age group**

  * Adult
  * Teen
  * Child
  * Senior
  * Pregnant

* **Duration**

  * Today
  * 1-2 days
  * 3-7 days
  * More than a week
  * Recurring

* **Severity**

  * 1–10 scale

* **Temperature F**

  * Optional

* **Known conditions or medicines**

  * Optional

### 🩹 Quick Symptom Selection

The interface provides quick-select symptom chips:

* Fever
* Headache
* Cough
* Sore throat
* Stomach pain
* Dizziness
* Chest pain
* Difficulty breathing

Emergency-related symptoms are visually highlighted to make potentially serious symptoms easier to notice.

### 🚨 Emergency Red-Flag Awareness

The application highlights important emergency warning signs, including:

* Chest pain
* Severe breathing trouble
* Stroke-like symptoms
* Fainting
* Seizure
* Severe allergy
* Heavy bleeding
* Suicidal intent

The interface also updates the displayed risk status when a red flag is detected by the backend response.

### ⚙️ Model Controls

For evaluation and experimentation, users can control:

* **Temperature**
* **Top-p**
* **Output token limit**

  * Short
  * Balanced
  * Detailed

This makes the application useful not only as a chatbot but also as an **LLM experimentation and evaluation project**.

### 🧠 Session Memory

The chatbot supports session-based conversation memory and provides a **Reset** control to clear the current session.

### 🔌 API Status

The UI checks the backend configuration and displays whether the **Groq API** is connected.

### 📚 Knowledge Sources

The interface provides a dedicated **Knowledge Sources** section for displaying the sources configured by the backend.

---

# 🏗️ System Architecture

```text
                     ┌─────────────────────────┐
                     │       User              │
                     │  Symptoms + Context     │
                     └────────────┬────────────┘
                                  │
                                  ▼
                     ┌─────────────────────────┐
                     │   MedGuide AI Web UI     │
                     │                         │
                     │ HTML + CSS + JavaScript │
                     └────────────┬────────────┘
                                  │
                         REST API Requests
                                  │
                                  ▼
                     ┌─────────────────────────┐
                     │      Flask Backend      │
                     │                         │
                     │ /api/config             │
                     │ /api/chat               │
                     │ /api/reset              │
                     └────────────┬────────────┘
                                  │
                                  ▼
                     ┌─────────────────────────┐
                     │       Groq API          │
                     │   Chat Completions      │
                     └────────────┬────────────┘
                                  │
                                  ▼
                     ┌─────────────────────────┐
                     │    AI Response          │
                     │                         │
                     │ Risk + Red Flags +      │
                     │ Recommended Next Steps  │
                     └────────────┬────────────┘
                                  │
                                  ▼
                     ┌─────────────────────────┐
                     │      User Interface     │
                     │                         │
                     │ AI Response + Risk      │
                     │ Status + Conversation   │
                     └─────────────────────────┘
```

---

# 🛠️ Technology Stack

| Technology         | Purpose                                     |
| ------------------ | ------------------------------------------- |
| **Python**         | Backend development                         |
| **Flask**          | REST API backend                            |
| **Groq API**       | Generative AI / LLM inference               |
| **HTML5**          | Web interface structure                     |
| **CSS3**           | UI design, animations and responsive layout |
| **JavaScript**     | Frontend interaction and API communication  |
| **REST API**       | Frontend-backend communication              |
| **Session Memory** | Conversation context                        |

---

# 📁 Project Structure

```text
MedGuide-AI/
│
├── app.py
│
├── templates/
│   └── index.html
│
├── static/
│   ├── styles.css
│   └── app.js
│
├── .env
├── requirements.txt
└── README.md
```

### File Responsibilities

**`app.py`**

Contains the Flask backend and API endpoints responsible for handling configuration, chat requests, session reset, and communication with the Groq API.

**`templates/index.html`**

Contains the MedGuide AI interface, including the symptom intake form, chatbot, model controls, emergency warning section, and project evidence panel.

**`static/styles.css`**

Controls the complete visual appearance of the application, including responsive layouts, cards, buttons, animations, colors, typography, and chat interface styling.

**`static/app.js`**

Handles frontend interaction, symptom selection, API communication, chat messages, loading states, model controls, risk status, and session reset.

---

# 🔄 How It Works

### 1. Enter Patient Context

The user provides basic information such as:

```text
Age group
Duration
Severity
Temperature
Known conditions / medicines
```

### 2. Select Symptoms

The user can quickly select common symptoms such as:

```text
Fever
Headache
Cough
Sore throat
Stomach pain
Dizziness
Chest pain
Difficulty breathing
```

### 3. Describe the Problem

The user enters a natural-language description.

Example:

```text
I have fever, body ache, and sore throat for 2 days.
What should I do?
```

### 4. MedGuide Sends the Request

The frontend sends the collected information to:

```text
POST /api/chat
```

The backend processes the request and communicates with the Groq API.

### 5. AI Generates a Response

The response is returned to the frontend and displayed inside the conversational interface.

### 6. Risk Status Is Updated

If the backend response indicates a detected red flag, the UI changes the risk indicator to:

```text
Urgent
```

Otherwise:

```text
Assessed
```

---

# 🔌 API Endpoints

## `GET /api/config`

Returns application configuration information used by the frontend.

Example response structure:

```json
{
  "hasApiKey": true,
  "model": "Groq",
  "sources": []
}
```

---

## `POST /api/chat`

Sends the user's symptoms and model configuration to the backend.

Example request:

```json
{
  "message": "I have fever and sore throat for 2 days.",
  "symptoms": [
    "Fever",
    "Sore throat"
  ],
  "profile": {
    "ageGroup": "Adult",
    "duration": "1-2 days",
    "severity": "4",
    "temperature": "101.2",
    "conditions": "not provided"
  },
  "temperature": 0.2,
  "topP": 0.75,
  "maxTokens": 650
}
```

---

## `POST /api/reset`

Clears the current session memory.

```text
POST /api/reset
```

---

# ⚙️ Installation

## 1. Clone the Repository

```bash
git clone https://github.com/your-username/MedGuide-AI.git
```

```bash
cd MedGuide-AI
```

---

## 2. Create a Virtual Environment

### Windows

```bash
python -m venv venv
```

Activate it:

```bash
venv\Scripts\activate
```

### macOS / Linux

```bash
python3 -m venv venv
```

```bash
source venv/bin/activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

# 🔐 Environment Variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

**Never commit your API key to GitHub.**

Make sure `.env` is included in `.gitignore`:

```gitignore
.env
venv/
__pycache__/
*.pyc
```

---

# ▶️ Running the Application

Start the Flask backend:

```bash
python app.py
```

The application will normally be available at:

```text
http://127.0.0.1:5000
```

Open the address in your browser.

### Important

This project uses **Flask as the backend**, so you should run it with:

```bash
python app.py
```

rather than:

```bash
streamlit run app.py
```

The current frontend is HTML/CSS/JavaScript served by Flask.

---

# 🎛️ Model Configuration

MedGuide AI exposes several LLM parameters through the interface.

### Temperature

Controls response variability.

```text
0.20
```

is the default configuration.

Lower values generally produce more deterministic responses.

### Top-p

Controls nucleus sampling.

Default:

```text
0.75
```

### Output Token Limit

Three presets are available:

```text
Short      → 450
Balanced   → 650
Detailed   → 1000
```

These controls make it possible to evaluate how model configuration affects the chatbot's responses.

---

# 🧪 Example Interaction

### User

```text
I have fever, body ache, and sore throat for 2 days.
My temperature is 101.2 F.
What should I do?
```

### MedGuide AI

The system processes:

```text
Age Group
Duration
Severity
Temperature
Selected Symptoms
Known Conditions
User Message
```

and generates an AI response containing relevant guidance, potential concern level, red flags, and suggested next steps.

---

# 🚨 Safety-First Design

Medical applications require a different UX philosophy from ordinary chatbots.

MedGuide AI therefore places emergency warning information directly inside the interface instead of hiding safety information behind menus.

The application explicitly surfaces symptoms that may require urgent human assistance.

However, **red-flag detection should not be treated as a reliable emergency diagnostic system**. AI can miss important symptoms or misunderstand user input.

If a situation appears life-threatening, users should seek emergency medical assistance rather than relying on this application.

---

# 🎨 UI / UX

The interface is designed around three information zones:

```text
┌───────────────┬───────────────────────────┬─────────────────┐
│               │                           │                 │
│   Medical     │       AI Chat             │     Model       │
│   Overview    │                           │    Controls     │
│               │                           │                 │
│   Risk        │       Conversation        │   Parameters    │
│   Model       │                           │                 │
│               │                           │   Red Flags     │
│   Sources     │       Input               │                 │
│               │                           │   Evidence      │
└───────────────┴───────────────────────────┴─────────────────┘
```

### Design Principles

* Clear information hierarchy
* Safety-focused visual language
* Responsive layout
* Accessible form controls
* Quick symptom selection
* Visible API status
* Clear risk indication
* Minimal interaction friction
* Separate model configuration from patient input

---

# 📊 Project Evidence

| Category        | Implementation          |
| --------------- | ----------------------- |
| Chatbot Type    | Generative LLM-based    |
| Memory          | Session-based           |
| Backend         | Flask API proxy         |
| Provider        | Groq Chat Completions   |
| Interface       | HTML + CSS + JavaScript |
| Interaction     | REST API                |
| Triage Approach | Safety-first            |

---

# 🔮 Future Improvements

Potential extensions include:

* Streaming AI responses
* More sophisticated clinical safety rules
* Structured triage scoring
* Medical knowledge retrieval / RAG
* Evidence-backed medical references
* Multilingual support
* Voice input
* Speech output
* User authentication
* Persistent conversation history
* Doctor/clinician review workflow
* Improved emergency escalation
* Audit logging
* Automated evaluation of model responses
* Better uncertainty communication
* More comprehensive accessibility support

---

# ⚠️ Limitations

MedGuide AI has important limitations:

* It is not a medical professional.
* AI-generated information can be incorrect.
* Symptoms can have multiple causes.
* The system cannot perform a physical examination.
* The system cannot independently verify medical history.
* Emergency situations require human medical assistance.
* Model output depends on the underlying LLM and configuration.

Therefore, the application should be treated as an **educational AI project and decision-support prototype**, not a medical diagnostic system.

---

# 🎓 Academic Project

**Project:** MedGuide AI Symptom Checker
**Domain:** Medical AI / Generative AI
**Course:** INT428 Medical AI Project
**Architecture:** Flask + JavaScript + Groq API
**Chatbot:** Generative LLM-based
**Mode:** Safety-first triage

---

# 👨‍💻 Author

**Pranit**

GitHub:
`https://github.com/Pranitmore116`

---

# ⭐ If You Like This Project

If you find this project useful for learning about **Generative AI, Flask APIs, LLM integration, and AI-powered healthcare interfaces**, consider giving the repository a ⭐ on GitHub.

---

## 📜 Disclaimer

This project is developed for **educational and academic purposes**.

**MedGuide AI does not provide medical diagnosis or treatment and must not be used as a substitute for professional medical advice. Always consult a qualified healthcare professional for medical concerns. In an emergency, contact your local emergency service immediately.**
