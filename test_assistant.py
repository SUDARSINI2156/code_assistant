import subprocess
from rich.console import Console
from rich.panel import Panel

console = Console()

console.print(Panel.fit("[bold cyan]🤖 AI Code Assistant Test[/bold cyan]", border_style="cyan"))

# Check Ollama
try:
    result = subprocess.run(["ollama", "--version"], capture_output=True, text=True)
    console.print(f"[green]✅ Ollama found: {result.stdout.strip()}[/green]")
except:
    console.print("[red]❌ Ollama not found[/red]")

# Test with simple prompt
console.print("\n[bold]Testing code generation...[/bold]")

prompt = "Write a Python function that prints hello world"

try:
    result = subprocess.run(
        ["ollama", "run", "llama2", prompt],
        capture_output=True,
        text=True,
        timeout=30
    )
    console.print(f"[green]Response:[/green]\n{result.stdout[:500]}")
except Exception as e:
    console.print(f"[red]Error: {e}[/red]")

console.print("\n[green]Test complete![/green]")
