from typing import Any, Dict, List, Optional
from supabase import create_client, Client

from ..core.config import settings

_supabase: Optional[Client] = None


def get_client() -> Client:
	global _supabase
	if _supabase is None:
		if not settings.SUPABASE_URL or not settings.SUPABASE_SERVICE_ROLE_KEY:
			raise RuntimeError("Supabase configuration is missing")
		_supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_ROLE_KEY)
	return _supabase


def get_agent_config() -> Dict[str, Any]:
	sb = get_client()
	resp = sb.table("agent_config").select("*").eq("id", 1).maybe_single().execute()
	data = resp.data if hasattr(resp, "data") else resp
	if not data:
		default_prompt = (
			"You are a professional AI voice assistant calling truck drivers about load deliveries. "
			"Be polite, clear, and efficient. Always confirm the driver's name and load number at the start of the call."
		)
		sb.table("agent_config").upsert({"id": 1, "prompt": default_prompt}).execute()
		return {"id": 1, "prompt": default_prompt}
	return data


def update_agent_config(prompt: str) -> Dict[str, Any]:
	sb = get_client()
	resp = sb.table("agent_config").upsert({"id": 1, "prompt": prompt}).execute()
	data = resp.data if hasattr(resp, "data") else resp
	if isinstance(data, list) and data:
		return data[0]
	return {"id": 1, "prompt": prompt}


def insert_call_log(payload: Dict[str, Any]) -> Dict[str, Any]:
	sb = get_client()
	resp = sb.table("call_logs").insert(payload).execute()
	data = resp.data if hasattr(resp, "data") else resp
	return data[0] if isinstance(data, list) and data else data


def update_call_log(call_log_id: str, fields: Dict[str, Any]) -> Dict[str, Any]:
	sb = get_client()
	resp = sb.table("call_logs").update(fields).eq("id", call_log_id).execute()
	data = resp.data if hasattr(resp, "data") else resp
	return data[0] if isinstance(data, list) and data else data


def find_call_log_by_retell_id(retell_call_id: str) -> Optional[Dict[str, Any]]:
	sb = get_client()
	resp = sb.table("call_logs").select("*").eq("retell_call_id", retell_call_id).maybe_single().execute()
	data = resp.data if hasattr(resp, "data") else resp
	return data


def list_call_logs(limit: int = 25) -> List[Dict[str, Any]]:
	sb = get_client()
	resp = sb.table("call_logs").select("*").order("created_at", desc=True).limit(limit).execute()
	data = resp.data if hasattr(resp, "data") else resp
	return data or []
