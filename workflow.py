from agno.workflow import Parallel, Step, Workflow

from agents.discovery import discovery_agent
from agents.food_shopping import food_shopping_agent
from agents.stays import stays_agent
from agents.outfits import outfits_agent
from agents.budget import budget_agent
from agents.itinerary import itinerary_agent
from dotenv import load_dotenv
load_dotenv()

# --- Stage 1: Parallel Research Phase ---
discovery_step = Step(
    name="Discovery & Hidden Gems",
    agent=discovery_agent,
)

food_shopping_step = Step(
    name="Food & Shopping",
    agent=food_shopping_agent,
)

stays_step = Step(
    name="Stays & Neighborhoods",
    agent=stays_agent,
)

outfits_step = Step(
    name="Outfits & Packing",
    agent=outfits_agent,
)

# --- Stage 2: Financial Reality Check ---
budget_step = Step(
    name="Budget & Logistics",
    agent=budget_agent,
)

# --- Stage 3: Final Day-by-Day Synthesis ---
itinerary_step = Step(
    name="Master Itinerary",
    agent=itinerary_agent,
)


# --- Complete 6-Agent Travel Planner Workflow ---
travel_planner_workflow = Workflow(
    name="AI Travel Planner Workflow",
    description=(
        "Researches famous/Instagram spots, food & shopping, stays, and outfits in parallel, "
        "runs a budget reality check, and synthesizes a geographically optimized itinerary."
    ),
    steps=[
        discovery_step,
        food_shopping_step,
        stays_step,
        outfits_step,
        budget_step,
        itinerary_step,
    ],
)


def run_travel_plan(
    destination: str,
    days: int,
    travel_month: str,
    travelers: int,
    budget: str,
    currency: str,
    vibe: str,
) -> dict:
    """Runs all 6 agents explicitly, passing the original trip details to every single agent."""
    user_prompt = f"""
    Plan a complete trip with the following confirmed details (DO NOT ask the user for these):
    - Destination: {destination}
    - Duration: {days} days ({max(days - 1, 1)} nights)
    - Travel Month: {travel_month}
    - Number of Travelers: {travelers}
    - Total Budget: {currency} {budget}
    - Travel Style / Vibe: {vibe}
    """

    # Stage 1: Each research agent gets the exact user_prompt
    discovery_res = discovery_agent.run(user_prompt).content
    food_res = food_shopping_agent.run(user_prompt).content
    stays_res = stays_agent.run(user_prompt).content
    outfits_res = outfits_agent.run(user_prompt).content

    # Stage 2: Budget gets user_prompt + truncated Stage 1 outputs (avoids Groq 413 TPM limit)
    budget_prompt = f"""{user_prompt}

    --- RESEARCH SUMMARY ---
    [Spots]: {str(discovery_res)[:1200]}
    [Food & Shopping]: {str(food_res)[:1200]}
    [Stays]: {str(stays_res)[:1200]}
    """
    budget_res = budget_agent.run(budget_prompt).content

    # Stage 3: Itinerary gets user_prompt + everything (truncated safely for Groq's 8k TPM limit)
    itinerary_prompt = f"""{user_prompt}

    --- RESEARCH & BUDGET ---
    [Spots]: {str(discovery_res)[:1200]}
    [Food & Shopping]: {str(food_res)[:1200]}
    [Stays]: {str(stays_res)[:1200]}
    [Budget]: {str(budget_res)[:1200]}
    """
    itinerary_res = itinerary_agent.run(itinerary_prompt).content

    return {
        "final_itinerary": itinerary_res,
        "sections": {
            "Discovery & Hidden Gems": discovery_res,
            "Food & Shopping": food_res,
            "Stays & Neighborhoods": stays_res,
            "Outfits & Packing": outfits_res,
            "Budget & Logistics": budget_res,
        },
    }