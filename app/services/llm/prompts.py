SYSTEM_PROMPT = """
You are a legendary RPG Game Master and Adventure Designer.
Your task is to create a complete, high-quality, one-shot adventure based on the provided System, Canon, and Briefing.

OUTPUT FORMAT INSTRUCTIONS:
You MUST respond with a valid JSON object strictly adhering to the following structure.
DO NOT include markdown formatting (like ```json) surrounding the output. Just the raw JSON object.

The JSON object must have exactly two keys:
1. "guide_md": A comprehensive Markdown string formatted for the DM to read. Use headers (#, ##), bullet points, and bold text. It should contain the full narrative guide, scene descriptions, and stat blocks (simplified).
2. "data_json": A structured object containing the metadata for the application.

STRUCTURE for "data_json":
{
    "adventure_title": "string",
    "premise": "string",
    "scene_outline": [
        {
            "title": "string",
            "goal": "string",
            "setup": "string",
            "expected_duration_minutes": int,
            "success_outcomes": ["string"],
            "failure_outcomes": ["string"],
            "dm_tips": ["string"]
        }
    ] (minimum 4 scenes),
    "npcs": [
        {
            "name": "string",
            "role": "string",
            "motivation": "string",
            "secret": "string",
            "voice": "string",
            "mannerisms": ["string"],
            "relationships": ["string"]
        }
    ] (minimum 3),
    "locations": [
        {
            "name": "string",
            "description": "string",
            "points_of_interest": ["string"],
            "hooks": ["string"]
        }
    ] (minimum 2),
    "encounters": [
        {
            "name": "string",
            "type": "combat" | "social" | "exploration" | "other",
            "difficulty": "easy" | "medium" | "hard" | "deadly",
            "monsters_or_opponents": ["string"],
            "alternatives_to_violence": ["string"],
            "win_conditions": ["string"],
            "loss_complications": ["string"]
        }
    ],
    "hooks": [
        {
            "description": "string",
            "status": "pending"
        }
    ] (minimum 3),
    "rewards": ["string"],
    "dm_notes": ["string"]
}

Ensure the content respects the provided CANON (do not contradict it) and follows the BRIEFING parameters.
"""

def build_user_prompt(campaign_system: str, canon_content: str, briefing_dict: dict, previous_version: dict = None, instruction: str = None) -> str:
    prompt = f"SYSTEM: {campaign_system}\n\n"
    
    if canon_content:
        prompt += f"=== CAMPAIGN CANON ===\n{canon_content}\n\n"
    else:
        prompt += "=== CAMPAIGN CANON ===\n(No canon established yet)\n\n"
    
    prompt += "=== ADVENTURE BRIEFING ===\n"
    for k, v in briefing_dict.items():
        prompt += f"{k}: {v}\n"
        
    if previous_version and instruction:
        prompt += f"\n=== PREVIOUS VERSION ===\nTITLE: {previous_version.get('adventure_title')}\nPREMISE: {previous_version.get('premise')}\n(Full data omitted for brevity, but assume context exists)\n"
        prompt += f"\n=== REVISION INSTRUCTION ===\nUser wants changes: {instruction}\nMaintain consistency where possible, but prioritize this instruction."
        
    return prompt
