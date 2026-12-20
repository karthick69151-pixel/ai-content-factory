# Professional AI Content Factory

## Project Status
Stage 1: Foundation Setup in progress.

## Architecture
Modular FastAPI backend with React + Vite frontend.
SQLite database with PostgreSQL migration path.

## Content Categories
Technology, education, business, entertainment, science, lifestyle, finance and more.

## Supported Languages
English, Tamil, Hindi and other languages through configurable settings.

## Supported Platforms
Instagram Reels and YouTube Shorts.

## AI Agents (Planned)
- Research Agent ✓
- Fact Verification Agent
- Script Writer Agent
- Translation Agent
- Video Production Agent
- Audio Agent
- Quality Control Agent
- Approval Agent
- Publishing Agent
- Analytics Agent

## Dashboard
Professional futuristic dark interface with:
- Overview, Research, AI Agents, Script Studio, Translation Studio,
- Video Production, Audio Studio, Approval Centre, Publishing Calendar, Analytics,
- Settings

## Technology Stack
- Python backend with FastAPI
- HTML/CSS/JavaScript frontend with React + Vite
- SQLite initially, with PostgreSQL migration path
- FFmpeg for video processing
- Modular AI provider architecture (Google Gemini prioritized, OpenRouter alternative)
- Secure environment variables for API keys

## Safety Requirements
- Never publish without explicit approval
- Never invent news, facts or statistics
- Never store social media passwords
- Never overwrite original videos
- Preserve logs and error reports
- Require renewed approval if approved content changes

## Development Rules
A. First inspect the complete existing project folder
B. Do not delete or overwrite working code
C. If the Research Agent from the existing starter project is present, inspect and preserve it
D. Create a detailed architecture and development roadmap
E. Explain the purpose of every important folder and module
F. Implement one stage at a time
G. Run tests after every significant change
H. Never claim a feature is implemented until it is tested
I. Prefer free and open-source tools where practical
J. Ask before installing dependencies or using paid APIs

## Stage 1: Foundation Setup
- [ ] Project structure and configuration
- [ ] Backend foundation (FastAPI, database)
- [ ] Frontend foundation (React + Vite dashboard)
- [ ] Environment variable configuration
- [ ] Logging system
- [ ] Research Agent inspection/preservation
- [ ] Test backend startup
- [ ] Test frontend rendering
- [ ] Research Agent test (without paid API)

## Stage 2: Core Agents
- [ ] Research Agent implementation
- [ ] Fact Verification Agent
- [ ] Script Writer Agent
- [ ] Translation Agent
- [ ] Video Production Agent
- [ ] Audio Agent
- [ ] Quality Control Agent
- [ ] Approval Agent
- [ ] Publishing Agent
- [ ] Analytics Agent

---

## Quick Start (When Complete)
1. Install dependencies: `pip install -r requirements.txt`
2. Configure environment: copy `.env.example` to `.env`
3. Run the backend: `python -m uvicorn backend.main:app --reload`
4. Open the frontend at `http://localhost:5173`
5. Use the dashboard to create content projects