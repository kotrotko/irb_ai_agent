"""
participant_protection_evaluator.py
Evaluates participant protection measures in IRB applications.

This evaluator assesses criteria related to:
- Privacy protection (Criterion 1)
- Dignity protection (Criterion 2)
- Comfort protection (Criterion 3)
- Adverse consequences protection (Criteria 4, 5, 6)
"""

import asyncio
from irb_ai_agent.base_evaluator import BaseEvaluator
from typing import Dict, Any
from irb_ai_agent.api_handler import APIHandler

class ParticipantProtectionEvaluator(BaseEvaluator):
    """
    Evaluator for Participant Protection criteria in IRB applications.

    Assesses criteria 1-6 from the IRB checklist:
    1. Privacy protection
    2. Dignity protection
    3. Comfort protection
    4. Protection via adequate facilities
    5. Protection via adequate procedures
    6. Protection via professional attention when needed

    Inherits common functionality from BaseEvaluator.
    """

    def __init__(self, api_handler):
        """
        Initialize the Participant Protection Evaluator.

        Args:
            api_handler: Configured APIHandler instance
        """
        super().__init__(
            api_handler=api_handler,
            criteria_numbers=[1, 2, 3, 4, 5, 6],
            evaluator_name="Participant Protection Evaluator"
        )

    def check_protection_keywords(self, document: str) -> Dict[str, Any]:
        """
        Check for key protection-related keywords in the document.

        This provides quick validation before detailed AI evaluation.

        Args:
            document: Full IRB application text

        Returns:
            Dictionary with keyword detection results
        """
        keywords = {
            'privacy': ['privacy', 'confidential', 'anonymous', 'identifier'],
            'dignity': ['dignity', 'respect', 'autonomy', 'voluntary'],
            'comfort': ['comfort', 'distress', 'emotional', 'psychological'],
            'facilities': ['private', 'room', 'location', 'setting', 'facility'],
            'procedures': ['procedure', 'protocol', 'safeguard', 'measure'],
            'referrals': ['referral', 'medical', 'mental health', 'counseling', 'specialist']
        }

        found_keywords = self.find_keywords(document,
                                            [word for category in keywords.values() for word in category])

        return {
            'privacy_mentions': any(found_keywords.get(k, False) for k in keywords['privacy']),
            'dignity_mentions': any(found_keywords.get(k, False) for k in keywords['dignity']),
            'comfort_mentions': any(found_keywords.get(k, False) for k in keywords['comfort']),
            'facilities_mentions': any(found_keywords.get(k, False) for k in keywords['facilities']),
            'procedures_mentions': any(found_keywords.get(k, False) for k in keywords['procedures']),
            'referrals_mentions': any(found_keywords.get(k, False) for k in keywords['referrals']),
            'found_keywords': found_keywords
        }

    async def evaluate(self, document: str) -> Dict[str, Any]:
        """
        Evaluate participant protection measures in the IRB application.

        Searches the ENTIRE document for information about:
        - Privacy protections (anonymity, confidentiality)
        - Dignity and respect for participants
        - Comfort and minimization of distress
        - Adequate facilities (private interview spaces)
        - Adequate procedures (protocols, safeguards)
        - Professional support availability (referrals)

        Args:
            document: Full text of the IRB application

        Returns:
            Evaluation result dictionary with criteria assessments
        """
        # First, run keyword detection
        keyword_check = self.check_protection_keywords(document)

        # Build the evaluation prompt
        system_prompt = """You are an expert IRB (Institutional Review Board) reviewer evaluating research ethics applications. 

Your role is to assess whether the proposed research adequately protects participants' rights and wellbeing.

Focus on evidence-based evaluation:
- Look for SPECIFIC measures, not just general statements
- Consider whether protections are adequate for the research context
- Flag vague or missing information
- Be constructive in recommendations"""

        evaluation_prompt = f"""Evaluate this IRB application for PARTICIPANT PROTECTION measures.

You are assessing criteria 1-6 from the IRB checklist:

**CRITERION 1: Privacy Protection**
- Does the protocol protect participants' right to privacy?
- Look for: confidentiality measures, anonymity, data storage security, limited access to identifying information
- Evidence needed: specific descriptions of how privacy will be maintained

**CRITERION 2: Dignity Protection**
- Does the protocol protect participants' right to dignity?
- Look for: respectful treatment, autonomy, voluntary participation, informed consent
- Evidence needed: clear respect for participants as individuals, no coercion

**CRITERION 3: Comfort Protection**
- Does the protocol protect participants' right to comfort?
- Look for: minimal distress, sensitive topics handled carefully, right to skip questions, emotional support available
- Evidence needed: consideration of participant wellbeing during research

**CRITERION 4: Protection via Adequate Facilities**
- Are participants protected from adverse consequences through adequate facilities?
- Look for: private interview spaces, comfortable settings, appropriate locations
- Evidence needed: specific mention of where research will be conducted and why it's appropriate

**CRITERION 5: Protection via Adequate Procedures**
- Are participants protected from adverse consequences through adequate procedures?
- Look for: protocols for handling sensitive information, procedures if participant becomes distressed, data security procedures
- Evidence needed: clear procedural safeguards described

**CRITERION 6: Protection via Professional Attention**
- Are participants protected through provision of professional attention when needed?
- Look for: referrals to specialists (medical, legal, mental health), information about support services, researcher qualifications
- Evidence needed: clear plan for professional support if needed

**IRB APPLICATION DOCUMENT:**
---
{document}
---

**KEYWORD DETECTION RESULTS:**
Privacy keywords found: {keyword_check['privacy_mentions']}
Dignity keywords found: {keyword_check['dignity_mentions']}
Comfort keywords found: {keyword_check['comfort_mentions']}
Facilities keywords found: {keyword_check['facilities_mentions']}
Procedures keywords found: {keyword_check['procedures_mentions']}
Referrals keywords found: {keyword_check['referrals_mentions']}

**EVALUATION INSTRUCTIONS:**

For each criterion, search the ENTIRE document (the information may be scattered across sections 7, 8, 9, 11, 12, etc.).

Rate each criterion as:
- "Yes" = Adequately addressed with specific measures
- "Partial" = Mentioned but vague, incomplete, or needs strengthening
- "No" = Not addressed or severely inadequate
- "N/A" = Not applicable to this type of research

**CRITICAL EVALUATION PRINCIPLES:**
1. Look for SPECIFIC measures, not just general statements like "we will protect privacy"
2. Consider the research context - are the protections appropriate for interviewing manas tellers about religious beliefs?
3. Check if protections are realistic and implementable
4. Flag contradictions (e.g., saying data is anonymous but collecting names)
5. Be constructive - if something is missing, explain what should be added

**SCORING PROCESS:**
For each criterion 1-6:
1. Search entire document for relevant information
2. Assess adequacy of protections
3. Rate as Yes/Partial/No/N/A
4. Provide specific justification citing what you found (or didn't find)
5. Identify any red flags or concerns
6. Suggest improvements if needed

**OUTPUT FORMAT:**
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
    "1": "Detailed explanation of privacy protection assessment, citing specific evidence from the application...",
    "2": "Detailed explanation of dignity protection assessment...",
    "3": "Detailed explanation of comfort protection assessment...",
    "4": "Detailed explanation of facilities assessment...",
    "5": "Detailed explanation of procedures assessment...",
    "6": "Detailed explanation of professional attention assessment..."
  }},
  "flags": [
    "List specific concerns or red flags found",
    "Each flag should be actionable"
  ],
  "recommendations": [
    "Specific suggestions for improvement",
    "What should be added or clarified"
  ],
  "strengths": [
    "What the application does well",
    "Positive aspects of participant protection"
  ],
  "missing_information": [
    "What information is absent but needed",
    "What sections lack detail"
  ],
  "confidence": 0.85
}}

**IMPORTANT:** 
- Justify ALL ratings with specific evidence from the document
- If information is scattered, cite multiple sections
- Be precise about what's missing
- Confidence should reflect how clear the evidence is (0.0-1.0)
"""

        # Use the base class evaluation workflow
        result = await asyncio.to_thread(
            self.evaluate_with_prompt,
            document=document,
            evaluation_prompt=evaluation_prompt,
            system_prompt=system_prompt
        )

        # Add keyword check results to output
        result['keyword_check'] = keyword_check

        return result


