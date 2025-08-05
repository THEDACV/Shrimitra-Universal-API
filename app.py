import os
from datetime import datetime
from typing import Dict
from fastapi import FastAPI, HTTPException, Header, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator

# ======================
# CONFIGURATION
# ======================
class Config:
    PORT = int(os.getenv("PORT", "8000"))
    BASE_URL = os.getenv("BASE_URL", f"http://localhost:{PORT}")
    COMPANY_WEBSITE = "https://shrimitranetworks.netlify.app/"
    SUPPORT_EMAIL = "support@shrimitranetworks.com"
    
    # API Keys
    API_KEYS = {
        "free_tier_key": {
            "owner": "Free Tier User",
            "usage": 0,
            "quota": 100,
            "tier": "free"
        },
        "premium_key_123": {
            "owner": "Premium User",
            "usage": 0,
            "quota": 5000,
            "tier": "premium"
        }
    }

# ======================
# FASTAPI SETUP
# ======================
app = FastAPI(
    title="Shrimitra Smart Search API",
    description=f"AI-powered universal search for developers. [Visit our website]({Config.COMPANY_WEBSITE})",
    version="2.0",
    contact={
        "name": "Shrimitra Networks",
        "url": Config.COMPANY_WEBSITE,
        "email": Config.SUPPORT_EMAIL
    },
    license_info={
        "name": "Commercial",
        "url": f"{Config.COMPANY_WEBSITE}/terms"
    },
    servers=[{"url": Config.BASE_URL}],
    docs_url="/docs",
    redoc_url=None
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ======================
# DATA MODELS
# ======================
class SearchQuery(BaseModel):
    query: str = Field(..., min_length=3, max_length=500, 
                     example="Explain quantum computing",
                     description=f"Your search query. [Learn more]({Config.COMPANY_WEBSITE}/docs)")

    @field_validator('query')
    @classmethod
    def validate_query(cls, v: str) -> str:
        if len(v.strip()) < 3:
            raise ValueError("Query must be at least 3 characters")
        if v.lower() == "test":
            raise ValueError("Test queries are not allowed")
        return v.strip()

class APIResponse(BaseModel):
    success: bool
    data: dict
    usage: dict
    timestamp: str
    website: str = Field(Config.COMPANY_WEBSITE, description="Our company website")

# ======================
# CORE FUNCTIONALITY
# ======================
def generate_ai_response(query: str) -> dict:
    """Replace with actual LLM integration"""
    return {
        "type": "answer",
        "content": f"AI-generated response to: {query}",
        "sources": ["Knowledge Base v2.3"],
        "confidence": 0.92,
        "learn_more": f"{Config.COMPANY_WEBSITE}/learn/{query.replace(' ', '-')}"
    }

def validate_api_key(api_key: str):
    if api_key not in Config.API_KEYS:
        raise HTTPException(
            status_code=403,
            detail=f"Invalid API key. [Get one here]({Config.COMPANY_WEBSITE}/signup)"
        )
    
    user = Config.API_KEYS[api_key]
    if user["usage"] >= user["quota"]:
        raise HTTPException(
            status_code=429,
            detail=f"Monthly quota exceeded ({user['usage']}/{user['quota']}). [Upgrade your plan]({Config.COMPANY_WEBSITE}/pricing)"
        )

# ======================
# API ENDPOINTS
# ======================
@app.post("/v1/search", response_model=APIResponse)
async def search(
    request: SearchQuery,
    x_api_key: str = Header(..., alias="X-API-Key")
):
    """Main endpoint for smart search queries
    
    [View API documentation]({Config.COMPANY_WEBSITE}/api-docs)
    """
    validate_api_key(x_api_key)
    
    Config.API_KEYS[x_api_key]["usage"] += 1
    
    return {
        "success": True,
        "data": {
            "query": request.query,
            "response": generate_ai_response(request.query),
            "attribution": f"Powered by Shrimitra Networks - {Config.COMPANY_WEBSITE}"
        },
        "usage": {
            "requests": Config.API_KEYS[x_api_key]["usage"],
            "quota": Config.API_KEYS[x_api_key]["quota"],
            "tier": Config.API_KEYS[x_api_key]["tier"],
            "upgrade_url": f"{Config.COMPANY_WEBSITE}/upgrade"
        },
        "timestamp": datetime.utcnow().isoformat(),
        "website": Config.COMPANY_WEBSITE
    }

@app.get("/v1/usage", response_model=APIResponse)
async def check_usage(x_api_key: str = Header(..., alias="X-API-Key")):
    """Check your current API usage
    
    [Manage your account]({Config.COMPANY_WEBSITE}/account)
    """
    validate_api_key(x_api_key)
    user = Config.API_KEYS[x_api_key]
    return {
        "success": True,
        "data": {
            "owner": user["owner"],
            "tier": user["tier"],
            "account_url": f"{Config.COMPANY_WEBSITE}/account"
        },
        "usage": {
            "used": user["usage"],
            "remaining": user["quota"] - user["usage"],
            "quota": user["quota"],
            "reset_date": "1st of next month"
        },
        "timestamp": datetime.utcnow().isoformat(),
        "website": Config.COMPANY_WEBSITE
    }

# ======================
# HEALTH CHECK & WEBSITE REDIRECTION
# ======================
@app.get("/", include_in_schema=False)
async def root():
    return {
        "status": "active",
        "service": "Shrimitra Smart Search API",
        "version": "2.0",
        "website": Config.COMPANY_WEBSITE,
        "endpoints": {
            "docs": f"{Config.BASE_URL}/docs",
            "search": f"{Config.BASE_URL}/v1/search",
            "usage": f"{Config.BASE_URL}/v1/usage"
        },
        "company": {
            "website": Config.COMPANY_WEBSITE,
            "contact": Config.SUPPORT_EMAIL,
            "pricing": f"{Config.COMPANY_WEBSITE}/pricing"
        }
    }

@app.get("/website", include_in_schema=False)
async def redirect_to_website():
    raise HTTPException(
        status_code=302,
        detail="Redirecting to Shrimitra Networks website",
        headers={"Location": Config.COMPANY_WEBSITE}
    )

# ======================
# DEPLOYMENT SETUP
# ======================
if __name__ == "__main__":
    import uvicorn
    print(f"\n🔗 Company Website: {Config.COMPANY_WEBSITE}")
    print(f"📚 API Documentation: {Config.BASE_URL}/docs\n")
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=Config.PORT,
        proxy_headers=True
    )