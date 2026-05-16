from pydantic import BaseModel, Field


class TestCase(BaseModel):
    id: str
    finding_id: str
    class_name: str     # nom de la classe de test Java
    code: str           # code Java complet
    priority_rank: int = 0
    rationale: str = ""
