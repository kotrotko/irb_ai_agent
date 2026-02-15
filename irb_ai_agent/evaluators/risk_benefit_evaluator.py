"""
risk_benefit_evaluator.py
Evaluates risk and benefit assessment in IRB applications.

This evaluator assesses criteria related to:
- Risks minimized and reasonable (Criterion 7)
- Risks reasonable relative to benefits (Criterion 8)
"""

import asyncio
from typing import Dict, Any
from irb_ai_agent.base_evaluator import BaseEvaluator


class RiskBenefitEvaluator(BaseEvaluator):
    """
    Evaluator for Risk & Benefit Assessment criteria in IRB applications.
    Assesses criteria 7-8 from the IRB checklist.
    """

    def __init__(self):
        """Initialize evaluator with API handler."""
        super().__init__(
            model="llama-3.3-70b-versatile",
            temperature=0.2,
            max_tokens=4000
        )

        # Set IRB-specific attributes
        self.criteria_numbers = [7, 8]
        self.evaluator_name = "Risk & Benefit Evaluator"

        # Initialize output formatter
        from irb_ai_agent.output_formatter import OutputFormatter
        self.formatter = OutputFormatter(default_width=70)

    async def evaluate(self, document: str) -> Dict[str, Any]:
        """
        Evaluate risk and benefit assessment in the IRB application.

        Args:
            document: Full text of the IRB application

        Returns:
            Evaluation result dictionary with criteria assessments
        """

        # Build the evaluation prompt
        evaluation_prompt = f"""Evaluate this IRB application for RISK & BENEFIT ASSESSMENT.

You are assessing criteria 7-8 from the IRB checklist:

**CRITERION 7: Risks Minimized and Reasonable**
- Are risks to participants minimized and reasonable in relation to any anticipated benefits, if any, to the subject?
- Look for: risk assessment, risk minimization strategies, proportionality to individual participant benefits
- Consider: What risks are identified? How are they minimized? Are they reasonable given what participants might gain?

**CRITERION 8: Risks Reasonable Relative to Knowledge Gained**
- Are risks to participants minimized and reasonable in relation to the importance of the knowledge that is expected from the study?
- Look for: societal/scientific benefits, contribution to knowledge, justification for risks
- Consider: What will be learned from this study? Are the risks justified by the potential knowledge gained?

**IRB APPLICATION DOCUMENT:**
---
{document}
---

For each criterion, rate as:
- "Yes" = Adequately addressed with clear risk-benefit analysis
- "Partial" = Mentioned but incomplete or lacking detail
- "No" = Not addressed or insufficient risk-benefit assessment
- "N/A" = Not applicable to this research type

**EVALUATION RULES:**
1. Base evaluation ONLY on what is explicitly stated in the document
2. Look primarily in section 9 (Risks) and section 13 (Benefits)
3. Consider whether risks are identified, analyzed, and justified
4. Assess whether benefits to participants AND to society/knowledge are discussed
5. In justifications, cite specific text or state what is missing

Return your evaluation in this exact JSON format:

{{
  "criteria_results": {{
    "7": "Yes|Partial|No|N/A",
    "8": "Yes|Partial|No|N/A"
  }},
  "justifications": {{
    "7": "Detailed explanation of risk minimization and reasonableness relative to participant benefits...",
    "8": "Detailed explanation of risk reasonableness relative to knowledge gained..."
  }},
  "flags": ["List concerns about risk-benefit balance"],
  "recommendations": ["Suggest improvements for risk-benefit analysis"],
  "strengths": ["What the risk-benefit analysis does well"],
  "missing_information": ["What risk/benefit info is absent"],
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