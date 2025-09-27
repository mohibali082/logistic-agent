from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from ..services import local_db, openai_client

router = APIRouter()


@router.post("/retell")
async def retell_webhook(request: Request):
	payload = await request.json()
	event_type = payload.get("type") or payload.get("event") or payload.get("event_type")
	data = payload.get("data") or payload
	retell_call_id = data.get("id") or data.get("call_id") or payload.get("call_id")

	if event_type and "complete" in str(event_type).lower():
		transcript = (
			data.get("transcript")
			or data.get("full_transcript")
			or data.get("conversation")
			or ""
		)
		log = local_db.find_call_log_by_retell_id(retell_call_id) if retell_call_id else None
		
		# Get scenario for appropriate schema
		scenario_type = log.get("scenario_type", "general") if log else "general"
		scenario = local_db.get_scenario_by_id(scenario_type) if scenario_type != "general" else None
		schema = scenario.get("json_schema", {}) if scenario else {}
		
		try:
			summary = openai_client.summarize_transcript(
				transcript, 
				{"retell_call_id": retell_call_id, "scenario": scenario_type}, 
				schema
			)
		except Exception:
			if scenario_type == "emergency-protocol":
				summary = {
					"call_outcome": "Emergency Detected",
					"emergency_type": None,
					"emergency_location": None,
					"driver_status": "Emergency",
					"escalation_status": "Escalation Flagged"
				}
			else:
				summary = {"driver_status": None, "eta": None, "location": None, "confirmation": None, "notes": None}
		
		# Check for emergency escalation
		emergency_detected = summary.get("emergency_detected", False) or summary.get("call_outcome") == "Emergency Detected"
		escalation_required = summary.get("escalation_required", False) or emergency_detected
		
		fields = {
			"status": "completed",
			"transcript": transcript,
			"summary": summary,
			"emergency_detected": emergency_detected,
			"escalation_required": escalation_required,
		}
		if log:
			local_db.update_call_log(log["id"], fields)
		else:
			local_db.insert_call_log({**fields, "retell_call_id": retell_call_id})
	elif event_type and ("failed" in str(event_type).lower() or "error" in str(event_type).lower()):
		log = local_db.find_call_log_by_retell_id(retell_call_id) if retell_call_id else None
		fields = {"status": "failed"}
		if log:
			local_db.update_call_log(log["id"], fields)

	return JSONResponse({"ok": True})
