# 🌍 Multi-Agent AI Travel Planner

An intelligent, multi-agent travel planning application built with **Agno**, **Groq**, and **Streamlit**. Given a destination, duration, budget, and travel vibe, a coordinated team of specialized AI agents researches live web and social trends, validates costs, and synthesizes a complete, geographically optimized day-by-day itinerary.

---

## ✨ Key Features

- **Dual Discovery Engine (Famous + Hidden Gems):** Finds iconic tourist landmarks alongside underrated spots and aesthetic Instagram-trending locations using targeted search dorking (`site:instagram.com`, `site:reddit.com`).
- **Curated Food & Shopping Guide:** Recommends must-try local dishes, cafés/restaurants across budget tiers, and popular local markets or boutiques.
- **Smart Stay Recommendations:** Identifies the best neighborhoods to stay in and suggests properties aligned with the user's vibe and budget.
- **Budget & Logistics Reality Check:** Calculates a realistic breakdown (stays, local transport, food, activities, shopping buffer) and flags if the user's target budget needs adjustment.
- **Optimized Day-by-Day Itinerary:** Clusters spots geographically (Morning / Afternoon / Evening) to minimize unnecessary transit time.
- **Live Agent Progress UI:** Uses Streamlit's `st.status` and tabbed layout for a clean, responsive user experience.

---

## 🛠️ Tech Stack

| Layer | Technology | Role |
| :--- | :--- | :--- |
| **Agent Framework** | [Agno](https://github.com/agno-agi/agno) | Multi-agent orchestration & workflow execution |
| **LLM Inference** | [Groq](https://groq.com/) (`llama-3.3-70b-versatile` / `llama-3.1-8b-instant`) | Ultra-fast reasoning, tool calling, and synthesis |
| **Web & Social Search** | [Tavily API](https://tavily.com/) / Serper / DuckDuckGo | Live search for stays, food, and Instagram-trending spots |
| **Schema Validation** | [Pydantic](https://docs.pydantic.dev/) | Enforces structured outputs between agents |
| **Frontend & Hosting** | [Streamlit](https://streamlit.io/) | Interactive UI and cloud deployment |

---

## 🏗️ Multi-Agent Architecture & Pipeline

The system runs a hybrid **Parallel → Sequential** Agno Workflow to keep end-to-end generation fast (typically under 15 seconds on Groq):

```text
[Streamlit UI Input]
  (Destination, Days, Budget, Travelers, Travel Style/Vibe)
          │
          ▼
┌─────────────────────────────────────────────────────────┐
│  Stage 1: Parallel Research Phase (Agno Parallel)       │
│  ┌─────────────────┐ ┌─────────────────┐ ┌───────────┐  │
│  │ Discovery Agent │ │ Food & Shopping │ │   Stays   │  │
│  │ (Famous/IG/     │ │ Agent           │ │   Agent   │  │
│  │  Hidden Gems)   │ │                 │ │           │  │
│  └────────┬────────┘ └────────┬────────┘ └─────┬─────┘  │
└───────────┼───────────────────┼────────────────┼────────┘
            └───────────────────┼────────────────┘
                                ▼
┌─────────────────────────────────────────────────────────┐
│  Stage 2: Financial Reality Check (Sequential)          │
│  [Budget Agent]                                         │
│  Calculates costs from Stage 1 picks vs. user budget.   │
└───────────────────────────────┬─────────────────────────┘
                                ▼
┌─────────────────────────────────────────────────────────┐
│  Stage 3: Synthesis & Day-by-Day Plan (Sequential)      │
│  [Master Itinerary Agent]                               │
│  Clusters spots geographically and balances pacing.     │
└───────────────────────────────┬─────────────────────────┘
                                ▼
[Streamlit Dashboard Display]
  Tabs: Itinerary | Budget Breakdown | Stays | Food & IG Spots

