from typing import Any, Dict
from openai import OpenAI

from ..core.config import settings

_client: OpenAI | None = None


def get_client() -> OpenAI:
	global _client
	if _client is None:
		if not settings.OPENAI_API_KEY:
			raise RuntimeError("OPENAI_API_KEY missing")
		_client = OpenAI(api_key=settings.OPENAI_API_KEY)
	return _client


def summarize_transcript(transcript: str, context: Dict[str, Any], schema: Dict[str, Any] = None) -> Dict[str, Any]:
	"""Summarize a transcript into a structured JSON object based on scenario schema."""
	if schema:
		# Use scenario-specific schema
		schema_desc = "\n".join([f"- {k}: {v}" for k, v in schema.items()])
		prompt = (
			"You are a dispatch operations assistant. Analyze this phone call transcript and extract information "
			"according to the required JSON schema below. Set values to null if not mentioned in the call.\n\n"
			f"Required JSON Schema:\n{schema_desc}\n\n"
			f"Context: {context}\n\nTranscript:\n{transcript}\n\n"
			"Return ONLY a valid JSON object matching the schema above."
		)
	else:
		# Fallback to general schema
		prompt = (
			"You are an operations assistant. Summarize the phone call transcript into a concise JSON "
			"object capturing key logistics details. Required top-level keys: driver_status, eta, location, "
			"confirmation, notes. If a value is unknown, set it to null. Only return a valid JSON object.\n\n"
			f"Context: {context}\n\nTranscript:\n{transcript}"
		)
	
	client = get_client()
	resp = client.chat.completions.create(
		model="gpt-4o-mini",
		messages=[
			{"role": "system", "content": "You extract structured facts from trucking dispatch phone calls with perfect accuracy."},
			{"role": "user", "content": prompt},
		],
		response_format={"type": "json_object"},
		temperature=0.1,
	)
	content = resp.choices[0].message.content
	import json
	try:
		result = json.loads(content)
		# Check for emergency indicators
		if _detect_emergency_in_result(result):
			result["emergency_detected"] = True
			result["escalation_required"] = True
		return result
	except Exception:
		if schema:
			# Return null values for all schema fields
			return {k: None for k in schema.keys()}
		return {"driver_status": None, "eta": None, "location": None, "confirmation": None, "notes": None}


def _detect_emergency_in_result(result: Dict[str, Any]) -> bool:
	"""Detect if the call result indicates an emergency."""
	emergency_indicators = [
		result.get("call_outcome", "").lower() == "emergency detected",
		result.get("driver_status", "").lower() == "emergency",
		result.get("emergency_type") is not None,
		"emergency" in str(result.get("escalation_status", "")).lower()
	]
	return any(emergency_indicators)


def detect_emergency_in_transcript(transcript: str) -> Dict[str, Any]:
	"""Real-time emergency detection during call."""
	emergency_keywords = [
		"accident", "crash", "breakdown", "blowout", "flat tire", "engine trouble",
		"medical", "sick", "injured", "hurt", "emergency", "help", "stuck", "stranded"
	]
	
	transcript_lower = transcript.lower()
	detected_keywords = [kw for kw in emergency_keywords if kw in transcript_lower]
	
	if detected_keywords:
		client = get_client()
		prompt = (
			f"Analyze this partial transcript for emergency situations. "
			f"Detected keywords: {', '.join(detected_keywords)}\n\n"
			f"Transcript: {transcript}\n\n"
			f"Return JSON with: emergency_detected (boolean), emergency_type (Accident/Breakdown/Medical/Other or null), "
			f"confidence_score (0-1), requires_immediate_escalation (boolean)"
		)
		try:
			resp = client.chat.completions.create(
				model="gpt-4o-mini",
				messages=[
					{"role": "system", "content": "You are an emergency detection system for dispatch calls."},
					{"role": "user", "content": prompt},
				],
				response_format={"type": "json_object"},
				temperature=0.0,
			)
			import json
			return json.loads(resp.choices[0].message.content)
		except Exception:
			return {"emergency_detected": True, "confidence_score": 0.5, "requires_immediate_escalation": True}
	
	return {"emergency_detected": False, "confidence_score": 0.0, "requires_immediate_escalation": False}
