"""Full pipeline integration test - starts server, tests complete flow, exits cleanly.

Tests: Project creation → Research → Verification → Script Writer → Translation
→ Quality Control → Approval → Publishing → Analytics

Run with: python tests/test_full_pipeline.py
"""

import sys
import os
import subprocess
import time
import urllib.request
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Start backend server
proc = subprocess.Popen(
    [sys.executable, "-m", "uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"],
    cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
)

time.sleep(6)

BASE = "http://localhost:8000"
results = []


def get(path, timeout=10):
    req = urllib.request.Request(BASE + path)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.status, json.loads(resp.read())


def post(path, data, timeout=10):
    req = urllib.request.Request(
        BASE + path,
        data=json.dumps(data).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.status, json.loads(resp.read())


def test(name, condition, detail=""):
    results.append((name, condition))
    status = "PASS" if condition else "FAIL"
    print(f"  [{status}] {name}" + (f" - {detail}" if detail and not condition else ""))


def main():
    print("=== Full Pipeline Integration Test ===\n")

    # 1. Create a project
    status, data = post("/api/projects", {
        "title": "AI in Technology",
        "niche": "technology",
        "language": "en"
    })
    test("Create project", status == 200 and "project" in data, str(data))
    project_id = data["project"]["id"]
    print(f"  Project ID: {project_id}")

    # 2. Run research
    status, data = post("/research/", {
        "niche": "technology",
        "language": "en",
        "focus": "artificial intelligence",
        "project_id": str(project_id)
    })
    test("Research completed", status == 200 and data.get("status") == "completed", str(data))
    research_output = data

    # 3. Run verification
    status, data = post("/verify/", {
        "research_output": research_output,
        "niche": "technology",
        "language": "en",
        "project_id": str(project_id)
    })
    test("Verification completed", status == 200, str(data))
    verified_facts = data

    # 4. Run script writer
    status, data = post("/script-writer/", {
        "verified_facts": verified_facts,
        "niche": "technology",
        "language": "en",
        "video_format": "instagram_reels",
        "tone": "educational",
        "project_id": str(project_id)
    })
    test("Script writer completed", status == 200 and "title" in data, str(data))
    script = data

    # 5. Run translation
    status, data = post("/translate/", {
        "source_text": script.get("narration", ""),
        "target_language": "ta",
        "source_language": "en",
        "project_id": str(project_id)
    })
    test("Translation completed", status == 200 and "translated_text" in data, str(data))

    # 6. Run quality control
    status, data = post("/quality/", {
        "script": script,
        "project_id": str(project_id)
    })
    test("Quality control completed", status == 200, str(data))

    # 7. Request approval
    status, data = post("/approval/", {
        "project_id": str(project_id),
        "content": script,
        "requires_renewal": True
    })
    test("Approval requested (pending)", status == 200 and data.get("status") == "pending", str(data))

    # 8. Try publishing without approval (should be blocked)
    status, data = post("/publish/", {
        "project_id": str(project_id),
        "platform": "instagram_reels",
        "approval_id": None
    })
    test("Publishing blocked without approval", status == 200 and data.get("status") == "blocked", str(data))

    # 9. Approve the content
    status, data = post("/approval/approve", {
        "project_id": str(project_id),
        "approved_by": "test_user",
        "notes": "Looks good"
    })
    test("Content approved", status == 200 and data.get("status") == "approved", str(data))

    # 10. Publish with approval (will be awaiting_oauth since no real OAuth token)
    status, data = post("/publish/", {
        "project_id": str(project_id),
        "platform": "instagram_reels",
        "video_path": f"data/videos/{project_id}_instagram_reels.mp4",
        "approval_id": str(project_id),
        "caption": "Check out this tech insight!"
    })
    test("Publishing returns awaiting_oauth (no real token)", status == 200 and data.get("status") == "awaiting_oauth", str(data))

    # 11. Collect analytics
    status, data = post("/analytics/", {
        "project_id": str(project_id),
        "platform": "instagram_reels",
        "metrics": {"views": 1500, "likes": 120, "shares": 45, "comments": 23}
    })
    test("Analytics collected", status == 200 and "engagement_rate" in data, str(data))

    # 12. Verify project status in database
    status, data = get(f"/api/projects/{project_id}")
    test("Project retrievable from DB", status == 200 and data["project"]["status"] == "approved", str(data))

    # 13. Verify project tasks in database
    status, data = get(f"/api/projects/{project_id}/tasks")
    test("Project tasks retrievable", status == 200 and len(data["tasks"]) > 0, str(data))

    # Summary
    print("\n=== Pipeline Test Summary ===")
    passed = sum(1 for _, r in results if r)
    total = len(results)
    print(f"Passed: {passed}/{total}")
    for name, result in results:
        status_str = "PASS" if result else "FAIL"
        print(f"  [{status_str}] {name}")

    # Shutdown server
    print("\nStopping test server...")
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
    print("Server stopped.")

    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
