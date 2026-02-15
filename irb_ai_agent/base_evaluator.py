"""
Base evaluator class for IRB application evaluation.

This module provides the BaseEvaluator class that contains common functionality
shared across all IRB criteria evaluators including API communication,
result validation, and structured evaluation workflows.
"""

import json
import re
from typing import Dict, Any, List, Optional
from abc import ABC, abstractmethod
# from api_handler import APIHandler
from .api_handler import APIHandler

class BaseEvaluator(ABC):
    """
    Abstract base class for all IRB criteria evaluators.

    Provides common functionality for:
    - API initialization and calls
    - JSON response parsing
    - Result validation
    - Standardized evaluation structure

    Each concrete evaluator must implement the evaluate() method
    to assess specific IRB criteria.

    Attributes:
        api_handler (APIHandler): API handler instance for LLM calls
        criteria_numbers (List[int]): IRB checklist criteria this evaluator assesses
        evaluator_name (str): Name of the evaluator for logging/reporting
    """

    def __init__(self,
                 model: str = "llama-3.3-70b-versatile",
                 temperature: float = 0.2,
                 max_tokens: int = 4000):
        """
        Initialize the base evaluator.

        Args:
            model: Groq model name to use
            temperature: Temperature for API calls (0.0-1.0)
            max_tokens: Maximum tokens for response

        Raises:
            ValueError: If GROQ_API_KEY environment variable is not set
        """
        # from api_handler import APIHandler
        from .api_handler import APIHandler

        # Use APIHandler for all API communication
        self.api_handler = APIHandler(
            provider="groq",
            model=model,
            temperature=temperature,
            max_tokens=max_tokens
        )

        # Store settings for reference
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens

        # These will be set by subclasses
        self.criteria_numbers = []
        self.evaluator_name = "Base Evaluator"


    @abstractmethod
    async def evaluate(self, document: str) -> Dict[str, Any]:
        """
        Evaluate the IRB application document.

        This method MUST be implemented by all concrete evaluators.

        Args:
            document: Full text of the IRB application

        Returns:
            Dictionary containing:
            {
                'evaluator_name': str,
                'criteria_results': {
                    criterion_num: 'Yes'|'No'|'Partial'|'N/A',
                    ...
                },
                'justifications': {
                    criterion_num: 'Detailed explanation...',
                    ...
                },
                'flags': ['Issue 1', 'Issue 2', ...],  # Problems found
                'recommendations': ['Suggestion 1', ...],  # How to fix
                'confidence': float,  # 0.0-1.0
                'missing_information': ['What's missing...'],
                'strengths': ['What's good...']
            }

        Raises:
            NotImplementedError: If not implemented by subclass
        """
        raise NotImplementedError("Subclasses must implement evaluate()")

    def call_api(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Make an API call to the LLM.

        Args:
            prompt: The evaluation prompt
            system_prompt: Optional system instructions

        Returns:
            Raw response text from the API

        Raises:
            Exception: If API call fails
        """
        try:
            return self.api_handler.chat_completion(
                prompt=prompt,
                system_prompt=system_prompt
            )
        except Exception as e:
            raise Exception(f"API call failed in {self.evaluator_name}: {str(e)}")

    def parse_json_response(self, response_text: str) -> Dict[str, Any]:
        """
        Parse JSON from API response, handling markdown code blocks.

        Args:
            response_text: Raw response text from API

        Returns:
            Parsed JSON as dictionary

        Raises:
            json.JSONDecodeError: If JSON parsing fails
        """
        # Try to extract JSON from markdown code blocks
        json_match = re.search(r'```json\s*(.*?)\s*```', response_text, re.DOTALL)
        if json_match:
            json_str = json_match.group(1)
        else:
            # Try to find JSON object in the response
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
            else:
                json_str = response_text

        return json.loads(json_str)

    def validate_result(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate evaluation result has required structure.

        Args:
            result: Evaluation result dictionary

        Returns:
            Validated (and possibly corrected) result dictionary
        """
        # Ensure required keys exist
        required_keys = ['criteria_results', 'justifications', 'flags']
        for key in required_keys:
            if key not in result:
                result[key] = {}

        # Ensure all criteria this evaluator handles are present
        for criterion_num in self.criteria_numbers:
            # Convert to string to match JSON keys
            criterion_key = str(criterion_num)
            if criterion_key not in result['criteria_results']:
                result['criteria_results'][criterion_key] = 'N/A'
                result['justifications'][criterion_key] = 'Not evaluated'

        # Validate criteria results are valid values
        valid_values = ['Yes', 'No', 'Partial', 'N/A']
        for criterion, value in result['criteria_results'].items():
            if value not in valid_values:
                print(f"⚠️  Invalid value '{value}' for criterion {criterion}. Defaulting to 'N/A'")
                result['criteria_results'][criterion] = 'N/A'

        # Add metadata
        result['evaluator_name'] = self.evaluator_name
        result.setdefault('confidence', 0.8)  # Default confidence
        result.setdefault('recommendations', [])
        result.setdefault('missing_information', [])
        result.setdefault('strengths', [])

        return result

    def extract_section(self, document: str, section_marker: str) -> Optional[str]:
        """
        Extract a specific section from the IRB document.

        Useful for focusing analysis on particular sections, though evaluators
        should still search the entire document for scattered information.

        Args:
            document: Full IRB application text
            section_marker: Section identifier (e.g., "9. Risks", "11. Confidentiality")

        Returns:
            Extracted section text or None if not found
        """
        # Look for section headers like "9. Risks" or "**9. Risks**"
        pattern = rf'\*?\*?{re.escape(section_marker)}\*?\*?\s*[:\.]?\s*(.*?)(?=\n\*?\*?\d+\.|$)'
        match = re.search(pattern, document, re.DOTALL | re.IGNORECASE)

        if match:
            return match.group(1).strip()
        return None

    def evaluate_with_prompt(self,
                             document: str,
                             evaluation_prompt: str,
                             system_prompt: Optional[str] = None) -> Dict[str, Any]:
        """
        Standard evaluation workflow: API call -> parse -> validate.

        This is a helper method that concrete evaluators can use.

        Args:
            document: Full IRB application text
            evaluation_prompt: Prompt for the LLM to evaluate
            system_prompt: Optional system instructions

        Returns:
            Validated evaluation result dictionary
        """
        try:
            # Call API
            response_text = self.call_api(evaluation_prompt, system_prompt)

            # Parse JSON
            result = self.parse_json_response(response_text)

            # Validate structure
            result = self.validate_result(result)

            return result

        except json.JSONDecodeError as e:
            return {
                "evaluator_name": self.evaluator_name,
                "error": "Could not parse evaluation result",
                "raw_response": response_text if 'response_text' in locals() else None,
                "parse_error": str(e),
                "criteria_results": {num: 'N/A' for num in self.criteria_numbers},
                "justifications": {num: 'Parsing error occurred' for num in self.criteria_numbers},
                "flags": ["JSON parsing failed"]
            }
        except Exception as e:
            return {
                "evaluator_name": self.evaluator_name,
                "error": "Evaluation failed",
                "error_message": str(e),
                "criteria_results": {num: 'N/A' for num in self.criteria_numbers},
                "justifications": {num: 'Evaluation error occurred' for num in self.criteria_numbers},
                "flags": [f"Evaluation error: {str(e)}"]
            }

    def find_keywords(self, document: str, keywords: List[str]) -> Dict[str, bool]:
        """
        Search for important keywords in the document.

        Useful for quick checks before detailed evaluation.

        Args:
            document: Full IRB application text
            keywords: List of keywords to search for

        Returns:
            Dictionary mapping each keyword to whether it was found
        """
        document_lower = document.lower()
        return {
            keyword: keyword.lower() in document_lower
            for keyword in keywords
        }

    def check_completeness(self, document: str, required_sections: List[str]) -> List[str]:
        """
        Check if required sections are present in the document.

        Args:
            document: Full IRB application text
            required_sections: List of section markers to look for

        Returns:
            List of missing section names
        """
        missing = []
        for section in required_sections:
            if not self.extract_section(document, section):
                missing.append(section)
        return missing