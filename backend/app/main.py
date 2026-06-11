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
        field_name = str(loc[-1]).replace("_", " ").capitalize() if loc else "Value"
        err_type = err.get("type", "")
        ctx = err.get("ctx", {})

        if err_type == "value_error":
            clean_msg = msg.replace("Value error, ", "")
            messages.append(clean_msg)
        elif err_type.startswith("int_parsing") or "integer" in msg.lower():
            messages.append(f"{field_name} must be a valid number")
        elif err_type.startswith("float_parsing") or "float" in msg.lower():
            messages.append(f"{field_name} must be a valid number")
        elif err_type.startswith("date_parsing") or "datetime" in msg.lower() or "valid date" in msg.lower():
            messages.append(f"{field_name} must be a valid date")
        elif err_type == "string_too_short" or "too_short" in err_type:
            limit = ctx.get("min_length", ctx.get("field_length", ""))
            messages.append(f"{field_name} must be at least {limit} characters")
        elif err_type == "string_too_long" or "too_long" in err_type:
            limit = ctx.get("max_length", "")
            messages.append(f"{field_name} must be at most {limit} characters")
        elif "greater than" in msg.lower() and "equal" not in msg.lower():
            limit = ctx.get("gt", "")
            messages.append(f"{field_name} must be greater than {limit}")
        elif "greater than or equal" in msg.lower():
            limit = ctx.get("ge", "")
            messages.append(f"{field_name} must be at least {limit}")
        elif "less than or equal" in msg.lower():
            limit = ctx.get("le", "")
            messages.append(f"{field_name} must be at most {limit}")
        elif "less than" in msg.lower():
            limit = ctx.get("lt", "")
            messages.append(f"{field_name} must be less than {limit}")
        elif err_type == "literal_error" or "unexpected" in msg.lower():
            expected = ctx.get("expected", "")
            if isinstance(expected, set) or isinstance(expected, list):
                options = ", ".join(str(x) for x in expected)
                messages.append(f"{field_name} must be one of: {options}")
            else:
                messages.append(f"{field_name} has an invalid value")
        elif "missing" in msg.lower() or "required" in msg.lower() or "field required" in msg.lower():
            messages.append(f"{field_name} is required")
        else:
            messages.append(f"{field_name} has an invalid value")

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
