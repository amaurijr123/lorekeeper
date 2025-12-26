from app.models import Campaign, AdventureRequest

def test_create_campaign(client):
    response = client.post("/api/campaigns?name=Test Campaign")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Test Campaign"
    assert data["id"] is not None

def test_generate_adventure_mock(client, session):
    # 1. Create Campaign
    c_resp = client.post("/api/campaigns?name=Gen Test")
    c_id = c_resp.json()["id"]
    
    # 2. Create Request
    r_resp = client.post(f"/api/requests?campaign_id={c_id}&tone=Dark&level=1")
    r_id = r_resp.json()["id"]
    
    # 3. Generate (Should use Mock by default if no env key)
    # Ensure env in test context doesn't have OPENAI_KEY or uses Mock
    # The default Settings uses os.getenv.
    # We can override settings if needed, but assuming default env is empty or mock is preferred for test.
    
    g_resp = client.post(f"/api/adventures/generate/{r_id}")
    assert g_resp.status_code == 200
    data = g_resp.json()
    assert data["version_number"] == 1
    assert "Mockingbird" in data["data_json"] # Check context from MockProvider
