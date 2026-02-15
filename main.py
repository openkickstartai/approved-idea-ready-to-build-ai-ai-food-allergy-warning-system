"""AllergenShield API — AI Food Allergy Warning System."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, field_validator
from typing import List, Optional
from allergen_engine import analyze_ingredients

app = FastAPI(
    title="AllergenShield API",
    version="1.0.0",
    description="Detect hidden allergens in food ingredient lists.",
)


class AnalyzeRequest(BaseModel):
    text: str
    user_allergens: Optional[List[str]] = None

    @field_validator("text")
    @classmethod
    def text_must_exist(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Ingredient text cannot be empty")
        if len(v) > 5000:
            raise ValueError("Text exceeds 5000 character limit")
        return v

    @field_validator("user_allergens")
    @classmethod
    def limit_allergens(cls, v: Optional[List[str]]) -> Optional[List[str]]:
        if v is not None and len(v) > 20:
            raise ValueError("Max 20 allergens per request")
        return v


@app.get("/health")
def health():
    return {"status": "ok", "version": "1.0.0"}


@app.post("/api/v1/analyze")
def api_analyze(req: AnalyzeRequest):
    try:
        result = analyze_ingredients(req.text, req.user_allergens)
        return {"success": True, "data": result}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/v1/batch")
def api_batch(items: List[AnalyzeRequest]):
    if len(items) > 10:
        raise HTTPException(
            status_code=400,
            detail="Max 10 items per batch (upgrade to Pro for 100)",
        )
    results = []
    for item in items:
        try:
            r = analyze_ingredients(item.text, item.user_allergens)
            results.append({"success": True, "data": r})
        except ValueError as e:
            results.append({"success": False, "error": str(e)})
    return {"success": True, "results": results, "count": len(results)}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
