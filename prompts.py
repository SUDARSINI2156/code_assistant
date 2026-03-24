# prompts.py - Code-specific prompt templates

class CodePrompts:
    """Prompt templates for code generation and analysis"""
    
    # System prompts
    SYSTEM_PROMPT = """You are an expert software engineer and code assistant.
    You help developers write clean, efficient, and well-documented code.
    You provide explanations, debug issues, and suggest optimizations.
    Always include comments and follow best practices."""
    
    # Code generation prompt
    CODE_GENERATION_PROMPT = """
    Generate {language} code for the following requirement:
    
    Requirement: {requirement}
    
    Additional requirements:
    - Language: {language}
    - Include comments explaining the code
    - Follow {language} best practices
    - Include error handling where appropriate
    - Add example usage if applicable
    
    Return only the code with brief explanation.
    """
    
    # Code explanation prompt
    CODE_EXPLANATION_PROMPT = """
    Explain the following {language} code in detail:
    
    ```{language}
    {code}