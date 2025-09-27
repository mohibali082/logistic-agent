import sqlite3
import json
import uuid
import os
from typing import Any, Dict, List, Optional

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "db.sqlite3")
DB_PATH = os.path.abspath(DB_PATH)


def _connect() -> sqlite3.Connection:
	conn = sqlite3.connect(DB_PATH, check_same_thread=False)
	conn.row_factory = sqlite3.Row
	return conn


def _init_db() -> None:
	conn = _connect()
	cur = conn.cursor()
	cur.execute(
		"""
		CREATE TABLE IF NOT EXISTS agent_config (
			id INTEGER PRIMARY KEY,
			prompt TEXT NOT NULL,
			scenario_type TEXT DEFAULT 'general',
			updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
		);
		"""
	)
	cur.execute(
		"""
		CREATE TABLE IF NOT EXISTS call_scenarios (
			id TEXT PRIMARY KEY,
			name TEXT NOT NULL,
			prompt_template TEXT NOT NULL,
			json_schema TEXT NOT NULL,
			is_active BOOLEAN DEFAULT 1,
			created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
		);
		"""
	)
	cur.execute(
		"""
		CREATE TABLE IF NOT EXISTS call_logs (
			id TEXT PRIMARY KEY,
			driver_name TEXT,
			phone_number TEXT,
			load_number TEXT,
			scenario_type TEXT DEFAULT 'general',
			status TEXT,
			duration_seconds INTEGER,
			summary TEXT,
			transcript TEXT,
			retell_call_id TEXT,
			emergency_detected BOOLEAN DEFAULT 0,
			escalation_required BOOLEAN DEFAULT 0,
			created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
		);
		"""
	)
	conn.commit()
	conn.close()


def _init_scenarios() -> None:
	"""Initialize default scenarios if they don't exist."""
	scenarios = [
		{
			"id": "driver-checkin",
			"name": "Driver Check-in (Dispatch)",
			"prompt_template": (
				"You are a professional AI dispatch assistant calling truck driver {driver_name} about load #{load_number}. "
				"Start with: 'Hi {driver_name}, this is dispatch calling about load {load_number}. Can you give me an update on your status?' "
				"Listen to their response and ask follow-up questions to gather: current location, estimated arrival time, and any delays or issues. "
				"Be conversational and adaptive - pivot your questions based on their responses. "
				"If they mention any emergency (accident, breakdown, medical issue), immediately switch to emergency protocol: "
				"ask for their exact location, nature of the emergency, and tell them a human dispatcher will call back shortly."
			),
			"json_schema": json.dumps({
				"call_outcome": "string (In-Transit Update OR Arrival Confirmation OR Emergency Detected)",
				"driver_status": "string (Driving OR Delayed OR Arrived OR Emergency)",
				"current_location": "string",
				"eta": "string",
				"emergency_type": "string (null unless emergency)",
				"emergency_location": "string (null unless emergency)",
				"escalation_status": "string (null unless emergency)"
			})
		},
		{
			"id": "emergency-protocol",
			"name": "Emergency Protocol (Dispatch)",
			"prompt_template": (
				"You are handling an EMERGENCY call with truck driver {driver_name} on load #{load_number}. "
				"The driver has reported an emergency. Your priority is to: "
				"1. Stay calm and reassuring "
				"2. Get their EXACT location (highway, mile marker, nearest exit) "
				"3. Determine emergency type (accident, breakdown, medical, other) "
				"4. Gather critical details quickly "
				"5. End by saying: 'I'm flagging this as urgent. A human dispatcher will call you back within 5 minutes. Stay safe.' "
				"Do NOT try to solve the problem - just gather information and escalate."
			),
			"json_schema": json.dumps({
				"call_outcome": "Emergency Detected",
				"emergency_type": "string (Accident OR Breakdown OR Medical OR Other)",
				"emergency_location": "string (highway, mile marker, landmarks)",
				"driver_status": "Emergency",
				"escalation_status": "Escalation Flagged",
				"emergency_details": "string (description of the situation)",
				"driver_safety_status": "string (safe/injured/unknown)"
			})
		}
	]
	
	conn = _connect()
	cur = conn.cursor()
	for scenario in scenarios:
		cur.execute("SELECT id FROM call_scenarios WHERE id = ?", (scenario["id"],))
		if not cur.fetchone():
			cur.execute(
				"INSERT INTO call_scenarios (id, name, prompt_template, json_schema) VALUES (?, ?, ?, ?)",
				(scenario["id"], scenario["name"], scenario["prompt_template"], scenario["json_schema"])
			)
	conn.commit()
	conn.close()


_init_db()
_init_scenarios()


