#!/usr/bin/env python3
import os
from core_db import DB_PATH, search_guides
from seed_knowledge import seed
def print_guide(g):
print("\n" + "=" * 72)
print(f"[{g['module']}] > {g['category']}")
print(f"TITLE:    {g['title']}")
print(f"SYMPTOMS: {g['symptoms']}")
print(f"TOOLS:    {g['tools_required']}")
print("-" * 72)
print(f"SAFETY:   {g['safety_warnings']}")
print("-" * 72)
print("PROCEDURE:\n")
print(g["procedure"])
if g["diagram"]:
print("\nFIELD DIAGRAM:")
print(g["diagram"])
print("-" * 72)
print(f"SOURCE:   {g['source']}")
print("=" * 72 + "\n")
def main():
if not os.path.exists(DB_PATH):
print("Initializing offline knowledge database...")
seed()
while True:
print("\n=== OFFGRID COMPANION (ZERO-BAR OFFLINE ENGINE) ===")
print("Enter search keywords (e.g. 'well pump', 'generator', 'solar', 'bleach', 'ors')")
print("Or type 'all' to list all guides, 'rebuild' to re-seed DB, 'q' to quit.")
q = input("\nSearch > ").strip()
if q.lower() in ("q", "quit", "exit"):
break
if q.lower() == "rebuild":
seed()
continue
results = search_guides("" if q.lower() == "all" else q)
if not results:
print(f"No matches found for '{q}'. Try broader keywords or 'all'.")
continue
print(f"\nFound {len(results)} guide(s):")
for idx, r in enumerate(results, 1):
print(f"  {idx}. [{r['category']}] {r['title']}")
if len(results) == 1:
print_guide(results[0])
else:
sel = input("\nSelect guide number to open (or Enter to search again): ").strip()
if sel.isdigit() and 1 <= int(sel) <= len(results):
print_guide(results[int(sel) - 1])
if name == "main":
main()
