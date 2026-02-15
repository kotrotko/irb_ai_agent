"""
recruitment_evaluator.py
Evaluates participant recruitment procedures in IRB applications.

This evaluator assesses:
- Non-discriminatory recruitment (Criterion 15)
"""

import asyncio
from typing import Dict, Any
from irb_ai_agent.base_evaluator import BaseEvaluator


class RecruitmentEvaluator(BaseEvaluator):
    """
    Evaluator for Recruitment criteria in IRB applications.
    Assesses criterion 15 from the IRB checklist.
    """

    def __init__(self):
        """Initialize evaluator with API handler."""
        super().__init__(
            model="llama-3.3-70b-versatile",
            temperature=0.2,
            max_tokens=4000
        )

        # Set IRB-specific attributes
        self.criteria_numbers = [15]
        self.evaluator_name = "Recruitment Evaluator"

        # Initialize output formatter
        from irb_ai_agent.output_formatter import OutputFormatter
        self.formatter = OutputFormatter(default_width=70)

    async def evaluate(self, document: str) -> Dict[str, Any]:
        """
        Evaluate recruitment procedures in the IRB application.

        Args:
            document: Full text of the IRB application

        Returns:
            Evaluation result dictionary with criteria assessments
        """

        # Build the evaluation prompt
        evaluation_prompt = f"""Evaluate this IRB application for RECRUITMENT PROCEDURES.

You are assessing criterion 15 from the IRB checklist:

**CRITERION 15: Non-discriminatory Recruitment**
- Does the protocol describe participant recruitment procedures that do not underrepresent any gender or minority group unless scientifically justified?
- Look for: 
  * Recruitment methods and strategies
  * Target participant demographics
  * Inclusion/exclusion criteria
  * Justification for any limitations on participant selection
  * Efforts to ensure diverse representation
  * Scientific rationale if specific groups are excluded or targeted

**Key Questions:**
- How will participants be recruited?
- Are there any restrictions based on gender, ethnicity, age, or other characteristics?
- If restrictions exist, are they scientifically justified?
- Does the recruitment approach ensure fair representation?
- Are vulnerable or minority populations appropriately included or excluded with justification?

**IRB APPLICATION DOCUMENT:**
---
{document}
---

For this criterion, rate as:
- "Yes" = Recruitment procedures are clearly described and do not inappropriately exclude any groups, OR exclusions are scientifically justified
- "Partial" = Recruitment described but lacks clarity on inclusivity, or justification for exclusions is weak
- "No" = Recruitment procedures appear discriminatory without justification, or recruitment approach is not described
- "N/A" = Not applicable (rare for this criterion)

**EVALUATION RULES:**
1. Base evaluation ONLY on what is explicitly stated in the document
2. Look primarily in sections 5 (Target Participants) and 6 (Subject Selection Criteria)
3. Consider both who IS included and who MIGHT BE excluded
4. Assess whether any exclusions are scientifically justified
5. In justification, cite specific text about recruitment methods and participant selection

Return your evaluation in this exact JSON format:

{{
  "criteria_results": {{
    "15": "Yes|Partial|No|N/A"
  }},
  "justifications": {{
    "15": "Detailed explanation of recruitment procedures and their fairness/inclusivity..."
  }},
  "flags": ["List concerns about recruitment discrimination or exclusion"],
  "recommendations": ["Suggest improvements for recruitment procedures"],
  "strengths": ["What the recruitment approach does well"],
  "missing_information": ["What recruitment info is absent"],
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