"""Service for extracting code from transcriptions."""


class CodeExtractionService:
    """Extract code snippets from transcription text."""

    @staticmethod
    def extract_code_blocks(transcription: str) -> str:
        """
        Extract code blocks from transcription.

        This is a simple heuristic-based approach that looks for:
        - Common code keywords
        - Indentation patterns
        - Special characters used in programming

        Args:
            transcription: Transcription text

        Returns:
            Extracted code as string
        """
        # Split into sentences
        sentences = transcription.split('. ')
        
        code_indicators = [
            'function', 'class', 'def ', 'import ', 'from ',
            'const ', 'let ', 'var ', 'return', 'if ', 'else',
            'for ', 'while ', 'print', 'console', '{', '}',
            'public ', 'private ', 'async ', 'await'
        ]
        
        code_lines = []
        for sentence in sentences:
            # Check if sentence contains code indicators
            if any(indicator in sentence.lower() for indicator in code_indicators):
                code_lines.append(sentence)
        
        return '\n'.join(code_lines)

    @staticmethod
    def detect_programming_language(code: str) -> str:
        """
        Detect programming language from code snippet.

        Args:
            code: Code snippet

        Returns:
            Detected language name
        """
        code_lower = code.lower()
        
        # Language patterns
        if 'def ' in code_lower and 'import ' in code_lower:
            return 'python'
        elif ('function' in code_lower or 'const ' in code_lower or 
              'let ' in code_lower or '=>' in code):
            return 'javascript'
        elif 'public class' in code_lower or 'public static void' in code_lower:
            return 'java'
        elif '#include' in code_lower or 'int main' in code_lower:
            return 'c++'
        elif 'func ' in code_lower and 'package ' in code_lower:
            return 'go'
        else:
            return 'text'

    @staticmethod
    def format_code_for_markdown(code: str, language: str = None) -> str:
        """
        Format code for markdown with language tag.

        Args:
            code: Code snippet
            language: Programming language (auto-detect if None)

        Returns:
            Formatted markdown code block
        """
        if language is None:
            language = CodeExtractionService.detect_programming_language(code)
        
        return f"```{language}\n{code}\n```"

    @staticmethod
    def extract_and_format_code(transcription: str) -> str:
        """
        Extract code from transcription and format for markdown.

        Args:
            transcription: Transcription text

        Returns:
            Formatted code blocks in markdown
        """
        code = CodeExtractionService.extract_code_blocks(transcription)
        
        if not code.strip():
            return "# No code detected in transcription\n\n" \
                   "The transcription may not contain clear code examples."
        
        language = CodeExtractionService.detect_programming_language(code)
        return CodeExtractionService.format_code_for_markdown(code, language)

