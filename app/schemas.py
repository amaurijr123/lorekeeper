from typing import List, Optional, Literal
from pydantic import BaseModel, Field

# --- Nested Models ---

class Scene(BaseModel):
    title: str
    goal: str
    setup: str
    expected_duration_minutes: int
    success_outcomes: List[str]
    failure_outcomes: List[str]
    dm_tips: List[str]

class NPC(BaseModel):
    name: str
    role: str
    motivation: str
    secret: str
    voice: str
    mannerisms: List[str]
    relationships: List[str]

class Location(BaseModel):
    name: str
    description: str
    points_of_interest: List[str]
    hooks: List[str]

class Encounter(BaseModel):
    name: str
    type: Literal["combat", "social", "exploration", "other"] = "combat"
    difficulty: str
    monsters_or_opponents: List[str]
    alternatives_to_violence: List[str]
    win_conditions: List[str]
    loss_complications: List[str]

class Hook(BaseModel):
    description: str
    status: Literal["pending", "resolved"]

# --- Main Adventure Data Model ---

class AdventureData(BaseModel):
    adventure_title: str
    premise: str
    scene_outline: List[Scene] = Field(min_length=4)
    npcs: List[NPC] = Field(min_length=3)
    locations: List[Location] = Field(min_length=2)
    encounters: List[Encounter]
    hooks: List[Hook] = Field(min_length=3)
    rewards: List[str] = []
    dm_notes: List[str] = []

# --- LLM Response Wrapper ---

class LlmResponse(BaseModel):
    guide_md: str
    data_json: AdventureData