def print_evaluation_results(result: Dict[str, Any]):
    """
    Pretty-print evaluation results.

    Args:
        result: Evaluation result dictionary
    """
    print("=" * 70)
    print(f"EVALUATION RESULTS - {result.get('evaluator_name', 'Unknown Evaluator')}")
    print("=" * 70)

    # Print criteria results
    if 'criteria_results' in result:
        print("\nCRITERIA ASSESSMENT:")
        print("-" * 70)

        criteria_names = {
            1: "Privacy Protection",
            2: "Dignity Protection",
            3: "Comfort Protection",
            4: "Protection via Adequate Facilities",
            5: "Protection via Adequate Procedures",
            6: "Protection via Professional Attention"
        }

        for criterion_num in sorted(result['criteria_results'].keys(), key=int):
            rating = result['criteria_results'][criterion_num]
            name = criteria_names.get(int(criterion_num), f"Criterion {criterion_num}")

            # Color-code the rating
            if rating == "Yes":
                status = "✓ YES"
            elif rating == "Partial":
                status = "⚠ PARTIAL"
            elif rating == "No":
                status = "✗ NO"
            else:
                status = "○ N/A"

            print(f"\n{criterion_num}. {name}: {status}")

            # Print justification
            if 'justifications' in result and str(criterion_num) in result['justifications']:
                justification = result['justifications'][str(criterion_num)]
                # Wrap text at 66 characters (70 - 4 for indent)
                import textwrap
                wrapped = textwrap.fill(justification, width=66, initial_indent="   ", subsequent_indent="   ")
                print(wrapped)

    # Print flags
    if result.get('flags'):
        print("\n" + "=" * 70)
        print("⚠ FLAGS / CONCERNS:")
        print("=" * 70)
        for i, flag in enumerate(result['flags'], 1):
            print(f"{i}. {flag}")

    # Print recommendations
    if result.get('recommendations'):
        print("\n" + "=" * 70)
        print("💡 RECOMMENDATIONS:")
        print("=" * 70)
        for i, rec in enumerate(result['recommendations'], 1):
            print(f"{i}. {rec}")

    # Print strengths
    if result.get('strengths'):
        print("\n" + "=" * 70)
        print("✓ STRENGTHS:")
        print("=" * 70)
        for i, strength in enumerate(result['strengths'], 1):
            print(f"{i}. {strength}")

    # Print missing information
    if result.get('missing_information'):
        print("\n" + "=" * 70)
        print("❓ MISSING INFORMATION:")
        print("=" * 70)
        for i, missing in enumerate(result['missing_information'], 1):
            print(f"{i}. {missing}")

    # Print confidence
    if 'confidence' in result:
        confidence_pct = result['confidence'] * 100
        print(f"\n" + "=" * 70)
        print(f"Confidence Level: {confidence_pct:.0f}%")
        print("=" * 70)

    # Print errors if any
    if 'error' in result:
        print("\n" + "=" * 70)
        print("❌ ERROR:")
        print("=" * 70)
        print(result.get('error'))
        if 'error_message' in result:
            print(f"Details: {result['error_message']}")


