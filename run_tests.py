import json
import time
from datetime import datetime
from agent import demander, MODELE

cas = [json.loads(ligne) for ligne in open("experiments/test_cases.jsonl")]
sortie = f"experiments/results/v1.1_t0_{datetime.now():%Y%m%d_%H%M}.jsonl"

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
        f.write(json.dumps({"id": c["id"], "modele": MODELE, "reponse": reponse,
                            "erreur": erreur, "latence_s": duree, "score": None},
                           ensure_ascii=False) + "\n")

print(f"\nResultats enregistres dans {sortie}")
