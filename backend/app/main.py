from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .core.config import settings
from .routers.health import router as health_router
from .routers.config import router as config_router
from .routers.calls import router as calls_router
from .routers.webhooks import router as webhooks_router
from .routers.scenarios import router as scenarios_router

app = FastAPI(title="Lovable Agent Backend", version="0.1.0")

# CORS
app.add_middleware(
	CORSMiddleware,
	allow_origins=settings.cors_origins,
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)

# Routers
app.include_router(health_router, prefix="/api/health", tags=["health"]) 
app.include_router(config_router, prefix="/api/config", tags=["config"]) 
app.include_router(calls_router, prefix="/api/calls", tags=["calls"]) 
app.include_router(webhooks_router, prefix="/api/webhooks", tags=["webhooks"]) 
app.include_router(scenarios_router, prefix="/api/scenarios", tags=["scenarios"]) 

@app.get("/")
def root():
	return {"status": "ok", "service": "lovable-agent-backend"}
