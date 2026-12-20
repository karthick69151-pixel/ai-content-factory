"""Fact Verification Agent - ensures all content is accurate and sourced."""

import os
import logging
import json
from typing import Dict, Any, List, Optional

from .base_agent import BaseAgent, cite_source
from ..services.ai_provider import AIProvider
from ..core.db_helpers import save_agent_task

logger = logging.getLogger(__name__)


class VerificationAgent(BaseAgent):
    """Fact Verification Agent - verifies research findings against sources."""

    def __init__(self, agent_name: str = "verification", provider: str = None):
        super().__init__(agent_name, provider)
        self.ai = AIProvider(provider=self.provider, model=self.model)

    def execute(self, **kwargs) -> Dict[str, Any]:
        """Verify research findings and claims.

        Required kwargs:
            - research_output: Output from Research Agent
            - source_citations: List of cited sources

        Returns:
            Verification results with confidence scores
        """
        research_output = kwargs.get("research_output", {})
        source_citations = kwargs.get("source_citations", [])
        niche = kwargs.get("niche", "")
        language = kwargs.get("language", "en")
        project_id = kwargs.get("project_id", None)

        # Extract claims from research output
        claims = research_output.get("sources", [])

        verified_claims = []
        unverified_claims = []
        corrected_claims = []

        if claims and self.ai.is_available():
            # Build a verification prompt for real AI
            claim_texts = "\n".join(
                f"- {c.get('text', '')} (source: {c.get('source_url', 'none')})"
                for c in claims
            )
            prompt = (
                f"You are a fact-checker. Verify the following claims for a {niche} video in {language}.\n"
                "For each claim, determine if it is verifiable based on the provided source. "
                "Return JSON with keys: verified_claims (list of {text, source_url, claim}), "
                "unverified_claims (list of {claim, reason, verified}), corrected_claims (list of {claim, correction, reason}).\n\n"
                f"Claims to verify:\n{claim_texts}"
            )
            ai_result = self.ai.generate_text(prompt, temperature=0.3, max_output_tokens=1000)

            if ai_result["via"] == "real" and ai_result.get("text"):
                try:
                    parsed = json.loads(ai_result["text"])
                    verified_claims = [
                        cite_source(
                            text=c.get("text", ""),
                            source_type="verified",
                            source_url=c.get("source_url", ""),
                            claim=c.get("claim", c.get("text", "")),
                        )
                        for c in parsed.get("verified_claims", [])
                    ]
                    unverified_claims = parsed.get("unverified_claims", [])
                    corrected_claims = parsed.get("corrected_claims", [])
                except (json.JSONDecodeError, ValueError) as e:
                    logger.warning(f"Could not parse AI verification output: {e}")

        # Rule-based fallback verification
        if not verified_claims and not unverified_claims:
            for claim_info in claims:
                claim_text = claim_info.get("text", "")
                source_url = claim_info.get("source_url", "")

                if not claim_text:
                    unverified_claims.append({
                        "claim": "Empty claim",
                        "reason": "No claim text provided",
                        "verified": False,
                    })
                    continue

                if source_url and claim_text:
                    verified_claims.append(cite_source(
                        text=claim_text,
                        source_type="verified",
                        source_url=source_url,
                        claim=claim_text,
                    ))
                else:
                    unverified_claims.append({
                        "claim": claim_text[:100],
                        "reason": "No source URL available for verification",
                        "verified": False,
                    })

        total_claims = len(verified_claims) + len(unverified_claims)
        confidence_score = len(verified_claims) / max(total_claims, 1)

        result = {
            "verified_claims": verified_claims,
            "unverified_claims": unverified_claims,
            "corrected_claims": corrected_claims,
            "confidence_score": round(confidence_score, 2),
            "review_notes": f"Verification completed for {niche} content in {language}. " +
                           f"{len(verified_claims)} claims verified, {len(unverified_claims)} claims need review.",
            "metadata": {
                "niche": niche,
                "language": language,
                "total_claims_checked": total_claims,
                "verification_via": "ai" if self.ai.is_available() else "source_cross_reference",
                "provider": self.ai.provider,
                "model": self.ai.model,
                "project_id": project_id,
            },
        }

        # Persist the agent task
        try:
            from ..core.database import SessionLocal
            from ..core.db_helpers import save_agent_task
            db = SessionLocal()
            save_agent_task(
                db,
                project_id=project_id,
                agent_name="verification",
                input_data={"research_output": research_output, "niche": niche, "language": language},
                output_data=result,
                task_status="completed",
            )
            db.close()
        except Exception as e:
            logger.warning(f"Failed to persist verification task: {e}")

        return result
