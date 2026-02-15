"""
consent_process_evaluator.py
Evaluates consent and participant information processes in IRB applications.

This evaluator assesses criteria related to:
- Voluntary participation (Criterion 9)
- Right to withdraw (Criterion 10)
- Information provided appropriately (Criterion 11)
- Information provided before data collection (Criterion 12)
- Right to withdraw data (Criterion 13)
- How to voice concerns (Criterion 14)
"""

import asyncio
from typing import Dict, Any
from irb_ai_agent.base_evaluator import BaseEvaluator


class ConsentProcessEvaluator(BaseEvaluator):
    """
    Evaluator for Consent Process criteria in IRB applications.
    Assesses criteria 9-14 from the IRB checklist.
    """

    def __init__(self):
        """Initialize evaluator with API handler."""
        super().__init__(
            model="llama-3.3-70b-versatile",
            temperature=0.2,
            max_tokens=4000
        )

        # Set IRB-specific attributes
        self.criteria_numbers = [9, 10, 11, 12, 13, 14]
        self.evaluator_name = "Consent Process Evaluator"

        # Initialize output formatter
        from irb_ai_agent.output_formatter import OutputFormatter
        self.formatter = OutputFormatter(default_width=70)

    async def evaluate(self, document: str) -> Dict[str, Any]:
        """
        Evaluate consent process measures in the IRB application.

        Args:
            document: Full text of the IRB application

        Returns:
            Evaluation result dictionary with criteria assessments
        """

        # Build the evaluation prompt
        evaluation_prompt = f"""Evaluate this IRB application for CONSENT PROCESS measures.

You are assessing criteria 9-14 from the IRB checklist:

**CRITERION 9: Voluntary Participation**
- Is participation in the research voluntary?
- Look for: explicit statement that participation is voluntary, no coercion, freedom to choose

**CRITERION 10: Right to Withdraw**
- Do participants have the right to withdraw from the study at any point in time without any penalty?
- Look for: clear statement about withdrawal rights, no penalties for withdrawal, can stop at any time

**CRITERION 11: Information Provided Appropriately**
- Is information about the study, terms of participation, and participants' rights provided in a manner (language and medium) comprehensible to the participants?
- Look for: appropriate language level, translated if needed, accessible format, culturally appropriate

**CRITERION 12: Information Provided Before Data Collection**
- Is information about the study, terms of participation, and participants' rights provided before the collection of data is initiated?
- Look for: timing of consent process, information shared upfront, consent obtained before data collection

**CRITERION 13: Right to Withdraw Data**
- Do participants know of their right to withdraw their data and identifying information at any point in time without any penalty and are informed about the means to do so?
- Look for: explicit mention of data withdrawal rights, process for withdrawing data, no penalties

**CRITERION 14: How to Voice Concerns**
- Do participants know how to voice their concerns with the study to the investigator and the IRB?
- Look for: contact information for investigator, IRB contact info, complaint procedures

**IRB APPLICATION DOCUMENT:**
---
{document}
---

For each criterion, rate as:
- "Yes" = Adequately addressed with specific measures
- "Partial" = Mentioned but incomplete or vague
- "No" = Not addressed or not mentioned
- "N/A" = Not applicable to this research type

**EVALUATION RULES:**
1. Base evaluation ONLY on what is explicitly stated in the document
2. Look for information in sections 8, 9, 12, and other relevant sections
3. Information may be scattered - search the entire document
4. In justifications, cite specific text from the document or state what is missing

Return your evaluation in this exact JSON format:

{{
  "criteria_results": {{
    "9": "Yes|Partial|No|N/A",
    "10": "Yes|Partial|No|N/A",
    "11": "Yes|Partial|No|N/A",
    "12": "Yes|Partial|No|N/A",
    "13": "Yes|Partial|No|N/A",
    "14": "Yes|Partial|No|N/A"
  }},
  "justifications": {{
    "9": "Explanation based on document content...",
    "10": "Explanation based on document content...",
    "11": "Explanation based on document content...",
    "12": "Explanation based on document content...",
    "13": "Explanation based on document content...",
    "14": "Explanation based on document content..."
  }},
  "flags": ["List any concerns about consent process"],
  "recommendations": ["Suggest improvements for consent process"],
  "strengths": ["What the consent process does well"],
  "missing_information": ["What consent-related info is absent"],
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