"""
Output formatter for displaying grading results.

This module provides utilities for consistently formatting and displaying
grading results across all evaluators.
"""

from typing import Dict, Any, Optional, List
from datetime import datetime


class OutputFormatter:
    """
    Handles formatting and display of grading results.

    Provides methods for printing headers, sections, component breakdowns,
    and complete grading reports in a consistent format.
    """

    def __init__(self, default_width: int = 60):
        """
        Initialize the OutputFormatter.

        Args:
            default_width: Default width for formatted output
        """
        self.default_width = default_width

    def print_header(self, title: str, width: Optional[int] = None, char: str = "=") -> None:
        """
        Print a formatted header.

        Args:
            title: Header title text
            width: Total width of the header (uses default if None)
            char: Character to use for border

        Example:
            >>> formatter = OutputFormatter()
            >>> formatter.print_header("GRADING RESULTS")
            ============================================================
            GRADING RESULTS
            ============================================================
        """
        width = width or self.default_width
        print(char * width)
        print(title)
        print(char * width)

    def print_separator(self, width: Optional[int] = None, char: str = "─") -> None:
        """
        Print a separator line.

        Args:
            width: Width of the separator (uses default if None)
            char: Character to use
        """
        width = width or self.default_width
        print(f"  {char * (width - 2)}")

    def print_section(self, title: str, width: Optional[int] = None) -> None:
        """
        Print a section header.

        Args:
            title: Section title
            width: Total width (uses default if None)

        Example:
            >>> formatter = OutputFormatter()
            >>> formatter.print_section("COMPONENT BREAKDOWN")
        """
        width = width or self.default_width
        print("\n" + "=" * width)
        print(title)
        print("=" * width)

    def print_component_breakdown(self,
                                  grading: Dict[str, Any],
                                  component_labels: Dict[str, str],
                                  max_score: int = 5,
                                  component_types: Optional[Dict[str, str]] = None,
                                  width: Optional[int] = None) -> None:
        """
        Print component scores breakdown.

        Args:
            grading: Grading result dictionary
            component_labels: Dictionary mapping component keys to display labels
            max_score: Maximum score per component (default 5)
            component_types: Optional dictionary mapping component keys to types (STRICT/VIBE)
            width: Display width (uses default if None)

        Example:
            >>> formatter = OutputFormatter()
            >>> formatter.print_component_breakdown(
            ...     grading,
            ...     {"component_1_score": "Introduction with reference"},
            ...     max_score=5,
            ...     component_types={"component_1_score": "VIBE"}
            ... )
            COMPONENT BREAKDOWN:
              Introduction with reference [VIBE]: 5/5
                → Great explanation provided
        """
        width = width or self.default_width
        print("\nCOMPONENT BREAKDOWN:")

        for key, label in component_labels.items():
            score = grading.get(key, 'N/A')

            # Get component type if provided
            comp_type = ""
            if component_types and key in component_types:
                comp_type = f" [{component_types[key]}]"

            print(f"  {label}{comp_type}: {score}/{max_score}")

            # Print explanation if present
            explanation_key = key.replace('_score', '_explanation')
            if explanation_key in grading and grading[explanation_key]:
                print(f"    → {grading[explanation_key]}")

        self.print_separator(width)

    def print_check_results(self,
                            grading: Dict[str, Any],
                            check_configs: List[Dict[str, Any]],
                            width: Optional[int] = None) -> None:
        """
        Print automatic check results (SD removal, extra statistics, etc.).

        Args:
            grading: Grading result dictionary
            check_configs: List of check configurations, each with:
                - check_key: Key in grading dict for check results
                - title: Display title
                - pass_key: Key indicating if check passed
                - pass_message: Message when check passes
                - fail_message: Message when check fails
                - evidence_key: Optional key for evidence
            width: Display width (uses default if None)

        Example:
            >>> formatter = OutputFormatter()
            >>> formatter.print_check_results(grading, [{
            ...     "check_key": "sd_check",
            ...     "title": "SD REMOVAL CHECK",
            ...     "pass_key": "sd_found",
            ...     "pass_message": "SD NOT FOUND - Properly Removed",
            ...     "fail_message": "SD FOUND - Not Removed",
            ...     "evidence_key": "evidence"
            ... }])
        """
        width = width or self.default_width

        for config in check_configs:
            check_result = grading.get(config['check_key'])
            if not check_result:
                continue

            print(f"\n{config['title']}:")

            # Determine pass/fail
            check_passed = not check_result.get(config['pass_key'], False)

            if check_passed:
                print(f"  ✅ {config['pass_message']}")
            else:
                print(f"  ❌ {config['fail_message']}")

            # Print evidence if available
            if 'evidence_key' in config and config['evidence_key'] in check_result:
                evidence = check_result[config['evidence_key']]
                print(f"  Evidence: {evidence}")

            # Print penalty if applicable
            if 'penalty' in check_result and check_result['penalty'] > 0:
                print(f"  Penalty: -{check_result['penalty']} point(s)")

            self.print_separator(width)

    def print_score_summary(self, grading: Dict[str, Any], width: Optional[int] = None) -> None:
        """
        Print total score summary.

        Args:
            grading: Grading result dictionary
            width: Display width (uses default if None)
        """
        width = width or self.default_width
        total = grading.get('total_points', 'N/A')
        max_points = grading.get('max_points', 'N/A')
        percentage = grading.get('percentage', 'N/A')

        print(f"\nTOTAL SCORE: {total}/{max_points}")
        print(f"PERCENTAGE: {percentage}%")

    def print_feedback(self, grading: Dict[str, Any], width: Optional[int] = None) -> None:
        """
        Print feedback section.

        Args:
            grading: Grading result dictionary
            width: Display width (uses default if None)
        """
        width = width or self.default_width
        self.print_section("FEEDBACK", width)
        feedback = grading.get('feedback', 'No feedback available')
        print(feedback)

    def print_vibe(self, grading: Dict[str, Any], width: Optional[int] = None) -> None:
        """
        Print vibe/overall impression section.

        Args:
            grading: Grading result dictionary
            width: Display width (uses default if None)
        """
        width = width or self.default_width
        self.print_section("THE VIBE", width)
        vibe = grading.get('vibe', 'N/A')
        print(vibe)

    def print_error(self, grading: Dict[str, Any], width: Optional[int] = None) -> None:
        """
        Print error information if grading failed.

        Args:
            grading: Grading result dictionary
            width: Display width (uses default if None)
        """
        width = width or self.default_width

        if 'error' not in grading:
            return

        self.print_section("ERROR", width)
        print(grading.get('error'))

        if 'error_message' in grading:
            print(f"\nDetails: {grading['error_message']}")

        if 'raw_response' in grading:
            print("\nRaw Response (first 500 chars):")
            print(grading['raw_response'][:500])

    def print_grading_results(self,
                              grading: Dict[str, Any],
                              question_name: str,
                              question_description: str,
                              component_labels: Dict[str, str],
                              max_score: int = 5,
                              component_types: Optional[Dict[str, str]] = None,
                              check_configs: Optional[List[Dict[str, Any]]] = None,
                              width: Optional[int] = None,
                              mode: str = "HYBRID") -> None:
        """
        Print complete grading results in a standardized format.

        This is the main method that combines all formatting utilities.

        Args:
            grading: Grading result dictionary
            question_name: Question identifier (e.g., "QUESTION 1_2")
            question_description: Brief description
            component_labels: Dictionary of component labels
            max_score: Maximum score per component (default 5)
            component_types: Optional dictionary of component types (STRICT/VIBE)
            check_configs: Optional list of check configurations
            width: Display width (uses default if None)
            mode: Grading mode (HYBRID, STRICT, VIBE)

        Example:
            >>> formatter = OutputFormatter()
            >>> formatter.print_grading_results(
            ...     grading=result,
            ...     question_name="QUESTION 1_2",
            ...     question_description="Mean Calculation with JASP",
            ...     component_labels={
            ...         "component_1_score": "Component 1 (Introduction + Reference)",
            ...         "component_2_score": "Component 2 (APA Numbering + Naming)"
            ...     },
            ...     max_score=5,
            ...     component_types={
            ...         "component_1_score": "VIBE",
            ...         "component_2_score": "STRICT"
            ...     }
            ... )
        """
        width = width or self.default_width

        self.print_header(f"GRADING RESULTS - {question_name} ({mode} MODE)", width)
        print(question_description)
        print("=" * width)

        # Print check results if provided
        if check_configs:
            self.print_check_results(grading, check_configs, width)

        # Print component breakdown
        if component_labels:
            self.print_component_breakdown(grading, component_labels, max_score, component_types, width)

        # Print score summary
        self.print_score_summary(grading, width)

        # Print feedback
        self.print_feedback(grading, width)

        # Print vibe
        self.print_vibe(grading, width)

        # Print error if present
        self.print_error(grading, width)

    def format_grading_report(self,
                              grading: Dict[str, Any],
                              student_id: str,
                              question_name: str,
                              include_timestamp: bool = True) -> str:
        """
        Format grading results as a text report.

        Useful for saving results to files or sending via email.

        Args:
            grading: Grading result dictionary
            student_id: Student identifier
            question_name: Question identifier
            include_timestamp: Whether to include timestamp

        Returns:
            Formatted report as string

        Example:
            >>> formatter = OutputFormatter()
            >>> report = formatter.format_grading_report(result, "student_123", "Q1_2")
            >>> with open("grades.txt", "w") as f:
            ...     f.write(report)
        """
        lines = []
        lines.append("=" * 60)
        lines.append(f"GRADING REPORT - {question_name}")
        lines.append(f"Student ID: {student_id}")

        if include_timestamp:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            lines.append(f"Graded on: {timestamp}")

        lines.append("=" * 60)
        lines.append("")

        # Score summary
        lines.append(f"Total Score: {grading.get('total_points', 'N/A')}/{grading.get('max_points', 'N/A')}")
        lines.append(f"Percentage: {grading.get('percentage', 'N/A')}%")
        lines.append("")

        # Feedback
        lines.append("FEEDBACK:")
        lines.append(grading.get('feedback', 'No feedback available'))
        lines.append("")

        # Vibe
        lines.append("OVERALL IMPRESSION:")
        lines.append(grading.get('vibe', 'N/A'))
        lines.append("")

        lines.append("=" * 60)

        return "\n".join(lines)

    def print_batch_summary(self,
                            results: List[Dict[str, Any]],
                            width: Optional[int] = None) -> None:
        """
        Print summary for batch grading results.

        Args:
            results: List of grading result dictionaries
            width: Display width (uses default if None)

        Example:
            >>> formatter = OutputFormatter()
            >>> formatter.print_batch_summary([result1, result2, result3])
            BATCH GRADING SUMMARY
            ============================================================
            Total Students: 3
            Average Score: 85.3%
            Highest Score: 95.0%
            Lowest Score: 75.0%
        """
        width = width or self.default_width

        self.print_header("BATCH GRADING SUMMARY", width)

        if not results:
            print("No results to display")
            return

        total_students = len(results)
        percentages = [r.get('percentage', 0) for r in results if 'percentage' in r]

        if percentages:
            avg_score = sum(percentages) / len(percentages)
            max_score = max(percentages)
            min_score = min(percentages)

            print(f"Total Students: {total_students}")
            print(f"Average Score: {avg_score:.1f}%")
            print(f"Highest Score: {max_score}%")
            print(f"Lowest Score: {min_score}%")
        else:
            print(f"Total Students: {total_students}")
            print("No valid scores found")

        print("=" * width)


