import re
from fastapi import HTTPException
from curl_cffi.requests import AsyncSession
from app.config import LI_AT_COOKIE, JSESSIONID, BCOOKIE, BSCOOKIE


async def fetch_linkedin_profile(profile_url: str) -> dict:
    match = re.search(r"linkedin\.com/in/([^/?#]+)", profile_url)
    if not match:
        raise HTTPException(status_code=400, detail="Invalid LinkedIn profile URL")

    vanity_name = match.group(1).strip("/")

    # Modern LinkedIn Dash API endpoint for profiles
    voyager_url = f"https://www.linkedin.com/voyager/api/identity/dash/profiles?q=memberIdentity&memberIdentity={vanity_name}&decorationId=com.linkedin.voyager.dash.deco.identity.profile.FullProfileWithEntities-100"

    raw_jsession = JSESSIONID.strip('"').strip("'")
    csrf_token = raw_jsession.replace("ajax:", "")

    # Enhanced headers mimicking LinkedIn's internal web app client requests
    headers = {
        "accept": "application/vnd.linkedin.normalized+json+2.1",
        "accept-language": "en-US,en;q=0.9",
        "csrf-token": csrf_token,
        "x-restli-protocol-version": "2.0.0",
        "x-li-lang": "en_US",
        "x-requested-with": "XMLHttpRequest",
        "referer": f"https://www.linkedin.com/in/{vanity_name}/",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    }

    cookies = {
        "li_at": LI_AT_COOKIE,
        "JSESSIONID": raw_jsession,
        "bcookie": BCOOKIE,
        "bscookie": BSCOOKIE,
    }

    async with AsyncSession(impersonate="chrome") as session:
        response = await session.get(
            voyager_url, headers=headers, cookies=cookies, allow_redirects=False
        )

        if response.status_code in [301, 302, 303, 307, 308]:
            raise HTTPException(
                status_code=401,
                detail="LinkedIn redirected to login. Please ensure your session cookies are completely fresh.",
            )

        if response.status_code != 200:
            raise HTTPException(
                status_code=response.status_code,
                detail=f"LinkedIn endpoint returned status code {response.status_code}",
            )

        data = response.json()

        profile_data = {
            "name": "",
            "headline": "",
            "location": "",
            "about": "",
            "experience": [],
            "education": [],
            "skills": [],
            "certifications": [],
            "languages": [],
        }

        # Parse the modern Dash API JSON structure
        for item in data.get("included", []):
            if "$type" in item and "Profile" in item.get("$type", ""):
                if not profile_data["name"]:
                    first = item.get("firstName", "")
                    last = item.get("lastName", "")
                    profile_data["name"] = f"{first} {last}".strip()
                if not profile_data["headline"]:
                    profile_data["headline"] = item.get("headline", "")
                if not profile_data["location"]:
                    profile_data["location"] = item.get("locationName", "")
                if not profile_data["about"]:
                    profile_data["about"] = item.get("summary", "")

        return profile_data
