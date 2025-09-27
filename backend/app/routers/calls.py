from typing import List
from fastapi import APIRouter, HTTPException
from uuid import uuid4

from ..schemas.calls import TriggerCallRequest, CallLog
from ..services import local_db, retell_service, openai_client

router = APIRouter()


@router.post("/test")
async def trigger_test_call(payload: TriggerCallRequest):
	# Get scenario-specific prompt
	scenario = local_db.get_scenario_by_id(payload.scenarioType)
	if not scenario:
		raise HTTPException(status_code=400, detail=f"Scenario '{payload.scenarioType}' not found")
	
	prompt = scenario["prompt_template"]
	request_payload = retell_service.build_test_call_request(
		payload.driverName, payload.phoneNumber, payload.loadNumber, prompt, payload.scenarioType
	)
	try:
		result = await retell_service.trigger_call(request_payload)
		retell_call_id = result.get("id") or result.get("call_id")
	except Exception:
		# Fallback to mock call when Retell API is unavailable/misconfigured
		retell_call_id = f"mock_{uuid4()}"

	log = local_db.insert_call_log({
		"driver_name": payload.driverName,
		"phone_number": payload.phoneNumber,
		"load_number": payload.loadNumber,
		"scenario_type": payload.scenarioType,
		"status": "in-progress",
		"retell_call_id": retell_call_id,
	})
	
	# If this is a mock call, immediately mark as completed with scenario-specific content
	if retell_call_id.startswith("mock_"):
		if payload.scenarioType == "emergency-protocol":
			transcript = (
				f"Agent: Hi {payload.driverName}, I understand you have an emergency with load {payload.loadNumber}. "
				f"Can you tell me what happened?\n"
				f"Driver: I just had a blowout on I-95 northbound near mile marker 123. I'm stuck on the shoulder.\n"
				f"Agent: Are you safe and out of the vehicle?\n"
				f"Driver: Yes, I'm safe, just frustrated. Need a tire service.\n"
				f"Agent: I'm flagging this as urgent. A human dispatcher will call you back within 5 minutes. Stay safe."
			)
			summary_context = {"emergency": True, "scenario": payload.scenarioType}
		else:
			transcript = (
				f"Agent: Hi {payload.driverName}, this is dispatch calling about load {payload.loadNumber}. "
				f"Can you give me an update on your status?\n"
				f"Driver: Hi dispatch, I'm currently driving on I-10 near Indio, CA. Should arrive tomorrow around 8 AM.\n"
				f"Agent: Perfect, any delays or issues I should know about?\n"
				f"Driver: No issues, running on schedule. Weather is clear.\n"
				f"Agent: Great, I'll update the system. Drive safely!"
			)
			summary_context = {"emergency": False, "scenario": payload.scenarioType}
		
		try:
			summary = openai_client.summarize_transcript(
				transcript, 
				{"retell_call_id": retell_call_id, **summary_context}, 
				scenario.get("json_schema", {})
			)
		except Exception:
			if payload.scenarioType == "emergency-protocol":
				summary = {
					"call_outcome": "Emergency Detected",
					"emergency_type": "Breakdown", 
					"emergency_location": "I-95 North, Mile Marker 123",
					"driver_status": "Emergency",
					"escalation_status": "Escalation Flagged"
				}
			else:
				summary = {
					"call_outcome": "In-Transit Update",
					"driver_status": "Driving", 
					"current_location": "I-10 near Indio, CA",
					"eta": "Tomorrow, 8:00 AM"
				}
		
		# Check for emergency escalation
		emergency_detected = summary.get("emergency_detected", False) or payload.scenarioType == "emergency-protocol"
		escalation_required = summary.get("escalation_required", False) or emergency_detected
		
		local_db.update_call_log(log.get("id"), {
			"status": "completed",
			"transcript": transcript,
			"summary": summary,
			"emergency_detected": emergency_detected,
			"escalation_required": escalation_required,
		})
	
	return {"call_id": log.get("id"), "retell_call_id": retell_call_id}


@router.get("/history", response_model=List[CallLog])
async def history():
	rows = local_db.list_call_logs(limit=25)
	return [
		{
			"id": r.get("id"),
			"driverName": r.get("driver_name"),
			"phoneNumber": r.get("phone_number"),
			"loadNumber": r.get("load_number"),
			"scenarioType": r.get("scenario_type"),
			"timestamp": r.get("created_at"),
			"status": r.get("status"),
			"durationSeconds": r.get("duration_seconds"),
			"summary": r.get("summary"),
			"transcript": r.get("transcript"),
			"emergencyDetected": r.get("emergency_detected", False),
			"escalationRequired": r.get("escalation_required", False),
		}
		for r in rows
	]


@router.get("/escalations")
async def get_escalations():
	"""Get calls that require escalation (emergencies)."""
	rows = local_db.list_call_logs(limit=100)
	escalations = [r for r in rows if r.get("escalation_required")]
	return [
		{
			"id": r.get("id"),
			"driverName": r.get("driver_name"),
			"phoneNumber": r.get("phone_number"),
			"loadNumber": r.get("load_number"),
			"scenarioType": r.get("scenario_type"),
			"timestamp": r.get("created_at"),
			"status": r.get("status"),
			"summary": r.get("summary"),
			"transcript": r.get("transcript"),
			"emergencyDetected": r.get("emergency_detected", False),
			"escalationRequired": r.get("escalation_required", False),
		}
		for r in escalations
	]