# Backward compatibility wrapper functions
def print_grading_results(grading: Dict[str, Any],
                          question_name: str,
                          question_description: str,
                          component_labels: Dict[str, str],
                          max_score: int = 5,
                          component_types: Optional[Dict[str, str]] = None,
                          check_configs: Optional[List[Dict[str, Any]]] = None,
                          width: int = 60,
                          mode: str = "HYBRID") -> None:
    """
    Backward compatibility wrapper for print_grading_results.

    Creates an OutputFormatter instance and calls the method.
    """
    formatter = OutputFormatter(default_width=width)
    formatter.print_grading_results(
        grading=grading,
        question_name=question_name,
        question_description=question_description,
        component_labels=component_labels,
        max_score=max_score,
        component_types=component_types,
        check_configs=check_configs,
        width=width,
        mode=mode
    )


# Example usage and testing
if __name__ == "__main__":
    # Test with sample grading result
    sample_grading = {
        "component_1_score": 5,
        "component_1_explanation": "",
        "component_2_score": 4,
        "component_2_explanation": "Minor formatting issue with fraction placement",
        "component_3_score": 5,
        "component_3_explanation": "",
        "component_4_score": 5,
        "component_4_explanation": "",
        "total_points": 19,
        "max_points": 20,
        "percentage": 95.0,
        "feedback": "Excellent work! Clear explanations and proper formatting.",
        "vibe": "Student demonstrates strong understanding of statistical concepts",
        "sd_check": {
            "sd_found": False,
            "evidence": "No SD found - properly removed"
        }
    }

    print("Testing output_formatter.py (Class-based)...")
    print()

    # Create formatter instance
    formatter = OutputFormatter()

    formatter.print_grading_results(
        grading=sample_grading,
        question_name="TEST QUESTION",
        question_description="This is a test",
        component_labels={
            "component_1_score": "Component 1 (Accent - x̄)",
            "component_2_score": "Component 2 (Fraction - division)",
            "component_3_score": "Component 3 (Script - Σ, subscripts)",
            "component_4_score": "Component 4 (Radical - √)"
        },
        max_score=5,
        component_types={
            "component_1_score": "STRICT",
            "component_2_score": "STRICT",
            "component_3_score": "STRICT",
            "component_4_score": "STRICT"
        },
        check_configs=[{
            "check_key": "sd_check",
            "title": "SD REMOVAL CHECK",
            "pass_key": "sd_found",
            "pass_message": "SD NOT FOUND - Properly Removed",
            "fail_message": "SD FOUND - Not Removed",
            "evidence_key": "evidence"
        }]
    )

    print("\n\nTesting report formatting...")
    report = formatter.format_grading_report(sample_grading, "student_123", "Q1_1")
    print(report)


