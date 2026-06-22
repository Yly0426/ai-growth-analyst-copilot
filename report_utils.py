"""Output helpers keep intermediate products inspectable on disk."""
from pathlib import Path
import json
OUT=Path(__file__).parent/"outputs"
def save_json(name,data):
    OUT.mkdir(exist_ok=True); (OUT/name).write_text(json.dumps(data,ensure_ascii=False,indent=2,default=str),encoding="utf-8")
def save_markdown(name,text):
    OUT.mkdir(exist_ok=True); (OUT/name).write_text(text,encoding="utf-8")
