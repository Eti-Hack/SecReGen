import uuid
from pydantic import BaseModel, Field


class Finding(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    category: str   # PERM_DANGEROUS | EXPORTED_COMPONENT | CLEARTEXT_TRAFFIC | HARDCODED_SECRET | LOG_LEAK
    severity: str   # CRITICAL | HIGH | MEDIUM | LOW
    title: str
    description: str
    details: dict = Field(default_factory=dict)
