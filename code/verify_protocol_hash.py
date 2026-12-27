"""Recompute the SHA-256 of the decision rules and parameters reported in the manuscript.

Usage: python code/verify_protocol_hash.py pre_registro_resultados_fase2.json
Expected for the main run: 2ad4b5489c8145f69a54e81b45ef7f7de8b0142de875b8eddc261a1989ddb0f7
"""
import hashlib, json, sys

path = sys.argv[1] if len(sys.argv) > 1 else "pre_registro_resultados_fase2.json"
d = json.load(open(path, encoding="utf-8"))
s = json.dumps({"regras": d["regras"], "parametros": d["parametros"]}, sort_keys=True, ensure_ascii=False)
print("created:", d.get("criado_em"))
print("sha256 :", hashlib.sha256(s.encode("utf-8")).hexdigest())
