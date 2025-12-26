import pytest
from app.schemas import AdventureData

def test_adventure_data_validation():
    valid_data = {
        "adventure_title": "Test Adventure",
        "premise": "Test Premise",
        "scene_outline": [
            {"title": "S1", "goal": "G1", "setup": "S1", "expected_duration_minutes": 10, "success_outcomes": [], "failure_outcomes": [], "dm_tips": []},
            {"title": "S2", "goal": "G2", "setup": "S2", "expected_duration_minutes": 10, "success_outcomes": [], "failure_outcomes": [], "dm_tips": []},
            {"title": "S3", "goal": "G3", "setup": "S3", "expected_duration_minutes": 10, "success_outcomes": [], "failure_outcomes": [], "dm_tips": []},
            {"title": "S4", "goal": "G4", "setup": "S4", "expected_duration_minutes": 10, "success_outcomes": [], "failure_outcomes": [], "dm_tips": []}
        ],
        "npcs": [
            {"name": "N1", "role": "R1", "motivation": "M1", "secret": "S1", "voice": "V1", "mannerisms": [], "relationships": []},
            {"name": "N2", "role": "R2", "motivation": "M2", "secret": "S2", "voice": "V2", "mannerisms": [], "relationships": []},
            {"name": "N3", "role": "R3", "motivation": "M3", "secret": "S3", "voice": "V3", "mannerisms": [], "relationships": []}
        ],
        "locations": [
            {"name": "L1", "description": "D1", "points_of_interest": [], "hooks": []},
            {"name": "L2", "description": "D2", "points_of_interest": [], "hooks": []}
        ],
        "encounters": [],
        "hooks": [
            {"description": "H1", "status": "pending"},
            {"description": "H2", "status": "pending"},
            {"description": "H3", "status": "pending"}
        ],
        "rewards": [],
        "dm_notes": []
    }
    
    model = AdventureData(**valid_data)
    assert model.adventure_title == "Test Adventure"

def test_adventure_data_invalid_scenes():
    invalid_data = {
        "adventure_title": "Test",
        "premise": "Test",
        "scene_outline": [], # Too few
        "npcs": [],
        "locations": [],
        "encounters": [],
        "hooks": []
    }
    with pytest.raises(ValueError):
        AdventureData(**invalid_data)
