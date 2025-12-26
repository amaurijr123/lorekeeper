import json
from app.services.llm.base import LLMProvider
from app.schemas import LlmResponse, AdventureData

class MockProvider(LLMProvider):
    def generate_adventure(self, system: str, prompt: str) -> LlmResponse:
        # Create a deterministic mock object
        data = AdventureData(
            adventure_title="The Mockingbird's Secret",
            premise="A mysterious mechanical bird has been stolen from the local artificer.",
            scene_outline=[
                {"title": "The Hook", "goal": "Meet the Artificer", "setup": "In the workshop", "expected_duration_minutes": 15, "success_outcomes": ["Quest accepted"], "failure_outcomes": ["Artificer upset"], "dm_tips": ["Play up the noise"]},
                {"title": "Investigation", "goal": "Find clues", "setup": "Alleyway", "expected_duration_minutes": 30, "success_outcomes": ["Found trail"], "failure_outcomes": ["Ambushed"], "dm_tips": ["Use skill checks"]},
                {"title": "The Hideout", "goal": "Infiltrate", "setup": "Warehouse", "expected_duration_minutes": 45, "success_outcomes": ["Entered"], "failure_outcomes": ["Alarm raised"], "dm_tips": ["Describe shadows"]},
                {"title": "Confrontation", "goal": "Recover Bird", "setup": "Boss room", "expected_duration_minutes": 30, "success_outcomes": ["Victory"], "failure_outcomes": ["Escape"], "dm_tips": ["Epic music"]}
            ],
            npcs=[
                {"name": "Grom", "role": "Artificer", "motivation": "Innovation", "secret": "Stole the design", "voice": "Gruff", "mannerisms": ["Scratches beard"], "relationships": ["Debtor to guild"]},
                {"name": "Shadow", "role": "Thief", "motivation": "Money", "secret": "Works for king", "voice": "Whispery", "mannerisms": ["Plays with coin"], "relationships": ["Rival to Grom"]},
                {"name": "Guard Capt", "role": "Law", "motivation": "Order", "secret": "Corrupt", "voice": "Loud", "mannerisms": ["Polishes badge"], "relationships": ["Hates thieves"]}
            ],
            locations=[
                {"name": "Workshop", "description": "Cluttered with gears", "points_of_interest": ["Desk", "Safe"], "hooks": ["Blueprint left behind"]},
                {"name": "Warehouse", "description": "Rotting wood smells", "points_of_interest": ["Crates", "Office"], "hooks": ["Manifest list"]}
            ],
            encounters=[
                {"name": "Thug Attack", "type": "combat", "difficulty": "medium", "monsters_or_opponents": ["Thug x3"], "alternatives_to_violence": ["Bribe", "Intimidate"], "win_conditions": ["Surrender", "Defeat"], "loss_complications": ["Robbed"]}
            ],
            hooks=[
                {"description": "Find the bird", "status": "pending"},
                {"description": "Expose the secret", "status": "pending"},
                {"description": "Return to tavern", "status": "pending"}
            ],
            rewards=["50gp", "Mechanical toy"],
            dm_notes=["Keep pace fast"]
        )
        
        md_content = """# The Mockingbird's Secret

## Premise
A mysterious mechanical bird has been stolen.

## Scenes
1. **The Hook**: Meet the Artificer.
2. **Investigation**: Find clues in the alley.
3. **The Hideout**: Infiltrate the warehouse.
4. **Confrontation**: Recover the bird.

## Notes
This is a mock generated adventure.
"""
        return LlmResponse(guide_md=md_content, data_json=data)
