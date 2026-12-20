"""Test all API endpoints."""

import sys
sys.path.insert(0, 'D:/cline/content-factory')

import urllib.request
import json

base = 'http://localhost:8000'

def get(path):
    req = urllib.request.Request(base + path)
    with urllib.request.urlopen(req) as resp:
        return resp.status, json.loads(resp.read())

def post(path, data):
    req = urllib.request.Request(
        base + path,
        data=json.dumps(data).encode(),
        headers={'Content-Type': 'application/json'}
    )
    with urllib.request.urlopen(req) as resp:
        return resp.status, json.loads(resp.read())

print("=== Testing All API Endpoints ===\n")

# Test root
status, data = get("/")
print(f"GET / : {status} - {data.get('message', 'N/A')}")

# Test health
status, data = get("/health")
print(f"GET /health: {status} - {data.get('status', 'N/A')}")

# Test docs
status, _ = get("/docs")
print(f"GET /docs : {status}")

# Test research
status, data = post("/research/", {"niche": "technology", "language": "en"})
print(f"POST /research/: {status} - agent: {data.get('agent')}, status: {data.get('status')}")

# Test verification
status, data = post("/verify/", {"research_output": {"sources": []}})
print(f"POST /verify/: {status} - status: {data.get('status')}")

# Test script writer
status, data = post("/script-writer/", {"verified_facts": {"verified_claims": []}})
print(f"POST /script-writer/: {status} - status: {data.get('status')}")

# Test translation
status, data = post("/translate/", {"source_text": "Hello world", "target_language": "ta"})
print(f"POST /translate/: {status} - status: {data.get('status')}")

# Test quality
status, data = post("/quality/", {"script": {"title": "Test"}, "project_id": "test123"})
print(f"POST /quality/: {status} - passed: {data.get('passed')}")

# Test approval request
status, data = post("/approval/", {"project_id": "test123"})
print(f"POST /approval/: {status} - status: {data.get('status')}")

# Test publishing (should be blocked without approval)
status, data = post("/publish/", {"project_id": "test123", "platform": "instagram_reels"})
print(f"POST /publish/: {status} - status: {data.get('status')} (expected: blocked)")

# Test analytics
status, data = post("/analytics/", {"project_id": "test123", "platform": "instagram_reels", "metrics": {"views": 100}})
print(f"POST /analytics/: {status} - status: {data.get('status')}")

# Test video
status, data = post("/video/", {"script": {"title": "Test"}, "project_id": "test123"})
print(f"POST /video/: {status} - status: {data.get('status')}")

# Test audio
status, data = post("/audio/", {"text": "Hello", "project_id": "test123"})
print(f"POST /audio/: {status} - status: {data.get('status')}")

# Test supported niches
status, data = get("/research/niches")
print(f"GET /research/niches: {status} - {len(data.get('niches', []))} niches")

# Test supported languages
status, data = get("/translate/languages")
print(f"GET /translate/languages: {status} - {len(data.get('languages', {}))} languages")

# Test supported platforms
status, data = get("/publish/platforms")
print(f"GET /publish/platforms: {status} - {data.get('platforms')}")

# Test supported formats
status, data = get("/video/formats")
print(f"GET /video/formats: {status} - {len(data.get('platforms', []))} platforms")

print("\n=== All API endpoint tests completed ===")