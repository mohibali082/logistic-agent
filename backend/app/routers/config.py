from fastapi import APIRouter

from ..schemas.config import AgentConfig, AgentConfigUpdate
from ..services import local_db

router = APIRouter()


@router.get("", response_model=AgentConfig)
async def get_config():
	row = local_db.get_agent_config()
	return {"prompt": row["prompt"]}


@router.put("", response_model=AgentConfig)
async def update_config(payload: AgentConfigUpdate):
	row = local_db.update_agent_config(payload.prompt)
	return {"prompt": row["prompt"]}
