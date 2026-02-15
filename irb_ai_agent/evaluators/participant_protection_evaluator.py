"""
participant_protection_evaluator.py
Evaluates participant protection measures in IRB applications.
"""

import asyncio
from typing import Dict, Any
from irb_ai_agent.base_evaluator import BaseEvaluator


class ParticipantProtectionEvaluator(BaseEvaluator):
    """
    Evaluator for Participant Protection criteria in IRB applications.
    Assesses criteria 1-6 from the IRB checklist.
    """

    def __init__(self):
        """Initialize evaluator with API handler."""
        super().__init__(
            model="llama-3.3-70b-versatile",
            temperature=0.2,
            max_tokens=4000
        )

        # Set IRB-specific attributes
        self.criteria_numbers = [1, 2, 3, 4, 5, 6]
        self.evaluator_name = "Participant Protection Evaluator"

        # Initialize output formatter
        from irb_ai_agent.output_formatter import OutputFormatter
        self.formatter = OutputFormatter(default_width=70)

    async def evaluate(self, document: str) -> Dict[str, Any]:
        """
        Evaluate participant protection measures in the IRB application.

        Args:
            document: Full text of the IRB application

        Returns:
            Evaluation result dictionary with criteria assessments
        """

        # Build the evaluation prompt
        evaluation_prompt = f"""Evaluate this IRB application for PARTICIPANT PROTECTION measures.

You are assessing criteria 1-6 from the IRB checklist:

**CRITERION 1: Privacy Protection**
- Does the protocol protect participants' right to privacy?

**CRITERION 2: Dignity Protection**
- Does the protocol protect participants' right to dignity?

**CRITERION 3: Comfort Protection**
- Does the protocol protect participants' right to comfort?

**CRITERION 4: Protection via Adequate Facilities**
- Are participants protected through adequate facilities?

**CRITERION 5: Protection via Adequate Procedures**
- Are participants protected through adequate procedures?

**CRITERION 6: Protection via Professional Attention**
- Are participants protected through provision of professional attention when needed?

**IRB APPLICATION DOCUMENT:**
---
{document}
---

For each criterion, rate as:
- "Yes" = Adequately addressed
- "Partial" = Mentioned but incomplete
- "No" = Not addressed
- "N/A" = Not applicable

Return your evaluation in this exact JSON format:

{{
  "criteria_results": {{
    "1": "Yes|Partial|No|N/A",
    "2": "Yes|Partial|No|N/A",
    "3": "Yes|Partial|No|N/A",
    "4": "Yes|Partial|No|N/A",
    "5": "Yes|Partial|No|N/A",
    "6": "Yes|Partial|No|N/A"
  }},
  "justifications": {{
    "1": "Brief explanation...",
    "2": "Brief explanation...",
    "3": "Brief explanation...",
    "4": "Brief explanation...",
    "5": "Brief explanation...",
    "6": "Brief explanation..."
  }},
  "flags": ["List any concerns"],
  "recommendations": ["List suggestions"],
  "confidence": 0.85
}}
"""

        # Use the base class evaluation workflow
        result = await asyncio.to_thread(
            self.evaluate_with_prompt,
            document=document,
            evaluation_prompt=evaluation_prompt
        )

        return result

    def print_evaluation_results(self, result):
        """
        Display evaluation results using OutputFormatter.

        Args:
            result: Evaluation result dictionary
        """
        self.formatter.print_evaluation_results(result)