def get_agent_config() -> Dict[str, Any]:
	conn = _connect()
	cur = conn.cursor()
	cur.execute("SELECT * FROM agent_config WHERE id = 1")
	row = cur.fetchone()
	if not row:
		default_prompt = (
			"You are a professional AI voice assistant calling truck drivers about load deliveries. "
			"Be polite, clear, and efficient. Always confirm the driver's name and load number at the start of the call."
		)
		cur.execute("INSERT OR REPLACE INTO agent_config (id, prompt) VALUES (1, ?)", (default_prompt,))
		conn.commit()
		conn.close()
		return {"id": 1, "prompt": default_prompt}
	conn.close()
	return {"id": row["id"], "prompt": row["prompt"]}


def update_agent_config(prompt: str) -> Dict[str, Any]:
	conn = _connect()
	cur = conn.cursor()
	cur.execute("INSERT OR REPLACE INTO agent_config (id, prompt, updated_at) VALUES (1, ?, CURRENT_TIMESTAMP)", (prompt,))
	conn.commit()
	conn.close()
	return {"id": 1, "prompt": prompt}


def insert_call_log(payload: Dict[str, Any]) -> Dict[str, Any]:
	conn = _connect()
	cur = conn.cursor()
	new_id = payload.get("id") or str(uuid.uuid4())
	summary_json = json.dumps(payload.get("summary")) if payload.get("summary") is not None else None
	cur.execute(
		"""
		INSERT INTO call_logs (
			id, driver_name, phone_number, load_number, status, duration_seconds, summary, transcript, retell_call_id
		) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
		""",
		(
			new_id,
			payload.get("driver_name"),
			payload.get("phone_number"),
			payload.get("load_number"),
			payload.get("status"),
			payload.get("duration_seconds"),
			summary_json,
			payload.get("transcript"),
			payload.get("retell_call_id"),
		),
	)
	conn.commit()
	cur.execute("SELECT * FROM call_logs WHERE id = ?", (new_id,))
	row = cur.fetchone()
	conn.close()
	return _row_to_dict(row)


def update_call_log(call_log_id: str, fields: Dict[str, Any]) -> Dict[str, Any]:
	conn = _connect()
	cur = conn.cursor()
	columns = []
	values: List[Any] = []
	for k, v in fields.items():
		if k == "summary" and v is not None:
			v = json.dumps(v)
		columns.append(f"{k} = ?")
		values.append(v)
	values.append(call_log_id)
	set_clause = ", ".join(columns)
	cur.execute(f"UPDATE call_logs SET {set_clause} WHERE id = ?", values)
	conn.commit()
	cur.execute("SELECT * FROM call_logs WHERE id = ?", (call_log_id,))
	row = cur.fetchone()
	conn.close()
	return _row_to_dict(row)


def find_call_log_by_retell_id(retell_call_id: str) -> Optional[Dict[str, Any]]:
	conn = _connect()
	cur = conn.cursor()
	cur.execute("SELECT * FROM call_logs WHERE retell_call_id = ? LIMIT 1", (retell_call_id,))
	row = cur.fetchone()
	conn.close()
	return _row_to_dict(row) if row else None


def list_call_logs(limit: int = 25) -> List[Dict[str, Any]]:
	conn = _connect()
	cur = conn.cursor()
	cur.execute("SELECT * FROM call_logs ORDER BY datetime(created_at) DESC LIMIT ?", (limit,))
	rows = cur.fetchall()
	conn.close()
	return [_row_to_dict(r) for r in rows]


def get_scenarios() -> List[Dict[str, Any]]:
	"""Get all available call scenarios."""
	conn = _connect()
	cur = conn.cursor()
	cur.execute("SELECT * FROM call_scenarios WHERE is_active = 1 ORDER BY name")
	rows = cur.fetchall()
	conn.close()
	result = []
	for row in rows:
		data = dict(row)
		if data.get("json_schema"):
			try:
				data["json_schema"] = json.loads(data["json_schema"]) if isinstance(data["json_schema"], str) else data["json_schema"]
			except Exception:
				data["json_schema"] = {}
		result.append(data)
	return result


def get_scenario_by_id(scenario_id: str) -> Optional[Dict[str, Any]]:
	"""Get a specific scenario by ID."""
	conn = _connect()
	cur = conn.cursor()
	cur.execute("SELECT * FROM call_scenarios WHERE id = ? AND is_active = 1", (scenario_id,))
	row = cur.fetchone()
	conn.close()
	if not row:
		return None
	data = dict(row)
	if data.get("json_schema"):
		try:
			data["json_schema"] = json.loads(data["json_schema"]) if isinstance(data["json_schema"], str) else data["json_schema"]
		except Exception:
			data["json_schema"] = {}
	return data


def _row_to_dict(row: sqlite3.Row) -> Dict[str, Any]:
	data = dict(row)
	if data.get("summary"):
		try:
			data["summary"] = json.loads(data["summary"]) if isinstance(data["summary"], str) else data["summary"]
		except Exception:
			data["summary"] = None
	return data
