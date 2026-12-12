import argparse, sys
from pathlib import Path
from core import analyse

p = argparse.ArgumentParser(description="Privacy checklist assistant")
p.add_argument("file")
p.add_argument("--engine", choices=["mock", "ollama"], default="mock")
p.add_argument("--model", default="llama3.2")
a = p.parse_args()
try:
    text = Path(a.file).read_text(encoding="utf-8")
except (OSError, UnicodeDecodeError) as e:
    sys.exit(f"Cannot read input: {e}")
result = analyse(text, a.engine, a.model)
print(result.model_dump_json(indent=2))
sys.exit(1 if result.status == "error" else 0)
