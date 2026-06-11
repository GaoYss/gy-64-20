from fastapi import FastAPI, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.routers import appointments, customers, dashboard, inspections, procurement, projects


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="Decoration company project management API",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    errors = exc.errors()
    messages = []
    for err in errors:
        msg = err.get("msg", "")
        loc = err.get("loc", [])
        field_name = loc[-1] if loc else "value"
        if err.get("type") == "value_error":
            clean_msg = msg.replace("Value error, ", "")
            messages.append(clean_msg)
        elif "integer" in msg.lower() or "number" in msg.lower():
            messages.append(f"{field_name.capitalize()} must be a valid number")
        elif "missing" in msg.lower() or "required" in msg.lower():
            messages.append(f"{field_name.capitalize()} is required")
        else:
            messages.append(msg)
    detail = "; ".join(messages) if messages else "Validation error"
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": detail},
    )


app.include_router(dashboard.router)
app.include_router(customers.router)
app.include_router(appointments.router)
app.include_router(projects.router)
app.include_router(procurement.router)
app.include_router(inspections.router)


@app.get("/api/health", tags=["health"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}
