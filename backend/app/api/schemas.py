from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


# --- Source Schemas ---
class SourceBase(BaseModel):
    name: str = Field(..., max_length=100)
    source_type: str = Field(..., description="rss, github, reddit, hackernews")
    url: str = Field(..., max_length=500)
    is_active: bool = True


class SourceCreate(SourceBase):
    pass


class SourceUpdate(BaseModel):
    name: Optional[str] = None
    source_type: Optional[str] = None
    url: Optional[str] = None
    is_active: Optional[bool] = None


class SourceResponse(SourceBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# --- Article Schemas ---
class ArticleBase(BaseModel):
    title: str
    url: str
    summary: Optional[str] = None
    author: Optional[str] = None
    category: Optional[str] = None
    is_relevant: bool = True


class ArticleResponse(ArticleBase):
    id: int
    source_id: int
    content_hash: str
    published_at: Optional[datetime] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# --- Idea Schemas ---
class IdeaBase(BaseModel):
    title: str
    description: str
    category: str
    angle: Optional[str] = None
    status: str = "draft"


class IdeaCreate(IdeaBase):
    source_article_ids: Optional[List[int]] = None


class IdeaResponse(IdeaBase):
    id: int
    source_article_ids: Optional[List[int]] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# --- Post Schemas ---
class PostBase(BaseModel):
    title: str
    hook: str
    body: str
    call_to_action: Optional[str] = None
    tags: Optional[List[str]] = None
    status: str = "draft"
    scheduled_for: Optional[datetime] = None


class PostCreate(PostBase):
    idea_id: Optional[int] = None


class PostUpdate(BaseModel):
    title: Optional[str] = None
    hook: Optional[str] = None
    body: Optional[str] = None
    call_to_action: Optional[str] = None
    tags: Optional[List[str]] = None
    status: Optional[str] = None
    scheduled_for: Optional[datetime] = None


class PostResponse(PostBase):
    id: int
    idea_id: Optional[int] = None
    published_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# --- Execution Log Schemas ---
class ExecutionLogResponse(BaseModel):
    id: int
    execution_id: str
    agent_name: str
    status: str
    tokens_used: int
    cost_estimated: float
    execution_time_ms: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
