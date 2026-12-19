"""Exact-match score (spaces ignored) for a model on test.csv.
Usage: python evaluate.py <model id or folder> [adapter id or folder]"""
import csv, re, sys
import torch
from transformers import AutoModelForImageTextToText, AutoTokenizer

tok = AutoTokenizer.from_pretrained(sys.argv[1])
model = AutoModelForImageTextToText.from_pretrained(sys.argv[1], torch_dtype="auto", device_map="auto")
if len(sys.argv) > 2:
    from peft import PeftModel
    model = PeftModel.from_pretrained(model, sys.argv[2])

def norm(s):
    s = s.split("</think>")[-1].strip()
    s = re.sub(r"^```\w*|```$", "", s).strip()
    return re.sub(r"\s+", "", s)

rows = list(csv.DictReader(open("test.csv")))
hits = 0
for r in rows:
    text = tok.apply_chat_template([{"role": "user", "content": r["prompt"]}], tokenize=False,
                                   add_generation_prompt=True, enable_thinking=False)
    x = tok(text, return_tensors="pt").to(model.device)
    y = model.generate(**x, max_new_tokens=120, do_sample=False)
    hits += norm(tok.decode(y[0][x.input_ids.shape[1]:], skip_special_tokens=True)) == norm(r["completion"])
print(f"{hits}/{len(rows)} = {hits/len(rows):.1%}")
