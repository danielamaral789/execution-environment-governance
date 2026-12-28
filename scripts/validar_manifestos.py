#!/usr/bin/env python3
"""Validações mínimas dos manifestos de EE.

Regras:
- requirements.yml: toda collection com versão exata (sem latest, sem faixa);
- requirements.txt: todo pacote com ==;
- execution-environment.yml: imagem base com tag (sem :latest).
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
EE_DIR = ROOT / "execution-environments"
errors = []

for req in sorted(EE_DIR.glob("*/requirements.yml")):
    text = req.read_text()
    versions = re.findall(r"version:\s*[\"']?([^\"'\n]+)", text)
    names = re.findall(r"-\s+name:\s*(\S+)", text)
    if len(versions) != len(names):
        errors.append(f"{req}: collection sem versão declarada")
    for v in versions:
        if v.strip() in {"latest", "*"} or re.search(r"[<>~!]", v):
            errors.append(f"{req}: versão não fixada: {v}")

for req in sorted(EE_DIR.glob("*/requirements.txt")):
    for line in req.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "==" not in line:
            errors.append(f"{req}: pacote sem versão fixada: {line}")

for ee in sorted(EE_DIR.glob("*/execution-environment.yml")):
    text = ee.read_text()
    m = re.search(r"name:\s*(\S+)", text)
    if not m or ":" not in m.group(1) or m.group(1).endswith(":latest"):
        errors.append(f"{ee}: imagem base sem tag fixada")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print("Manifestos OK")
