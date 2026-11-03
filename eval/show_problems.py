import sys
from pathlib import Path

path = Path(sys.argv[1] if len(sys.argv) > 1 else "eval/gen_v5_nouveau_prompt.md")
blocks = path.read_text(encoding="utf-8").split("\n## ")[1:]

FLAGS = ("REFUS À TORT", "A RÉPONDU HORS COURS")
shown = 0
for block in blocks:
    if any(flag in block for flag in FLAGS):
        print("## " + block.strip())
        print("-" * 60)
        shown += 1
print(f"{shown} blocs signalés sur {len(blocks)} questions")