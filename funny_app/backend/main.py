from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from slowapi.errors import RateLimitExceeded

from .config import FRONTEND_DIR
from .database import Base, engine
from .routers import auth, counter
from .security import limiter

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Личный счётчик")
app.state.limiter = limiter


@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    return JSONResponse(
        status_code=429,
        content={"detail": "Слишком много попыток. Подождите 1 минуту."},
    )


app.include_router(auth.router)
app.include_router(counter.router)
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.get("/")
def index():
    return FileResponse(FRONTEND_DIR / "index.html")
