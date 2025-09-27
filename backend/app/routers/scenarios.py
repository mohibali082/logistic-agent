from typing import List
from fastapi import APIRouter, HTTPException

from ..schemas.scenarios import Scenario
from ..services import local_db

router = APIRouter()


@router.get("", response_model=List[Scenario])
async def list_scenarios():
	"""Get all available call scenarios."""
	scenarios = local_db.get_scenarios()
	return scenarios


@router.get("/{scenario_id}", response_model=Scenario)
async def get_scenario(scenario_id: str):
	"""Get a specific scenario by ID."""
	scenario = local_db.get_scenario_by_id(scenario_id)
	if not scenario:
		raise HTTPException(status_code=404, detail="Scenario not found")
	return scenario
