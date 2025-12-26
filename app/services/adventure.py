from sqlmodel import Session, select
from app.models import Campaign, AdventureRequest, AdventureVersion, Canon
# from app.services.llm.base import LLMProvider # Removed old interface dep
from app.services.llm.graph_agent import LangGraphAdventureAgent
from app.services.llm.mock_provider import MockProvider
from app.services.llm.prompts import SYSTEM_PROMPT, build_user_prompt
from app.settings import get_settings
import json

class AdventureService:
    def __init__(self, session: Session):
        self.session = session
        self.settings = get_settings()
        
        # Decide between Mock and Graph Agent
        if self.settings.OPENROUTER_API_KEY and not self.settings.USE_MOCK_LLM:
             self.agent = LangGraphAdventureAgent()
        else:
             # Fallback wrapper to make MockProvider look like the agent or vice versa
             # For simplicity, we'll just use the MockProvider if no key, 
             # but we need to adapt the call signature or logic.
             self.agent = MockProvider()

    def create_adventure(self, request_id: int) -> AdventureVersion:
        request = self.session.get(AdventureRequest, request_id)
        if not request:
            raise ValueError("Request not found")
        
        # Get Canon
        statement = select(Canon).where(Canon.campaign_id == request.campaign_id)
        canon = self.session.exec(statement).first()
        canon_text = canon.content_markdown if canon else ""
        
        # Build prompt
        briefing = {
            "tone": request.tone_theme,
            "level": request.party_level,
            "players": request.num_players,
            "style": request.style,
            "combat_ratio": request.rp_vs_combat,
            "notes": request.additional_notes
        }
        
        user_prompt = build_user_prompt(request.campaign.system, canon_text, briefing)
        
        # Generate
        if isinstance(self.agent, MockProvider):
            response = self.agent.generate_adventure(SYSTEM_PROMPT, user_prompt)
        else:
            response = self.agent.run_generation(SYSTEM_PROMPT, user_prompt)
        
        # Save version
        stmt = select(AdventureVersion).where(AdventureVersion.request_id == request_id)
        existing_versions = self.session.exec(stmt).all()
        next_version = len(existing_versions) + 1
        
        version = AdventureVersion(
            request_id=request_id,
            version_number=next_version,
            guide_md=response.guide_md,
            data_json=response.data_json.model_dump_json(),
        )
        self.session.add(version)
        self.session.commit()
        self.session.refresh(version)
        return version

    def revise_adventure(self, request_id: int, version_id: int, instruction: str) -> AdventureVersion:
        request = self.session.get(AdventureRequest, request_id)
        prev_version = self.session.get(AdventureVersion, version_id)
        if not request or not prev_version:
            raise ValueError("Request or Version not found")

        statement = select(Canon).where(Canon.campaign_id == request.campaign_id)
        canon = self.session.exec(statement).first()
        canon_text = canon.content_markdown if canon else ""

        briefing = {
            "tone": request.tone_theme,
            "notes": request.additional_notes
        }
        
        prev_data = json.loads(prev_version.data_json)
        
        user_prompt = build_user_prompt(
            request.campaign.system, 
            canon_text, 
            briefing, 
            previous_version=prev_data, 
            instruction=instruction
        )
        
        # Generate
        if isinstance(self.agent, MockProvider):
            response = self.agent.generate_adventure(SYSTEM_PROMPT, user_prompt)
        else:
            response = self.agent.run_generation(SYSTEM_PROMPT, user_prompt)
        
        stmt = select(AdventureVersion).where(AdventureVersion.request_id == request_id)
        existing_versions = self.session.exec(stmt).all()
        next_version = len(existing_versions) + 1
        
        version = AdventureVersion(
            request_id=request_id,
            version_number=next_version,
            guide_md=response.guide_md,
            data_json=response.data_json.model_dump_json(),
            changelog_instruction=instruction
        )
        self.session.add(version)
        self.session.commit()
        self.session.refresh(version)
        return version
