from fastapi import APIRouter, Request, Depends, HTTPException, Form
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.templating import Jinja2Templates
from sqlmodel import Session, select, desc
from app.db import get_session
from app.models import Campaign, Canon, AdventureRequest, AdventureVersion
from app.services.llm.mock_provider import MockProvider
from app.services.llm.openai_provider import OpenAIProvider
from app.services.adventure import AdventureService
from app.settings import get_settings
import json
import tempfile
import os
import shutil

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

# Helper duplicate (should refactor shared deps in real app)
def get_service_session(session: Session):
    return AdventureService(session)

@router.get("/", response_class=HTMLResponse)
def home(request: Request, session: Session = Depends(get_session)):
    campaigns = session.exec(select(Campaign)).all()
    return templates.TemplateResponse("index.html", {"request": request, "campaigns": campaigns})

@router.post("/campaigns/new")
def new_campaign(name: str = Form(...), session: Session = Depends(get_session)):
    camp = Campaign(name=name)
    session.add(camp)
    session.commit()
    session.refresh(camp)
    # canon
    canon = Canon(campaign_id=camp.id, content_markdown="# Campaign Canon\n\nEdit this to include your world lore.")
    session.add(canon)
    session.commit()
    return templates.TemplateResponse("redirect.html", {"request": {}, "url": f"/campaigns/{camp.id}"})

@router.get("/campaigns/{id}", response_class=HTMLResponse)
def campaign_dashboard(id: int, request: Request, session: Session = Depends(get_session)):
    campaign = session.get(Campaign, id)
    if not campaign:
        return HTMLResponse("Not Found", 404)
    
    canon = session.exec(select(Canon).where(Canon.campaign_id == id)).first()
    reqs = session.exec(select(AdventureRequest).where(AdventureRequest.campaign_id == id).order_by(desc(AdventureRequest.created_at))).all()
    
    return templates.TemplateResponse("campaign.html", {
        "request": request, 
        "campaign": campaign, 
        "canon": canon,
        "requests": reqs
    })

@router.post("/campaigns/{id}/canon/update")
def save_canon(id: int, content: str = Form(...), session: Session = Depends(get_session)):
    canon = session.exec(select(Canon).where(Canon.campaign_id == id)).first()
    canon.content_markdown = content
    session.add(canon)
    session.commit()
    return templates.TemplateResponse("redirect.html", {"request": {}, "url": f"/campaigns/{id}"})

@router.get("/campaigns/{id}/adventures/new", response_class=HTMLResponse)
def new_adventure_form(id: int, request: Request):
    return templates.TemplateResponse("create_adventure.html", {"request": request, "campaign_id": id})

@router.post("/campaigns/{id}/adventures/create")
def submit_adventure_form(
    id: int,
    tone: str = Form(...),
    level: int = Form(...),
    style: str = Form(...),
    notes: str = Form(None),
    session: Session = Depends(get_session)
):
    req = AdventureRequest(
        campaign_id=id,
        tone_theme=tone,
        party_level=level,
        style=style,
        additional_notes=notes or ""
    )
    session.add(req)
    session.commit()
    session.refresh(req)
    
    # Generate immediately (sync for MVP, though async is better practice)
    service = get_service_session(session)
    version = service.create_adventure(req.id)
    
    return templates.TemplateResponse("redirect.html", {"request": {}, "url": f"/versions/{version.id}"})

@router.get("/versions/{id}", response_class=HTMLResponse)
def view_version(id: int, request: Request, session: Session = Depends(get_session)):
    version = session.get(AdventureVersion, id)
    if not version:
        return HTMLResponse("Not Found", 404)
    
    # Parse data_json for the template
    try:
        data = json.loads(version.data_json)
    except:
        data = {}
        
    return templates.TemplateResponse("view_adventure.html", {
        "request": request,
        "version": version,
        "data": data,
        "adventure_req": version.request
    })

@router.post("/versions/{id}/revise")
def revise_version_route(
    id: int,
    instruction: str = Form(...),
    session: Session = Depends(get_session)
):
    service = get_service_session(session)
    prev_version = session.get(AdventureVersion, id)
    new_version = service.revise_adventure(prev_version.request_id, id, instruction)
    return templates.TemplateResponse("redirect.html", {"request": {}, "url": f"/versions/{new_version.id}"})

@router.get("/versions/{id}/export")
def export_files(id: int, session: Session = Depends(get_session)):
    version = session.get(AdventureVersion, id)
    if not version:
        raise HTTPException(404, "Not Found")
    
    # Ensure exports dir exists
    export_dir = "exports"
    os.makedirs(export_dir, exist_ok=True)
    
    filename_base = f"adventure_{version.request.campaign.name}_{version.version_number}".replace(" ", "_")
    
    # Create zip
    tmp_dir = tempfile.mkdtemp()
    
    with open(os.path.join(tmp_dir, "guide.md"), "w", encoding="utf-8") as f:
        f.write(version.guide_md)
        
    with open(os.path.join(tmp_dir, "data.json"), "w", encoding="utf-8") as f:
        f.write(version.data_json)
        
    shutil.make_archive(os.path.join(export_dir, filename_base), 'zip', tmp_dir)
    shutil.rmtree(tmp_dir)
    
    return FileResponse(os.path.join(export_dir, f"{filename_base}.zip"), media_type="application/zip", filename=f"{filename_base}.zip")

