from typing import Any, Dict, Optional
from pydantic import BaseModel


class TriggerCallRequest(BaseModel):
	driverName: str
	phoneNumber: str
	loadNumber: str
	scenarioType: str = "driver-checkin"


class CallLog(BaseModel):
	id: str
	driverName: Optional[str] = None
	phoneNumber: Optional[str] = None
	loadNumber: Optional[str] = None
	timestamp: Optional[str] = None
	status: Optional[str] = None
	durationSeconds: Optional[int] = None
	summary: Optional[Dict[str, Any]] = None
	transcript: Optional[str] = None
