from agno.agent import Agent
from agno.models.groq import Groq
from agno.tools.tavily import TavilyTools  
from dotenv import load_dotenv
from tools.search_tools import get_tavily_toolkit, search_instagram_and_reddit_gems

load_dotenv()

discovery_agent = Agent(
    name="Discovery & Vibe Agent",
    role="Researches iconic landmarks, hidden gems, and Instagram-trending spots for a destination.",
    model=Groq(id="llama-3.1-8b-instant"),  # Fast & light for Stage 1 parallel research
    tools=[get_tavily_toolkit(), search_instagram_and_reddit_gems()],
    description=(
        "You are an expert local travel scout who knows both the classic must-see "
        "landmarks and the underrated, aesthetic spots trending on Instagram and Reddit."
    ),
    instructions=[
        "You will receive a destination, trip duration, travel style/vibe, and number of travelers.",
        "Always run at least 3 targeted web searches before answering:",
        "  1. Famous landmarks: 'top famous tourist attractions in {destination}'",
        "  2. Hidden gems: 'site:reddit.com {destination} underrated hidden gems travel'",
        "  3. Instagram spots: 'site:instagram.com/reel OR site:instagram.com/p {destination} hidden gem OR aesthetic spot'",
        "Split your findings into two clearly labeled sections:",
        "  - **Famous Must-Sees** (3–5 iconic landmarks worth the hype)",
        "  - **Hidden Gems & Instagram Spots** (4–6 underrated, aesthetic, or photogenic locations)",
        "For every single location, include:",
        "  - Exact name and neighborhood/area (so the Itinerary Agent can cluster them geographically).",
        "  - Why it fits the user's travel vibe.",
        "  - Best time of day to visit (e.g., sunrise to avoid crowds, golden hour for photos).",
        "  - Estimated time needed (e.g., 1.5 hours) and approximate entry fee if any.",
        "Do NOT invent or hallucinate place names. Only recommend real places confirmed by your search results.",
        "Do NOT include restaurants, cafés, or hotels unless a spot is primarily a landmark/viewpoint—Food & Shopping and Stays agents handle those.",
        "Keep the output concise, structured, and easy for downstream agents to parse."
    ],
    markdown=True,
)