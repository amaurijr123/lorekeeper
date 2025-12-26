import json
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlmodel import Session, select
from app.db import get_session
from app.models import Campaign, Canon, AdventureRequest, AdventureVersion
from app.settings import get_settings
from app.services.llm.mock_provider import MockProvider
from app.services.llm.openai_provider import OpenAIProvider
from app.services.adventure import AdventureService

router = APIRouter(prefix="/api")

def get_llm_service(session: Session = Depends(get_session)):
    # Service now handles its own provider selection based on settings
    return AdventureService(session)

@router.post("/campaigns")
def create_campaign(name: str, system: str = "DND5E", session: Session = Depends(get_session)):
    campaign = Campaign(name=name, system=system)
    session.add(campaign)
    session.commit()
    session.refresh(campaign)
    # Create empty canon
    canon = Canon(campaign_id=campaign.id, content_markdown="")
    session.add(canon)
    session.commit()
    return campaign

@router.post("/campaigns/{id}/canon")
def update_canon(id: int, content: str, session: Session = Depends(get_session)):
    statement = select(Canon).where(Canon.campaign_id == id)
    canon = session.exec(statement).first()
    if not canon:
        raise HTTPException(status_code=404, detail="Canon not found")
    canon.content_markdown = content
    session.add(canon)
    session.commit()
    return {"status": "ok"}

@router.post("/requests")
def create_request(
    campaign_id: int,
    tone: str,
    level: int,
    players: int = 4,
    style: str = "balanced",
    session: Session = Depends(get_session)
):
    # Simplified Pydantic body could be used here, but using kwargs for MVP speed
    req = AdventureRequest(
        campaign_id=campaign_id,
        tone_theme=tone,
        party_level=level,
        num_players=players,
        style=style,
        rp_vs_combat=5 # defaulting for simple endpoint
    )
    session.add(req)
    session.commit()
    session.refresh(req)
    return req

@router.post("/adventures/generate/{request_id}")
def generate_adventure(
    request_id: int, 
    service: AdventureService = Depends(get_llm_service)
):
    try:
        version = service.create_adventure(request_id)
        return version
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/adventures/revise/{request_id}/{version_id}")
def revise_adventure(
    request_id: int,
    version_id: int,
    instruction: str,
    service: AdventureService = Depends(get_llm_service)
):
    try:
        version = service.revise_adventure(request_id, version_id, instruction)
        return version
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
