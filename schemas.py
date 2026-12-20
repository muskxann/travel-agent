from typing import Literal
from pydantic import BaseModel, Field


# --- 1. Discovery Agent Schema ---
class SpotRecommendation(BaseModel):
    name: str = Field(description="Exact name of the landmark or hidden gem")
    category: Literal["famous", "hidden_gem", "instagram_spot"]
    neighborhood: str = Field(description="Area or neighborhood for geographic clustering")
    why_it_fits: str = Field(description="Why it matches the user's travel vibe")
    best_time_to_visit: str = Field(description="e.g., Sunrise, golden hour, weekday morning")
    estimated_duration_hours: float = Field(description="Recommended time to spend here")
    estimated_entry_fee: str | None = Field(None, description="Approximate fee or 'Free'")


class DiscoveryOutput(BaseModel):
    famous_spots: list[SpotRecommendation] = Field(default_factory=list)
    hidden_gems_and_ig_spots: list[SpotRecommendation] = Field(default_factory=list)


# --- 2. Food & Shopping Agent Schema ---
class FoodSpot(BaseModel):
    name: str
    neighborhood: str
    price_tier: Literal["budget", "mid_range", "splurge"]
    avg_cost_per_person: str
    best_time: str = Field(description="e.g., breakfast, sunset café, late evening")


class ShoppingSpot(BaseModel):
    name: str
    neighborhood: str
    known_for: str = Field(description="What to buy there, e.g., textiles, thrift, spices")


class FoodShoppingOutput(BaseModel):
    must_try_dishes: list[str]
    food_spots: list[FoodSpot]
    shopping_spots: list[ShoppingSpot]


# --- 3. Stays Agent Schema ---
class StayRecommendation(BaseModel):
    name: str
    neighborhood: str
    property_type: str = Field(description="e.g., Boutique hotel, hostel, homestay")
    estimated_nightly_rate: str = Field(description="Approximate rate from search results")
    highlight: str


class StaysOutput(BaseModel):
    best_neighborhoods: list[str]
    recommended_stays: list[StayRecommendation]


# --- 4. Outfits Agent Schema ---
class OutfitIdea(BaseModel):
    occasion: Literal["daytime_sightseeing", "instagram_photo_spot", "evening_night_out"]
    look_description: str = Field(description="Head-to-toe outfit including colors, fabrics, and footwear")
    practicality_note: str
    aesthetic_note: str


class OutfitsOutput(BaseModel):
    weather_and_dress_code_snapshot: str
    outfit_ideas: list[OutfitIdea]
    capsule_packing_checklist: list[str]


# --- 5. Budget Agent Schema ---
class BudgetLineItem(BaseModel):
    category: Literal[
        "Accommodation",
        "Food & Cafés",
        "Local Transport",
        "Entry Tickets & Activities",
        "Shopping & Misc Buffer",
    ]
    cost_per_person: float
    total_group_cost: float
    notes: str


class BudgetOutput(BaseModel):
    currency: str
    line_items: list[BudgetLineItem]
    grand_total_per_person: float
    grand_total_group: float
    status: Literal["Within Budget", "Tight", "Over Budget"]
    recommendations: list[str] = Field(description="Cost-cutting swaps or worthwhile upgrades")


# --- 6. Master Itinerary Schema ---
class DayPlan(BaseModel):
    day_number: int
    theme_and_area: str
    morning: str
    lunch: str
    afternoon: str
    evening: str
    transit_note: str


class ItineraryOutput(BaseModel):
    days: list[DayPlan]
    chosen_base_stay: str
    budget_status_summary: str
    local_tips: list[str]