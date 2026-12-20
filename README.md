# Multi-Agent AI Travel Planner

Plan a trip around your destination, budget, travel dates and interests. This Streamlit app uses six specialized Agno agents, Groq models and Tavily search to produce a day-by-day itinerary and supporting travel recommendations.

## Features

- **Places to explore** — Discover landmarks, hidden gems and photo spots.
- **Food and shopping** — Find local dishes, cafés, restaurants and markets.
- **Where to stay** — Explore neighborhoods and suggested accommodations.
- **Budget planning** — Review estimated group and per-person costs for lodging, food, transport, activities and shopping.
- **Outfits and packing** — Get seasonal clothing suggestions and a packing checklist.
- **Itinerary and exports** — View daily plans in the app and download the complete plan as PDF or Markdown.

## Getting started

You’ll need Python, a Groq API key and a Tavily API key.

1. Clone the repository and open the project directory.

   ~~~bash
   git clone https://github.com/muskxann/travel-agent.git
   cd travel-agent
   ~~~

2. Create and activate a virtual environment.

   ~~~bash
   python -m venv .venv
   ~~~

   On Windows PowerShell

   ~~~powershell
   .\.venv\Scripts\Activate.ps1
   ~~~

   On macOS or Linux

   ~~~bash
   source .venv/bin/activate
   ~~~

3. Install the dependencies.

   ~~~bash
   python -m pip install -r requirements.txt
   ~~~

4. Create a `.env` file in the project directory with your API keys.

   ~~~dotenv
   GROQ_API_KEY=your_groq_key
   TAVILY_API_KEY=your_tavily_key
   ~~~

   For Streamlit Cloud, configure the same variables in your app’s secrets.

5. Start the app.

   ~~~bash
   python -m streamlit run app.py
   ~~~

## Using the app

Enter a destination, duration, travel month, number of travelers, currency and total budget in the sidebar. Select your travel styles and click **Generate Trip Plan**.

The results appear in six tabs. Use the download buttons to save the full plan.

## How it works

The current `run_travel_plan` entry point runs discovery, food and shopping, stays, and outfits in sequence. It then passes excerpts from the research to the budget agent. The itinerary agent receives research and budget excerpts to assemble the final plan.

The project also defines an Agno workflow in `workflow.py`. The Streamlit app calls `run_travel_plan` directly.

## Project structure

~~~text
app.py                 Streamlit interface and exports
workflow.py            Agent definitions and trip orchestration
schemas.py             Pydantic models for travel data
agents/                Six specialized travel agents
tools/search_tools.py  Tavily search helpers
requirements.txt       Python dependencies
~~~

## Notes

Recommendations, prices and budget totals are AI-generated estimates. Confirm current opening hours, availability and prices before booking. Generation requires internet access and may incur API usage charges.
