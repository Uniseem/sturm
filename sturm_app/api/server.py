from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from sturm_app.config import load_config
from sturm_app.services.analysis_service import analyze_input

app = FastAPI(title="Sturm Lab API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    input: str = Field(..., min_length=1, max_length=2000)


class AnalyzeResponse(BaseModel):
    expr: str
    processed_str: str
    latex: str
    irreducibility: str
    left_bound: float
    right_bound: float
    roots: list[float]
    plot: dict


@app.get("/api/health")
async def health():
    config = load_config()
    return {"status": "ok", "api_key_configured": bool(config.api_key)}


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze(body: AnalyzeRequest):
    config = load_config()
    if not config.api_key:
        raise HTTPException(
            status_code=503,
            detail="未配置 DeepSeek API Key，请在 sturm_app/local_secrets.py 或环境变量 DEEPSEEK_API_KEY 中设置",
        )

    try:
        result = await analyze_input(body.input.strip(), config.api_key)
        return result
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"分析失败: {exc}") from exc
