"""Start the FastAPI development server with uv run dev.py."""

import uvicorn

if __name__ == "__main__":
    uvicorn.run("app.main:app", reload=True, reload_dirs=["app"])
