# 🍃 LeftoverLink AI

**An AI agent that decides whether surplus food is safe to donate, and who should get it before it goes to waste.**

[**Live Demo**](https://leftoverlink-ai-web.vercel.app) · [**Demo Video**](https://youtu.be/yK5DSte45Ac) · Backend API: [`/health`](https://leftover-link-ai-backened.vercel.app/health)

*Built for Arbiter Hacks · Theme Track: Waste Reduction*

---

## 🎯 Theme Track: Waste Reduction

**The waste problem.** Restaurants, caterers and event organizers often end up with surplus cooked food. It is thrown away because donors cannot quickly tell whether it is still safe to donate, or who nearby can collect it before it spoils. Meanwhile, community kitchens and shelters need food.

**What LeftoverLink does about it.** At the moment of donation, it assesses food safety, finds suitable nearby receivers, and keeps trying the next receiver if one declines. Unsafe food is stopped before anyone is contacted.

**How we would measure success** (in a real pilot with donors and kitchens):

- Servings redirected to receivers compared with servings submitted.
- Time from submission to a receiver accepting, compared with the pickup window.
- Share of unsafe submissions correctly stopped, checked by a food safety reviewer.
- Food discarded by participating donors, before and after using the tool.

---

## ⚡ Try it in 60 seconds

Open the live demo, go to **Submit a food donation**, and use the **Quick demo** buttons:

| Try this | What you will see |
|---|---|
| **Fill safe example** → Process donation | Hot-held biryani at 65 °C is rated *Likely OK*, three nearby receivers are matched, and Community Kitchen A accepts. |
| **Fill unsafe example** → Process donation | Chicken curry left at room temperature for 8 hours is rated *Do not donate*. The agent **stops the workflow** and contacts no one. |
| Scenario: *First and second decline, third accepts* | The agent falls back to the next receiver until one accepts. |
| Scenario: *All three receivers decline* | The agent reports that no receiver is available and that no pickup is scheduled. |

The receiver responses in the demo are **simulated and clearly labelled as such**. They are not real NGO decisions.

---

## 🧠 How it works

LeftoverLink is a [LangGraph](https://www.langchain.com/langgraph) workflow. **LLM agents choose and call Python tools, and plain Python code verifies each result before the workflow is allowed to continue.** The AI explains and coordinates, but it never overrides the safety rules.

```mermaid
flowchart TD
    A["Donation form"] --> B["Validate donation"]
    B -->|errors| Z["Final AI explanation"]
    B --> C["Safety agent (LLM + safety tool)"]
    C --> D["Python verifies safety result"]
    D -->|likely OK| E["Matching agent (LLM + matching tool)"]
    D -->|risky or do not donate| Z
    E --> F["Python verifies matches"]
    F -->|no suitable receivers| Z
    F --> G["Contact closest receiver"]
    G --> H{"Receiver response"}
    H -->|accepted| I["Pickup tracking"]
    H -->|declined| G
    H -->|no receivers left| Z
    H -->|pending| Z
    I --> Z
```

1. **Validate.** Required fields, a positive quantity, and (new) a pickup deadline that must be after the cooking time, checked in both the frontend and the backend.
2. **Safety assessment.** Rule-based checks on storage method, temperature and time since cooking (see below). Only a *Likely OK* result continues.
3. **Receiver matching.** Receivers are filtered by availability, accepted food types and capacity, then ranked by distance (Haversine). The three closest are kept.
4. **Receiver request and fallback.** The closest receiver is contacted first. If it declines, the agent moves to the next one.
5. **Pickup status.** Tracks whether a pickup is scheduled. A workflow status never claims a real pickup happened.
6. **Plain-language explanation.** An LLM summarises the outcome using only the facts produced by the workflow.

### Safety rules

| Storage | Condition | Result |
|---|---|---|
| Room temperature | More than 2 hours since cooking | **Do not donate** |
| Room temperature | Within 2 hours | Risky (manual review) |
| Hot held | At least 60 °C | **Likely OK** |
| Hot held | Below 60 °C, or not verified | Risky |
| Refrigerated | 5 °C or below | **Likely OK** |
| Refrigerated | Above 5 °C, or not verified | Risky |
| Unknown | Any | Risky |

A cooking time in the future is rejected. These are simplified prototype thresholds, not a substitute for a professional food safety inspection.

---

## ✨ Features

- Agentic donation workflow built with LangGraph and LangChain.
- LLM agents with Python tools, backed by deterministic Python verification.
- Rule-based food safety assessment that can stop a donation early.
- Location-based receiver matching with capacity and food-type checks.
- Automatic fallback to the next receiver when one declines.
- Input validation on both the frontend and the backend.
- One-click safe and unsafe demo examples, and selectable receiver-response scenarios.
- Plain-language AI explanation of every result.
- Responsive web interface.

---

## 🏗️ Tech stack

| Layer | Technology |
|---|---|
| Frontend | Next.js, React, TypeScript, Tailwind CSS |
| Backend | Python, FastAPI, Pydantic |
| AI and agents | LangGraph, LangChain, Groq API |
| Deployment | Vercel (frontend and backend as separate projects) |

---

## 📁 Project structure

```text
LeftoverLink-AI/
├── frontend/                  # Next.js app
│   ├── app/
│   │   ├── page.tsx           # Landing page
│   │   ├── donate/page.tsx    # Donation page
│   │   └── DonationForm.tsx   # Donation form and results
│   └── package.json
├── src/leftoverlink/          # FastAPI backend
│   ├── agent/                 # LangGraph workflow, nodes, state
│   ├── api/                   # API routes
│   ├── schemas/               # Pydantic models
│   ├── services/              # Safety rules and helpers
│   ├── tools/                 # Receiver matching
│   └── main.py
├── data/receivers.json        # Sample receiver data
├── tests/
└── README.md
```

---

## 🚀 Run it locally

**Prerequisites:** Python 3.11+, [uv](https://docs.astral.sh/uv/), Node.js and npm, and a Groq API key.

```bash
git clone https://github.com/TayTechie07/LeftoverLink-AI.git
cd LeftoverLink-AI
```

### Backend

```bash
uv sync
```

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

```bash
uv run uvicorn leftoverlink.main:app --reload --app-dir src
```

The API runs at `http://127.0.0.1:8000`. Local frontends on ports 3000 and 5173 are allowed by default.

### Frontend

```bash
cd frontend
npm install
```

Create `frontend/.env.local`:

```env
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
```

```bash
npm run dev
```

Open `http://localhost:3000`.

### Tests

```bash
uv run pytest
```

---

## 🔐 Environment variables

| Variable | Where | Purpose |
|---|---|---|
| `GROQ_API_KEY` | Backend | API key for LLM requests |
| `CORS_ORIGINS` | Backend (deployed) | Allowed frontend URL(s), comma-separated, no trailing slash |
| `NEXT_PUBLIC_API_URL` | Frontend | Base URL of the backend API |

Never commit `.env`, `.env.local`, API keys or other secrets.

---

## ⚠️ Honest limitations

LeftoverLink AI is a prototype, and we want to be clear about what is real and what is not.

- **Receivers are sample data** in `data/receivers.json`, not real organizations.
- **Receiver responses are simulated** in the demo and labelled as simulations.
- **Food safety is preliminary and rule-based.** The thresholds are simplified, and maximum holding times for hot-held and refrigerated food are not modelled yet. It does not replace professional food safety inspection.
- **No real pickup coordination** is integrated yet. A workflow status never confirms a real pickup.

---

## 🔮 What's next

- Onboard real restaurants, caterers and receiver organizations.
- Notify receivers by email or SMS with **accept and decline links**, so their replies are real. An optional email module exists in the backend but is disabled in the demo.
- Add an interactive map of donors and receivers.
- Base the safety rules on official food safety guidance, including maximum holding times.
- Add pickup confirmation and donation tracking.
- Run a small real-world pilot and measure the impact metrics above.

---

## 👩‍💻 Built by

**Tayyba Waheed**
AI Engineer · Generative AI · RAG · Agentic Systems
GitHub: [@TayTechie07](https://github.com/TayTechie07)

---

*LeftoverLink AI: connecting surplus food with communities that need it.* 🍃
