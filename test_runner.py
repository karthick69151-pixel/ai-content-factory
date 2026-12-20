"""Non-blocking test runner: starts backend, runs all tests, exits cleanly."""

import sys
import os
import subprocess
import time
import urllib.request
import json

sys.path.insert(0, 'D:/cline/content-factory')

proc = subprocess.Popen(
    [sys.executable, "-m", "uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"],
    cwd="D:/cline/content-factory",
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
)

time.sleep(6)

base = 'http://localhost:8000'


def get(path, json_response=True):
    req = urllib.request.Request(base + path)
    with urllib.request.urlopen(req, timeout=10) as resp:
        body = resp.read()
        if json_response:
            return resp.status, json.loads(body)
        return resp.status, body.decode()


def post(path, data):
    req = urllib.request.Request(
        base + path,
        data=json.dumps(data).encode(),
        headers={'Content-Type': 'application/json'}
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        return resp.status, json.loads(resp.read())


print("=== Testing All API Endpoints ===\n")
results = []

# Test root
status, data = get("/")
print(f"GET / : {status} - {data.get('message', 'N/A')}")
results.append(("GET /", status == 200))

# Test health
status, data = get("/health")
print(f"GET /health: {status} - {data.get('status', 'N/A')}")
results.append(("GET /health", status == 200))

# Test docs
status, _ = get("/docs", json_response=False)
print(f"GET /docs : {status}")
results.append(("GET /docs", status == 200))

# Test projects
status, data = get("/api/projects")
print(f"GET /api/projects: {status} - {len(data.get('projects', []))} projects")
results.append(("GET /api/projects", status == 200))

# Test research
status, data = post("/research/", {"niche": "technology", "language": "en"})
print(f"POST /research/: {status} - agent: {data.get('agent')}, status: {data.get('status')}")
results.append(("POST /research/", status == 200 and data.get('status') == 'completed'))

# Test verification
status, data = post("/verify/", {"research_output": {"sources": []}})
print(f"POST /verify/: {status} - status: {data.get('status')}")
results.append(("POST /verify/", status == 200))

# Test script writer
status, data = post("/script-writer/", {"verified_facts": {"verified_claims": []}})
print(f"POST /script-writer/: {status} - status: {data.get('status')}")
results.append(("POST /script-writer/", status == 200))

# Test translation
status, data = post("/translate/", {"source_text": "Hello world", "target_language": "ta"})
print(f"POST /translate/: {status} - status: {data.get('status')}")
results.append(("POST /translate/", status == 200))

# Test quality
status, data = post("/quality/", {"script": {"title": "Test"}, "project_id": "test123"})
print(f"POST /quality/: {status} - passed: {data.get('passed')}")
results.append(("POST /quality/", status == 200))

# Test approval request
status, data = post("/approval/", {"project_id": "test123"})
print(f"POST /approval/: {status} - status: {data.get('status')}")
results.append(("POST /approval/", status == 200 and data.get('status') == 'pending'))

# Test publishing (should be blocked without approval)
status, data = post("/publish/", {"project_id": "test123", "platform": "instagram_reels"})
print(f"POST /publish/: {status} - status: {data.get('status')} (expected: blocked)")
results.append(("POST /publish/ blocked", status == 200 and data.get('status') == 'blocked'))

# Test analytics
status, data = post("/analytics/", {"project_id": "test123", "platform": "instagram_reels", "metrics": {"views": 100}})
print(f"POST /analytics/: {status} - status: {data.get('status')}")
results.append(("POST /analytics/", status == 200))

# Test video
status, data = post("/video/", {"script": {"title": "Test"}, "project_id": "test123"})
print(f"POST /video/: {status} - status: {data.get('status')}")
results.append(("POST /video/", status == 200))

# Test audio
status, data = post("/audio/", {"text": "Hello", "project_id": "test123"})
print(f"POST /audio/: {status} - status: {data.get('status')}")
results.append(("POST /audio/", status == 200))

# Test supported niches
status, data = get("/research/niches")
print(f"GET /research/niches: {status} - {len(data.get('niches', []))} niches")
results.append(("GET /research/niches", status == 200))

# Test supported languages
status, data = get("/translate/languages")
print(f"GET /translate/languages: {status} - {len(data.get('languages', {}))} languages")
results.append(("GET /translate/languages", status == 200))

# Test supported platforms
status, data = get("/publish/platforms")
print(f"GET /publish/platforms: {status} - {data.get('platforms')}")
results.append(("GET /publish/platforms", status == 200))

# Test supported formats
status, data = get("/video/formats")
print(f"GET /video/formats: {status} - {len(data.get('platforms', []))} platforms")
results.append(("GET /video/formats", status == 200))

# Test agent imports
from backend.agents.research_agent import ResearchAgent
from backend.agents.verification_agent import VerificationAgent
from backend.agents.script_writer_agent import ScriptWriterAgent
from backend.agents.translation_agent import TranslationAgent
from backend.agents.video_production_agent import VideoProductionAgent
from backend.agents.audio_agent import AudioAgent
from backend.agents.quality_control_agent import QualityControlAgent
from backend.agents.approval_agent import ApprovalAgent
from backend.agents.publishing_agent import PublishingAgent
from backend.agents.analytics_agent import AnalyticsAgent
results.append(("All agent imports", True))

# Test Research Agent execution
agent = ResearchAgent("test")
r = agent.run(niche="technology", language="en")
print(f"Research Agent execution: status={r['status']}, confidence={r['confidence']}, sources={len(r['sources'])}")
results.append(("Research Agent execution", r['status'] == 'completed'))

# Test database
from backend.core.database import create_tables, engine
create_tables()
from sqlalchemy import inspect
inspector = inspect(engine)
tables = inspector.get_table_names()
print(f"Database tables: {tables}")
results.append(("Database tables", len(tables) >= 3))

# Test projects create endpoint
status, data = post("/api/projects", {"title": "Test Project", "niche": "technology", "language": "en"})
print(f"POST /api/projects: {status} - project id: {data.get('project', {}).get('id')}")
results.append(("POST /api/projects", status == 200 and 'project' in data))

print("\n=== Test Summary ===")
passed = sum(1 for _, r in results if r)
total = len(results)
print(f"Passed: {passed}/{total}")
for name, result in results:
    status_str = "PASS" if result else "FAIL"
    print(f"  [{status_str}] {name}")

print("\nShutting down test server...")
proc.terminate()
try:
    proc.wait(timeout=5)
except subprocess.TimeoutExpired:
    proc.kill()
print("Server stopped.")
