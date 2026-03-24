import subprocess
import sys
import os
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.syntax import Syntax
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn

# Fix encoding for Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

console = Console()

class CodeAssistant:
    def __init__(self, model="codellama"):
        self.model = model
        
    def call_ollama(self, prompt):
        """Call Ollama with proper encoding"""
        try:
            result = subprocess.run(
                ['ollama', 'run', self.model],
                input=prompt,
                capture_output=True,
                text=True,
                encoding='utf-8',
                timeout=90
            )
            
            if result.returncode != 0:
                return f"Error: {result.stderr}"
            
            return result.stdout.strip()
            
        except subprocess.TimeoutExpired:
            return "Error: Request timed out. Try a shorter prompt."
        except Exception as e:
            return f"Error: {str(e)}"
    
    def generate_code(self, language, requirement):
        prompt = f"""You are an expert programmer. Generate clean, well-commented {language} code for the following requirement:

Requirement: {requirement}

Return ONLY the code with brief comments. Do not add extra explanations."""
        return self.call_ollama(prompt)
    
    def explain_code(self, code, language):
        prompt = f"""Explain this {language} code in simple terms:


Identify:
1. Any syntax errors
2. Logic errors
3. Potential improvements

Provide the corrected code with explanation."""
        return self.call_ollama(prompt)

def test_ollama():
    """Test if Ollama is working"""
    try:
        result = subprocess.run(
            ['ollama', 'list'],
            capture_output=True,
            text=True,
            timeout=10
        )
        return result.returncode == 0
    except:
        return False

def main():
    console.print(Panel.fit("[bold cyan]🤖 AI Code Assistant[/bold cyan]", border_style="cyan"))
    console.print("[dim]Generate, Explain, and Debug Code with AI[/dim]\n")
    
    # Test Ollama
    if not test_ollama():
        console.print("[red]❌ Ollama is not running or not installed[/red]")
        console.print("\n[bold]Please install Ollama:[/bold]")
        console.print("  1. Download from: https://ollama.ai/download/windows")
        console.print("  2. Install and run: ollama serve")
        console.print("  3. Pull a model: ollama pull codellama")
        return
    
    console.print("[green]✅ Ollama is running[/green]")
    
    # Show available models
    console.print("\n[bold]Available models:[/bold]")
    console.print("  [cyan]codellama[/cyan] - Best for code (recommended)")
    console.print("  [cyan]llama2[/cyan] - General purpose")
    console.print("  [cyan]mistral[/cyan] - Good for code")
    console.print("  [cyan]phi[/cyan] - Fast and lightweight\n")
    
    # Check if codellama is available
    try:
        result = subprocess.run(['ollama', 'list'], capture_output=True, text=True)
        if 'codellama' not in result.stdout:
            console.print("[yellow]⚠️  codellama not found. Pulling now...[/yellow]")
            console.print("[dim]This may take a few minutes...[/dim]")
            subprocess.run(['ollama', 'pull', 'codellama'])
    except:
        pass
    
    model = Prompt.ask("Choose model", default="codellama")
    assistant = CodeAssistant(model)
    
    console.clear()
    
    while True:
        console.print("\n[bold cyan]" + "=" * 50 + "[/bold cyan]")
        console.print("[bold]Code Assistant Menu[/bold]")
        console.print("[cyan]1[/cyan] - Generate Code")
        console.print("[cyan]2[/cyan] - Explain Code")
        console.print("[cyan]3[/cyan] - Debug Code")
        console.print("[cyan]4[/cyan] - Quick Example")
        console.print("[cyan]q[/cyan] - Quit")
        console.print("[bold cyan]" + "=" * 50 + "[/bold cyan]")
        
        choice = Prompt.ask("Select option", choices=["1", "2", "3", "4", "q"], default="1")
        
        if choice == "q":
            console.print("\n[green]👋 Happy coding![/green]")
            break
        
        elif choice == "1":
            console.print("\n[bold cyan]📝 Generate Code[/bold cyan]")
            language = Prompt.ask("Language", default="python")
            requirement = Prompt.ask("What code do you need?")
            
            with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
                task = progress.add_task("[cyan]Generating code...", total=None)
                code = assistant.generate_code(language, requirement)
                progress.update(task, completed=True)
            
            if "Error" in code:
                console.print(f"[red]{code}[/red]")
            else:
                console.print("\n[bold green]Generated Code:[/bold green]")
                try:
                    console.print(Syntax(code, language, theme="monokai", line_numbers=True))
                except:
                    console.print(code)
                
                save = Prompt.ask("Save to file?", choices=["y", "n"], default="n")
                if save == "y":
                    filename = Prompt.ask("Filename", default=f"generated_{language}.txt")
                    with open(filename, 'w', encoding='utf-8') as f:
                        f.write(code)
                    console.print(f"[green]✅ Saved to {filename}[/green]")
        
        elif choice == "2":
            console.print("\n[bold cyan]📖 Explain Code[/bold cyan]")
            console.print("[dim]Paste your code (type 'END' on a new line when done):[/dim]")
            
            lines = []
            while True:
                try:
                    line = input()
                    if line.strip() == "END":
                        break
                    lines.append(line)
                except KeyboardInterrupt:
                    break
            
            if not lines:
                code = '''def fibonacci(n):
    if n <= 0:
        return []
    elif n == 1:
        return [0]
    elif n == 2:
        return [0, 1]
    else:
        fib = [0, 1]
        for i in range(2, n):
            fib.append(fib[i-1] + fib[i-2])
        return fib'''
                console.print("\n[dim]Using example code:[/dim]")
                console.print(Syntax(code, "python", theme="monokai"))
            else:
                code = "\n".join(lines)
            
            language = Prompt.ask("Language", default="python")
            
            with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
                task = progress.add_task("[cyan]Analyzing code...", total=None)
                explanation = assistant.explain_code(code, language)
                progress.update(task, completed=True)
            
            console.print("\n[bold green]Explanation:[/bold green]")
            console.print(explanation)
        
        elif choice == "3":
            console.print("\n[bold cyan]🐛 Debug Code[/bold cyan]")
            console.print("[dim]Paste code with bugs (type 'END' on a new line when done):[/dim]")
            
            lines = []
            while True:
                try:
                    line = input()
                    if line.strip() == "END":
                        break
                    lines.append(line)
                except KeyboardInterrupt:
                    break
            
            if not lines:
                code = '''def divide(a, b):
    return a / b

def get_element(arr, index):
    return arr[index]

print(divide(10, 0))
print(get_element([1,2,3], 5))'''
                console.print("\n[dim]Using buggy example:[/dim]")
                console.print(Syntax(code, "python", theme="monokai"))
            else:
                code = "\n".join(lines)
            
            language = Prompt.ask("Language", default="python")
            
            with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
                task = progress.add_task("[red]Analyzing for bugs...", total=None)
                debug_result = assistant.debug_code(code, language)
                progress.update(task, completed=True)
            
            console.print("\n[bold green]Debug Results:[/bold green]")
            console.print(debug_result)
        
        elif choice == "4":
            console.print("\n[bold cyan]🎯 Quick Example[/bold cyan]")
            console.print("[dim]Generating a Fibonacci function in Python...[/dim]")
            
            code = assistant.generate_code("python", "Create a function that returns the Fibonacci sequence up to n numbers")
            console.print("\n[bold green]Generated:[/bold green]")
            console.print(Syntax(code, "python", theme="monokai", line_numbers=True))
        
        input("\n[dim]Press Enter to continue...[/dim]")
        console.clear()

if __name__ == "__main__":
    main()
