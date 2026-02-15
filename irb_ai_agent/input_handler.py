"""
input_handler.py
Handles IRB application document input and file loading.
"""

import os
from pathlib import Path
from typing import Optional


class InputHandler:
    """Handles collecting and loading IRB application documents."""

    @staticmethod
    def collect_input(prompt_message: str = None, end_message: str = None) -> str:
        """
        Collect multi-line input from user.

        Args:
            prompt_message: Custom message to display before input
            end_message: Custom instruction for ending input

        Returns:
            Collected input as a string
        """
        if prompt_message:
            print(prompt_message)

        if end_message:
            print(end_message)
        else:
            print("(Press Enter twice when finished, or type 'END' on a new line)\n")

        # Green italic styling
        print('\033[92m\033[3m', end='')

        lines = []
        while True:
            line = input()
            if line.strip().upper() == 'END':
                break
            lines.append(line)
            # Check if last two lines are empty (double Enter)
            if len(lines) >= 2 and lines[-1] == '' and lines[-2] == '':
                lines = lines[:-2]  # Remove the two empty lines
                break

        # Reset styling
        print('\033[0m', end='')

        return '\n'.join(lines)

    @staticmethod
    def validate_input(input_text: str, min_length: int = 100) -> bool:
        """
        Validate that input meets minimum requirements.

        Args:
            input_text: The text to validate
            min_length: Minimum character length required (default 100 for IRB docs)

        Returns:
            True if valid, False otherwise
        """
        return bool(input_text.strip()) and len(input_text.strip()) >= min_length

    @staticmethod
    def load_from_file(file_path: str) -> Optional[str]:
        """
        Load IRB application document from a file.

        Supports .txt, .docx, and other text formats.

        Args:
            file_path: Path to the document file

        Returns:
            Document content as string, or None if file cannot be read
        """
        try:
            path = Path(file_path)

            if not path.exists():
                print(f"❌ Error: File not found: {file_path}")
                return None

            # Handle .txt files
            if path.suffix.lower() == '.txt':
                with open(path, 'r', encoding='utf-8') as f:
                    return f.read()

            # Handle .docx files (if python-docx is installed)
            elif path.suffix.lower() == '.docx':
                try:
                    import docx
                    doc = docx.Document(path)
                    full_text = []
                    for para in doc.paragraphs:
                        full_text.append(para.text)
                    return '\n'.join(full_text)
                except ImportError:
                    print("❌ Error: python-docx not installed. Install with: pip install python-docx")
                    return None

            # Try as plain text for other extensions
            else:
                with open(path, 'r', encoding='utf-8') as f:
                    return f.read()

        except Exception as e:
            print(f"❌ Error reading file: {str(e)}")
            return None

    def collect_and_validate_input(
            self,
            application_id: str = "IRB Application",
            min_length: int = 100
    ) -> str:
        """
        Collect and validate IRB application document with proper formatting.

        Args:
            application_id: Application identifier for display
            min_length: Minimum character length required

        Returns:
            Validated document text or empty string if invalid
        """
        print("=" * 70)
        print(f"IRB AI AGENT - DOCUMENT INPUT")
        print(f"Application: {application_id}")
        print("=" * 70)
        print(f"\nPlease paste the IRB application document below.")

        document = self.collect_input()

        if not self.validate_input(document, min_length):
            print(f"\n❌ Error: Document must be at least {min_length} characters. Exiting.")
            return ""

        return document

    def get_document(self,
                     file_path: Optional[str] = None,
                     application_id: str = "IRB Application") -> Optional[str]:
        """
        Get IRB document from file or user input.

        Args:
            file_path: Optional path to document file
            application_id: Application identifier

        Returns:
            Document text or None if unable to get valid input
        """
        # Try loading from file first if path provided
        if file_path:
            print(f"📄 Loading document from: {file_path}")
            document = self.load_from_file(file_path)
            if document:
                print(f"✓ Loaded {len(document)} characters")
                return document
            else:
                print("⚠ Failed to load from file. Falling back to manual input.")

        # Fall back to manual input
        document = self.collect_and_validate_input(application_id)

        if document:
            print(f"\n✓ Received {len(document)} characters")
            return document

        return None

    @staticmethod
    def prompt_for_file_path() -> Optional[str]:
        """
        Prompt user to enter a file path.

        Returns:
            File path string or None if user skips
        """
        print("\n" + "=" * 70)
        print("DOCUMENT INPUT OPTIONS")
        print("=" * 70)
        print("1. Load from file")
        print("2. Paste document manually")

        choice = input("\nEnter choice (1 or 2): ").strip()

        if choice == "1":
            file_path = input("Enter file path: ").strip()
            return file_path if file_path else None

        return None

    def interactive_document_input(self, application_id: str = "IRB Application") -> Optional[str]:
        """
        Interactive document input with file or manual paste options.

        Args:
            application_id: Application identifier

        Returns:
            Document text or None
        """
        file_path = self.prompt_for_file_path()
        return self.get_document(file_path, application_id)


# Example usage
if __name__ == "__main__":
    handler = InputHandler()

    # Test interactive input
    print("Testing InputHandler...")
    document = handler.interactive_document_input("Test Application 001")

    if document:
        print(f"\n✓ Successfully loaded document ({len(document)} characters)")
        print("\nFirst 200 characters:")
        print(document[:200])
    else:
        print("\n❌ Failed to get document")