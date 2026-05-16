from datetime import datetime, timezone
from pydantic import BaseModel, Field
from app.models.finding import Finding
from app.models.test_case import TestCase


class Session(BaseModel):
    id: str
    apk_path: str
    package_name: str
    app_name: str
    findings: list[Finding] = Field(default_factory=list)
    tests: list[TestCase] = Field(default_factory=list)
    status: str = "ready"   # ready | generating | done
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
