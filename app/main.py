from fastapi import FastAPI
from app.schemas import ProfileResponse
from app.scraper import fetch_linkedin_profile

app = FastAPI(
    title="Tross LinkedIn API",
    description="A purely reverse-engineered API that directly hits LinkedIn Voyager endpoints.",
)


@app.get("/api/profile", response_model=ProfileResponse)
async def get_profile(url: str):
    """
    Accepts a LinkedIn profile URL and returns structured JSON[cite: 1].
    """
    return await fetch_linkedin_profile(url)
