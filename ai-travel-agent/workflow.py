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
        Parallel(
            discovery_step,
            food_shopping_step,
            stays_step,
            outfits_step,
            name="Stage 1: Parallel Research",
        ),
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
    """Runs the 6-agent workflow and returns each agent's output separately for Streamlit tabs."""
    user_prompt = f"""
    Plan a complete trip with the following details:
    - Destination: {destination}
    - Duration: {days} days ({max(days - 1, 1)} nights)
    - Travel Month: {travel_month}
    - Number of Travelers: {travelers}
    - Total Budget: {currency} {budget}
    - Travel Style / Vibe: {vibe}
    """

    response = travel_planner_workflow.run(input=user_prompt)

    # Collect individual step outputs so app.py can display each in its own tab
    outputs = {}
    if hasattr(response, "step_responses") and response.step_responses:
        for step_res in response.step_responses:
            outputs[step_res.step_name] = step_res.content

    return {
        "final_itinerary": response.content,
        "sections": outputs,
    }