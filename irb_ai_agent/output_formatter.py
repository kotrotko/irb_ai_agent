"""
Output formatter for IRB evaluation results.
Provides clean, professional formatting for evaluation reports.
"""

import textwrap
from typing import Dict, Any, List, Optional
from datetime import datetime


class OutputFormatter:
    """
    Handles formatting and display of IRB evaluation results.

    Provides methods for printing headers, sections, criteria breakdowns,
    and complete evaluation reports in a consistent format.
    """

    def __init__(self, default_width: int = 70):
        """
        Initialize the OutputFormatter.

        Args:
            default_width: Default width for formatted output
        """
        self.default_width = default_width

        # Mapping of criteria numbers to names
        self.criteria_names = {
            1: "Privacy Protection",
            2: "Dignity Protection",
            3: "Comfort Protection",
            4: "Protection via Adequate Facilities",
            5: "Protection via Adequate Procedures",
            6: "Protection via Professional Attention",
            7: "Risks Minimized & Reasonable",
            8: "Risks vs. Benefits Balance",
            9: "Voluntary Participation",
            10: "Right to Withdraw",
            11: "Information Provided Appropriately",
            12: "Information Provided Before Data Collection",
            13: "Right to Withdraw Data",
            14: "How to Voice Concerns",
            15: "Non-discriminatory Recruitment"
        }

    def print_header(self, title: str, width: Optional[int] = None, char: str = "=") -> None:
        """Print a formatted header."""
        width = width or self.default_width
        print(char * width)
        print(title)
        print(char * width)

    def print_separator(self, width: Optional[int] = None, char: str = "─") -> None:
        """Print a separator line."""
        width = width or self.default_width
        print(f"  {char * (width - 2)}")

    def print_section(self, title: str, width: Optional[int] = None) -> None:
        """Print a section header."""
        width = width or self.default_width
        print("\n" + "=" * width)
        print(title)
        print("=" * width)

    def format_rating(self, rating: str) -> str:
        """Format rating with visual indicator."""
        if rating == "Yes":
            return "✓ YES"
        elif rating == "Partial":
            return "⚠ PARTIAL"
        elif rating == "No":
            return "✗ NO"
        else:
            return "○ N/A"

    def print_criteria_breakdown(self, result: Dict[str, Any], width: Optional[int] = None) -> None:
        """
        Print criteria assessment breakdown.

        Args:
            result: Evaluation result dictionary
            width: Display width (uses default if None)
        """
        width = width or self.default_width

        if 'criteria_results' not in result:
            return

        print("\nCRITERIA ASSESSMENT:")
        self.print_separator(width)

        for criterion_num in sorted(result['criteria_results'].keys(), key=lambda x: int(x)):
            rating = result['criteria_results'][criterion_num]
            name = self.criteria_names.get(int(criterion_num), f"Criterion {criterion_num}")

            # Format rating with visual indicator
            status = self.format_rating(rating)

            print(f"\n{criterion_num}. {name}: {status}")

            # Print justification if available
            if 'justifications' in result and str(criterion_num) in result['justifications']:
                justification = result['justifications'][str(criterion_num)]
                wrapped = textwrap.fill(
                    justification,
                    width=width - 6,
                    initial_indent="   → ",
                    subsequent_indent="     "
                )
                print(wrapped)

    def print_flags_section(self, flags: List[str], width: Optional[int] = None) -> None:
        """Print flags/concerns section."""
        if not flags:
            return

        width = width or self.default_width
        self.print_section("⚠ FLAGS / CONCERNS", width)

        for i, flag in enumerate(flags, 1):
            wrapped = textwrap.fill(
                flag,
                width=width - 4,
                initial_indent=f"{i}. ",
                subsequent_indent="   "
            )
            print(wrapped)

    def print_recommendations_section(self, recommendations: List[str], width: Optional[int] = None) -> None:
        """Print recommendations section."""
        if not recommendations:
            return

        width = width or self.default_width
        self.print_section("💡 RECOMMENDATIONS", width)

        for i, rec in enumerate(recommendations, 1):
            wrapped = textwrap.fill(
                rec,
                width=width - 4,
                initial_indent=f"{i}. ",
                subsequent_indent="   "
            )
            print(wrapped)

    def print_strengths_section(self, strengths: List[str], width: Optional[int] = None) -> None:
        """Print strengths section."""
        if not strengths:
            return

        width = width or self.default_width
        self.print_section("✓ STRENGTHS", width)

        for i, strength in enumerate(strengths, 1):
            wrapped = textwrap.fill(
                strength,
                width=width - 4,
                initial_indent=f"{i}. ",
                subsequent_indent="   "
            )
            print(wrapped)

    def print_missing_info_section(self, missing: List[str], width: Optional[int] = None) -> None:
        """Print missing information section."""
        if not missing:
            return

        width = width or self.default_width
        self.print_section("❓ MISSING INFORMATION", width)

        for i, item in enumerate(missing, 1):
            wrapped = textwrap.fill(
                item,
                width=width - 4,
                initial_indent=f"{i}. ",
                subsequent_indent="   "
            )
            print(wrapped)

    def print_confidence(self, confidence: float, width: Optional[int] = None) -> None:
        """Print confidence level."""
        width = width or self.default_width
        confidence_pct = confidence * 100
        print(f"\n" + "=" * width)
        print(f"Confidence Level: {confidence_pct:.0f}%")
        print("=" * width)

    def print_error_section(self, result: Dict[str, Any], width: Optional[int] = None) -> None:
        """Print error section."""
        if 'error' not in result:
            return

        width = width or self.default_width
        self.print_section("❌ ERROR", width)
        print(result.get('error'))

        if 'error_message' in result:
            print(f"\nDetails: {result['error_message']}")

        if 'raw_response' in result and result['raw_response']:
            print("\nRaw Response (first 500 chars):")
            print(result['raw_response'][:500])

    def print_evaluation_results(self, result: Dict[str, Any], width: Optional[int] = None) -> None:
        """
        Print complete evaluation results in a standardized format.

        This is the main method that combines all formatting utilities.

        Args:
            result: Evaluation result dictionary
            width: Display width (uses default if None)
        """
        width = width or self.default_width

        # Print header
        evaluator_name = result.get('evaluator_name', 'Unknown Evaluator')
        self.print_header(f"EVALUATION RESULTS - {evaluator_name}", width)

        # Print criteria breakdown
        self.print_criteria_breakdown(result, width)

        # Print flags
        if result.get('flags'):
            self.print_flags_section(result['flags'], width)

        # Print recommendations
        if result.get('recommendations'):
            self.print_recommendations_section(result['recommendations'], width)

        # Print strengths
        if result.get('strengths'):
            self.print_strengths_section(result['strengths'], width)

        # Print missing information
        if result.get('missing_information'):
            self.print_missing_info_section(result['missing_information'], width)

        # Print confidence
        if 'confidence' in result:
            self.print_confidence(result['confidence'], width)

        # Print error if present
        self.print_error_section(result, width)

    def print_brief_evaluation_results(self, result: Dict[str, Any], width: Optional[int] = None) -> None:
        """
        Print brief evaluation results showing only problematic criteria.

        Shows only criteria rated as "No" or "N/A".

        Args:
            result: Evaluation result dictionary
            width: Display width (uses default if None)
        """
        width = width or self.default_width

        # Print header
        evaluator_name = result.get('evaluator_name', 'Unknown Evaluator')
        self.print_header(f"BRIEF EVALUATION - {evaluator_name}", width)

        # Filter criteria to show only No and N/A
        if 'criteria_results' in result:
            problematic = {k: v for k, v in result['criteria_results'].items()
                           if v in ['No', 'N/A']}

            if problematic:
                print("\nPROBLEMATIC CRITERIA:")
                self.print_separator(width)

                for criterion_num in sorted(problematic.keys(), key=lambda x: int(x)):
                    rating = problematic[criterion_num]
                    name = self.criteria_names.get(int(criterion_num), f"Criterion {criterion_num}")

                    # Format rating
                    status = self.format_rating(rating)

                    print(f"\n{criterion_num}. {name}: {status}")

                    # Print justification
                    if 'justifications' in result and str(criterion_num) in result['justifications']:
                        justification = result['justifications'][str(criterion_num)]
                        wrapped = textwrap.fill(
                            justification,
                            width=width - 6,
                            initial_indent="   → ",
                            subsequent_indent="     "
                        )
                        print(wrapped)
            else:
                print("\n✓ All criteria adequately addressed!")

        # Print flags
        if result.get('flags'):
            self.print_flags_section(result['flags'], width)

        # Print recommendations
        if result.get('recommendations'):
            self.print_recommendations_section(result['recommendations'], width)

    def generate_summary(self, result: Dict[str, Any]) -> str:
        """
        Generate a brief summary of evaluation results.

        Args:
            result: Evaluation result dictionary

        Returns:
            Summary string
        """
        if 'criteria_results' not in result:
            return "No evaluation results available"

        total = len(result['criteria_results'])
        yes_count = sum(1 for v in result['criteria_results'].values() if v == "Yes")
        partial_count = sum(1 for v in result['criteria_results'].values() if v == "Partial")
        no_count = sum(1 for v in result['criteria_results'].values() if v == "No")

        summary = f"{result.get('evaluator_name', 'Evaluator')}: "
        summary += f"{yes_count}/{total} Yes, {partial_count} Partial, {no_count} No"

        return summary

    def format_evaluation_report(self,
                                 result: Dict[str, Any],
                                 application_id: str,
                                 include_timestamp: bool = True) -> str:
        """
        Format evaluation results as a text report.

        Useful for saving results to files or sending via email.

        Args:
            result: Evaluation result dictionary
            application_id: IRB application identifier
            include_timestamp: Whether to include timestamp

        Returns:
            Formatted report as string
        """
        lines = []
        lines.append("=" * self.default_width)
        lines.append(f"IRB EVALUATION REPORT")
        lines.append(f"Application ID: {application_id}")
        lines.append(f"Evaluator: {result.get('evaluator_name', 'Unknown')}")

        if include_timestamp:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            lines.append(f"Evaluated on: {timestamp}")

        lines.append("=" * self.default_width)
        lines.append("")

        # Summary
        summary = self.generate_summary(result)
        lines.append("SUMMARY:")
        lines.append(summary)
        lines.append("")

        # Criteria details
        if 'criteria_results' in result:
            lines.append("CRITERIA ASSESSMENT:")
            for criterion_num in sorted(result['criteria_results'].keys(), key=lambda x: int(x)):
                rating = result['criteria_results'][criterion_num]
                name = self.criteria_names.get(int(criterion_num), f"Criterion {criterion_num}")
                lines.append(f"{criterion_num}. {name}: {rating}")

                if 'justifications' in result and str(criterion_num) in result['justifications']:
                    justification = result['justifications'][str(criterion_num)]
                    lines.append(f"   {justification}")
            lines.append("")

        # Flags
        if result.get('flags'):
            lines.append("FLAGS:")
            for flag in result['flags']:
                lines.append(f"  - {flag}")
            lines.append("")

        # Recommendations
        if result.get('recommendations'):
            lines.append("RECOMMENDATIONS:")
            for rec in result['recommendations']:
                lines.append(f"  - {rec}")
            lines.append("")

        lines.append("=" * self.default_width)

        return "\n".join(lines)

    def print_batch_summary(self, results: List[Dict[str, Any]], width: Optional[int] = None) -> None:
        """
        Print summary for batch evaluation results.

        Args:
            results: List of evaluation result dictionaries
            width: Display width (uses default if None)
        """
        width = width or self.default_width

        self.print_header("BATCH EVALUATION SUMMARY", width)

        if not results:
            print("No results to display")
            return

        total_applications = len(results)

        # Calculate overall statistics
        all_yes = sum(
            sum(1 for v in r.get('criteria_results', {}).values() if v == "Yes")
            for r in results
        )
        all_partial = sum(
            sum(1 for v in r.get('criteria_results', {}).values() if v == "Partial")
            for r in results
        )
        all_no = sum(
            sum(1 for v in r.get('criteria_results', {}).values() if v == "No")
            for r in results
        )

        print(f"Total Applications Evaluated: {total_applications}")
        print(f"Total 'Yes' Ratings: {all_yes}")
        print(f"Total 'Partial' Ratings: {all_partial}")
        print(f"Total 'No' Ratings: {all_no}")

        print("=" * width)


# Backward compatibility wrapper function
def print_evaluation_results(result: Dict[str, Any], width: int = 70) -> None:
    """
    Backward compatibility wrapper for print_evaluation_results.

    Creates an OutputFormatter instance and calls the method.
    """
    formatter = OutputFormatter(default_width=width)
    formatter.print_evaluation_results(result, width)