# ============================================================================
# STANDALONE TESTING
# ============================================================================

async def main():
    """Test the evaluator with the sample IRB application."""
    print("Participant Protection Evaluator - Test Mode")
    print("=" * 70)

    # Sample document (you can replace this with file reading)
    sample_document = """
    **Application Number:** 2025081300000757

    **3.Purpose:** The purpose of my study is to explore the religious
    beliefs of the character Manas from the perspective of the Manas
    tellers, and through this, to understand the religious values of Kyrgyz
    people in general.

    **5.Target Participants**
    Total number of participants: 8
    Females: 2
    Males: 6
    Age Group: Adults (18 years and over)

    **6. Subject selection criteria**
    I will interview six to eight contemporary storytellers of the epic
    "Manas", who live in Bishkek and will use purposeful sampling to
    recruit the experts on the epic.

    **8. Procedures**
    I will use the Kyrgyz language to interview the participants of my study
    and collect data. Before each interview, I will obtain written informed
    consent from the interviewers. I will use educational institutions or
    academy settings for interviews, or any locations convenient for both
    the interviewer and me (workplaces of the manas tellers).

    **9. Risks**
    Participation in my research may involve minimal risks, as questions on
    my topic may in some way relate to the personal religious beliefs of
    respondents. However, this study is not focused on specific individuals,
    but rather on the hero of folklore history. Participants can withdraw
    from the study at any point without penalty.

    **11. Confidentiality**
    In order to protect the confidentiality and privacy of all participants
    in my research, I will refer to them by a unique identifier, such as
    "storyteller 1", "storyteller 2", and so on. The details of their
    identity will not be included in my research. The personal
    information collected from the participants will be kept on my personal
    computer, and all audio recordings will be stored at my own desk at home.

    **12. Consent/Assent Process**
    At the first stage, I will contact potential participants via email or
    phone to explain my research project. An Informed Consent Form provides
    detailed information about the purpose of my research, the terms of
    participation, the confidentiality of participants' data, potential
    risks and benefits, and the option to consent or decline.
    """

    api = APIHandler(provider="groq", temperature=0.2, max_tokens=4000)
    evaluator = ParticipantProtectionEvaluator(api)

    print("\n📋 Evaluating IRB Application...")
    print("=" * 70)

    # Run evaluation
    result = await evaluator.evaluate(sample_document)

    # Print results
    print_evaluation_results(result)


if __name__ == "__main__":
    asyncio.run(main())