#!/usr/bin/env python3
import os
import subprocess
import tempfile
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from core_db import DB_PATH, search_guides
from seed_knowledge import seed
from ai_bridge import query_assistant
from field_ui import render_guide

console = Console()

VOICE_PY = os.path.expanduser("~/voice-env/bin/python3")
PIPER_BIN = os.path.expanduser("~/voice-env/bin/piper")
PIPER_MODEL = os.path.expanduser("~/voice-env/en_US-ryan-high.onnx")

def record_ptt(wav_path):
    console.print("[bold red]● RECORDING...[/bold red] Speak your question, then press [bold white]Enter[/bold white] to stop.")
    proc = subprocess.Popen(
        ["arecord", "-f", "S16_LE", "-r", "16000", "-c", "1", "-q", wav_path],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    input()
    proc.terminate()
    proc.wait()

def transcribe_wav(wav_path):
    if not os.path.exists(VOICE_PY):
        return None, f"Voice Python not found at {VOICE_PY}"
    code = (
        "import sys; from faster_whisper import WhisperModel; "
        "m = WhisperModel('tiny.en', device='cpu', compute_type='int8'); "
        "segs, _ = m.transcribe(sys.argv[1], beam_size=1); "
        "print(' '.join(s.text.strip() for s in segs))"
    )
    res = subprocess.run([VOICE_PY, "-c", code, wav_path], capture_output=True, text=True)
    if res.returncode != 0:
        return None, res.stderr.strip()
    return res.stdout.strip(), None

def speak_text(text):
    clean = text.replace("*", "").replace("#", "").replace("`", "")
    if os.path.exists(PIPER_BIN) and os.path.exists(PIPER_MODEL):
        p1 = subprocess.Popen([PIPER_BIN, "--model", PIPER_MODEL, "--output-raw"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        p2 = subprocess.Popen(["aplay", "-r", "22050", "-f", "S16_LE", "-t", "raw", "-q"], stdin=p1.stdout, stderr=subprocess.DEVNULL)
        p1.stdin.write(clean.encode("utf-8"))
        p1.stdin.close()
        p2.wait()
    elif subprocess.call(["which", "espeak-ng"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0:
        subprocess.run(["espeak-ng", "-s", "165", clean], stderr=subprocess.DEVNULL)

def main():
    if not os.path.exists(DB_PATH):
        seed()

    backend = "ollama"
    tts_on = True

    while True:
        console.print(Panel(
            f"Engine: [bold yellow]{backend.upper()}[/bold yellow] | Voice Reply: [bold green]{'ON' if tts_on else 'OFF'}[/bold green]\n"
            "[dim]Press [bold]Enter[/bold] to Push-to-Talk | Type [bold]mode[/bold] (db/ollama/gemini) | [bold]mute[/bold] | [bold]q[/bold] to quit[/dim]",
            title="[bold white]OFFGRID COMPANION — HANDS-FREE PUSH-TO-TALK[/bold white]",
            border_style="bright_cyan"
        ))
        cmd = input("Action [Enter=Talk] > ").strip().lower()
        if cmd in ("q", "quit", "exit"):
            break
        if cmd == "mute":
            tts_on = not tts_on
            continue
        if cmd == "mode":
            backend = Prompt.ask("Select engine", choices=["db", "ollama", "gemini"], default=backend)
            continue

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
            wav_path = tf.name

        try:
            record_ptt(wav_path)
            with console.status("[bold cyan]Transcribing locally...[/bold cyan]"):
                transcript, err = transcribe_wav(wav_path)
        finally:
            if os.path.exists(wav_path):
                os.remove(wav_path)

        if err:
            console.print(f"[bold red]STT Error:[/bold red] {err}")
            continue
        if not transcript:
            console.print("[yellow]No speech detected. Try speaking closer to the tablet mic.[/yellow]")
            continue

        console.print(f"[bold green]Heard:[/bold green] \"{transcript}\"")

        if backend == "db":
            results = search_guides(transcript)
            if results:
                g = results[0]
                render_guide(g)
                if tts_on:
                    speak_text(f"{g['title']}. Warning: {g['safety_warnings']}. {g['procedure']}")
            else:
                msg = "No verified guide found matching those words."
                console.print(f"[red]{msg}[/red]")
                if tts_on:
                    speak_text(msg)
        else:
            with console.status(f"[bold yellow]Querying {backend.upper()} over verified DB...[/bold yellow]"):
                answer, guides = query_assistant(transcript, backend=backend)
            console.print(Panel(answer, title=f"{backend.upper()} VOICE RESPONSE", border_style="yellow"))
            if guides:
                render_guide(guides[0])
            if tts_on:
                speak_text(answer)

if __name__ == "__main__":
    main()
