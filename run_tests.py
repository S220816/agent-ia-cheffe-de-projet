import json
import sys
import time
from datetime import datetime

version = sys.argv[1] if len(sys.argv) > 1 else "v1"
if version == "v2":
    from agent_v2 import demander, MODELE, MODELE_VERIF
    modele = f"{MODELE} + {MODELE_VERIF}"
else:
    from agent import demander, MODELE
    modele = MODELE

cas = [json.loads(ligne) for ligne in open("experiments/test_cases.jsonl")]
sortie = f"experiments/results/{version}_{datetime.now():%Y%m%d_%H%M}.jsonl"

with open(sortie, "w") as f:
    for c in cas:
        print(f"\n=== {c['id']} ({c['categorie']})")
        debut = time.time()
        try:
            reponse = demander(c["question"])
            erreur = None
        except Exception as e:
            reponse, erreur = None, str(e)
        duree = round(time.time() - debut, 1)
        print(reponse or erreur)
        f.write(json.dumps({"id": c["id"], "version": version, "modele": modele,
                            "reponse": reponse, "erreur": erreur,
                            "latence_s": duree, "score": None},
                           ensure_ascii=False) + "\n")

print(f"\nResultats enregistres dans {sortie}")

from langfuse import get_client
get_client().flush()
