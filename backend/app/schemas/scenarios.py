from typing import Any, Dict
from pydantic import BaseModel


class Scenario(BaseModel):
	id: str
	name: str
	prompt_template: str
	json_schema: Dict[str, Any]
	is_active: bool = True
