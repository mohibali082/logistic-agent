from typing import Any, Dict
import httpx

from ..core.config import settings

RETELL_API_BASE = "https://api.retellai.com"


def build_test_call_request(driver_name: str, phone_number: str, load_number: str, prompt: str, scenario_type: str = "general") -> Dict[str, Any]:
	# Format the prompt with driver/load info
	formatted_prompt = prompt.format(
		driver_name=driver_name,
		load_number=load_number
	)
	
	return {
		"to": phone_number,
		"metadata": {
			"driver_name": driver_name,
			"load_number": load_number,
			"scenario_type": scenario_type,
		},
		"project_id": settings.RETELL_PROJECT_ID or None,
		"instructions": formatted_prompt,
	}


async def trigger_call(payload: Dict[str, Any]) -> Dict[str, Any]:
	if not settings.RETELL_API_KEY:
		raise RuntimeError("RETELL_API_KEY missing")
	headers = {
		"Authorization": f"Bearer {settings.RETELL_API_KEY}",
		"Content-Type": "application/json",
	}
	url = f"{RETELL_API_BASE}/v2/calls"
	async with httpx.AsyncClient(timeout=30) as client:
		resp = await client.post(url, headers=headers, json=payload)
		resp.raise_for_status()
		return resp.json()
