#!/usr/bin/env python3
import os
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt
from core_db import DB_PATH, search_guides
from seed_knowledge import seed
from ai_bridge import query_assistant

console = Console()

def render_guide(g):
    console.print()
    console.print(Panel(
        f"[bold cyan]{g['module']}[/bold cyan] > [bold yellow]{g['category']}[/bold yellow]\n"
        f"[bold white]{g['title']}[/bold white]\n\n"
        f"[bold]Symptoms:[/bold] {g['symptoms']}\n"
        f"[bold]Tools Required:[/bold] {g['tools_required']}",
        title="FIELD REFERENCE CARD",
        border_style="cyan"
    ))
    console.print(Panel(
        f"[bold white]{g['safety_warnings']}[/bold white]",
        title="SAFETY WARNING",
        style="bold red",
        border_style="red"
    ))
    console.print(Panel(
        g["procedure"],
        title="VERIFIED PROCEDURE",
        border_style="green"
    ))
    if g["diagram"]:
        console.print(Panel(
            f"[bold bright_yellow]{g['diagram']}[/bold bright_yellow]",
            title="FIELD DIAGRAM",
            border_style="yellow"
        ))
    console.print(f"[dim]Source: {g['source']}[/dim]\n")

def main():
    if not os.path.exists(DB_PATH):
        seed()

    mode = "db"

    while True:
        mode_labels = {
            "db": "[bold green]OFFLINE DB (Deterministic)[/bold green]",
            "ollama": "[bold yellow]LOCAL OLLAMA (qwen2.5:3b Grounded)[/bold yellow]",
            "gemini": "[bold magenta]GEMINI CLOUD (2.5-Flash Grounded)[/bold magenta]"
        }
        console.print(Panel(
            f"Active Engine: {mode_labels[mode]}\n"
            "[dim]Commands: [bold]all[/bold] = list all | [bold]mode[/bold] = switch DB / Ollama / Gemini | [bold]rebuild[/bold] = re-seed | [bold]q[/bold] = quit[/dim]",
            title="[bold white]OFFGRID COMPANION — ZERO-BAR FIELD CONSOLE[/bold white]",
            border_style="bright_blue"
        ))

        q = Prompt.ask("[bold cyan]Field Query[/bold cyan]").strip()
        if not q:
            continue
        if q.lower() in ("q", "quit", "exit"):
            break
        if q.lower() == "rebuild":
            seed()
            continue
        if q.lower() == "mode":
            mode = Prompt.ask("Select engine", choices=["db", "ollama", "gemini"], default=mode)
            continue

        if mode in ("ollama", "gemini"):
            with console.status(f"[bold yellow]Querying {mode.upper()} over verified database...[/bold yellow]"):
                answer, guides = query_assistant(q, backend=mode)
            console.print(Panel(answer, title=f"{mode.upper()} GROUNDED RESPONSE", border_style="magenta" if mode == "gemini" else "yellow"))
            if guides:
                open_raw = Prompt.ask("Open full verified reference card? (y/n)", choices=["y", "n"], default="y")
                if open_raw == "y":
                    render_guide(guides[0])
        else:
            results = search_guides("" if q.lower() == "all" else q)
            if not results:
                console.print(f"[bold red]No matches found for '{q}'. Try 'all' or simpler keywords.[/bold red]\n")
                continue

            table = Table(title=f"Verified Matches ({len(results)})", border_style="cyan")
            table.add_column("#", style="bold cyan", width=4)
            table.add_column("Module", style="green")
            table.add_column("Category", style="yellow")
            table.add_column("Title", style="bold white")
            for idx, r in enumerate(results, 1):
                table.add_row(str(idx), r["module"].split(":")[0], r["category"], r["title"])
            console.print(table)

            if len(results) == 1:
                render_guide(results[0])
            else:
                sel = Prompt.ask("Open guide # (or Enter to search again)", default="")
                if sel.isdigit() and 1 <= int(sel) <= len(results):
                    render_guide(results[int(sel) - 1])

if __name__ == "__main__":
    main()
