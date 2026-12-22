#!/usr/bin/env bash
cd "$(dirname "$0")"
source .venv/bin/activate
if [ "$1" = "voice" ]; then
    exec python3 voice_field.py
else
    exec python3 field_ui.py
fi
