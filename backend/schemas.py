"""Strict Pydantic v2 request validation schemas for Raff API endpoints."""

from __future__ import annotations

from typing import Literal
from urllib.parse import urlparse

from pydantic import BaseModel, Field, field_validator

from bridge.assistant import validate_ollama_url


def _validate_optional_http_url(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = value.strip()
    if not cleaned:
        return ""
    parsed = urlparse(cleaned)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("URL must use http:// or https://")
    return cleaned


class ChatTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=2000)


class ItemPatch(BaseModel):
    title: str | None = Field(default=None, max_length=500)
    summary: str | None = Field(default=None, max_length=4000)
    category: str | None = Field(default=None, max_length=120)
    personal_notes: str | None = Field(default=None, max_length=20000)
    highlight_text: str | None = Field(default=None, max_length=5000)
    watched: bool | None = None
    favorite: bool | None = None
    highlighted: bool | None = None


class ItemAskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    agent: Literal["auto", "claude", "codex", "opencode", "gemini", "ollama"] | None = None
    history: list[ChatTurn] = Field(default_factory=list, max_length=6)
    lang: Literal["ar", "en"] = "ar"

    @field_validator("question")
    @classmethod
    def _strip_question(cls, v: str) -> str:
        s = v.strip()
        if not s:
            raise ValueError("question cannot be empty")
        return s


class AssistantAskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    mode: Literal["search", "agent", "ollama"] | None = None
    platform: Literal["all", "instagram", "facebook", "youtube", "music"] | None = None
    lang: Literal["ar", "en"] = "ar"

    @field_validator("question")
    @classmethod
    def _strip_question(cls, v: str) -> str:
        s = v.strip()
        if not s:
            raise ValueError("question cannot be empty")
        return s


class UrlsIngestRequest(BaseModel):
    text: str = Field(min_length=1, max_length=50000)
    platform: Literal["auto", "instagram", "facebook", "youtube", "music"] = "auto"


class EntityPatch(BaseModel):
    completed: bool | None = None
    notes: str | None = Field(default=None, max_length=4000)


class CollectionCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=500)
    color: str = Field(default="#8B6447", max_length=32)


class CollectionItemsAdd(BaseModel):
    item_ids: list[int] = Field(default_factory=list, max_length=500)


class TodoCreate(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    bucket: Literal["places", "tools", "watch"] = "watch"
    item_id: int | None = None
    entity_id: int | None = None
    url: str = Field(default="", max_length=2000)
    ref_label: str = Field(default="", max_length=64)

    @field_validator("url")
    @classmethod
    def _check_url(cls, v: str) -> str:
        return _validate_optional_http_url(v) or ""


class TodoPatch(BaseModel):
    title: str | None = Field(default=None, max_length=300)
    bucket: Literal["places", "tools", "watch"] | None = None
    done: bool | None = None
    url: str | None = Field(default=None, max_length=2000)
    ref_label: str | None = Field(default=None, max_length=64)

    @field_validator("url")
    @classmethod
    def _check_url(cls, v: str | None) -> str | None:
        return _validate_optional_http_url(v)


class QueueItemRequest(BaseModel):
    action: Literal["transcribe_and_download", "download_video", "transcribe"] = (
        "transcribe_and_download"
    )


class SettingsPatch(BaseModel):
    ai_mode: Literal["search", "agent", "ollama"] | None = None
    agent_cli: Literal["auto", "claude", "codex", "opencode", "gemini"] | None = None
    ollama_url: str | None = Field(default=None, max_length=300)
    ollama_model: str | None = Field(default=None, max_length=120)
    whisper_model: str | None = Field(default=None, max_length=64)
    rate_limit_delay_min: float | None = Field(default=None, ge=0.0, le=120.0)
    rate_limit_delay_max: float | None = Field(default=None, ge=0.0, le=120.0)

    @field_validator("ollama_url")
    @classmethod
    def _check_ollama(cls, v: str | None) -> str | None:
        if v is None:
            return None
        return validate_ollama_url(v)
