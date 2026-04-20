from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.config import load_policy
from app.logger import DecisionLogger
from app.routes import build_logs_router, build_router


BASE_DIR = Path(__file__).resolve().parent.parent
POLICY_PATH = BASE_DIR / "configs" / "policy.example.yaml"
DB_PATH = BASE_DIR / "data" / "aegis.db"


def create_app(
    policy_path: str | Path = POLICY_PATH,
    db_path: str | Path = DB_PATH,
) -> FastAPI:
    policy = load_policy(policy_path)
    logger = DecisionLogger(db_path)

    app = FastAPI(title="Aegis")

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        errors = []
        for error in exc.errors():
            location = ".".join(str(part) for part in error["loc"] if part != "body")
            errors.append(
                {
                    "field": location or "request",
                    "message": error["msg"],
                }
            )
        return JSONResponse(
            status_code=422,
            content={
                "error": "Invalid request body",
                "details": errors,
            },
        )

    app.include_router(build_router(policy, logger), prefix="/policy")
    app.include_router(build_logs_router(logger))
    return app


app = create_app()
