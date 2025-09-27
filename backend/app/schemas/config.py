from pydantic import BaseModel


class AgentConfig(BaseModel):
	prompt: str


class AgentConfigUpdate(BaseModel):
	prompt: str
