from datetime import datetime
from typing import Optional, List
from sqlmodel import Field, SQLModel, Relationship, JSON, Column

class Campaign(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    system: str = "DND5E"
    created_at: datetime = Field(default_factory=datetime.now)
    
    canon: Optional["Canon"] = Relationship(back_populates="campaign")
    adventure_requests: List["AdventureRequest"] = Relationship(back_populates="campaign")

class Canon(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    campaign_id: int = Field(foreign_key="campaign.id", unique=True)
    content_markdown: str = Field(default="")
    last_updated: datetime = Field(default_factory=datetime.now)
    
    campaign: Campaign = Relationship(back_populates="canon")

class AdventureRequest(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    campaign_id: int = Field(foreign_key="campaign.id")
    
    # Briefing fields
    tone_theme: str
    party_level: int
    num_players: int = 4
    session_duration_hours: float = 4.0
    style: str
    rp_vs_combat: int = 5
    content_avoid: Optional[str] = None
    desired_hook: Optional[str] = None
    additional_notes: Optional[str] = None
    
    created_at: datetime = Field(default_factory=datetime.now)
    is_finalized: bool = False
    
    campaign: Campaign = Relationship(back_populates="adventure_requests")
    versions: List["AdventureVersion"] = Relationship(back_populates="request")

class AdventureVersion(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    request_id: int = Field(foreign_key="adventurerequest.id")
    version_number: int
    
    guide_md: str
    data_json: str # Storing JSON as string for SQLite simplicity, or use JSON column type if supported
    
    changelog_instruction: Optional[str] = None # Input that led to this version
    created_at: datetime = Field(default_factory=datetime.now)
    
    request: AdventureRequest = Relationship(back_populates="versions")
