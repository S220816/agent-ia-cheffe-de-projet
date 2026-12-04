import json
from langfuse import observe
from agent import client, MODELE
from agent import demander as demander_v1

MODELE_VERIF = "mistral-large-latest"

CONSIGNE_VERIF = """Tu es le verificateur d'un assistant de cheffe de projet industriel.
On te donne : la question, les resultats bruts des outils, et la reponse proposee.
Verifie :
1) chaque chiffre et chaque date de la reponse figure dans les resultats des outils ;
2) chaque source citee est un nom de fichier renvoye par l'outil 'rechercher' ;
3) le fournisseur et la commande cites sont les bons ;
4) si les outils n'ont rien trouve ou renvoient une erreur, la reponse doit le dire clairement.
Reponds uniquement en JSON : {"valide": true ou false, "problemes": ["..."], "reponse_corrigee": "..."}
La reponse corrigee utilise SEULEMENT les resultats des outils. Si une information manque, dis-le."""


@observe()
def verifier(question, reponse, preuves):
    contenu = json.dumps({"question": question, "resultats_outils": preuves,
                          "reponse_proposee": reponse}, ensure_ascii=False, default=str)
    r = client.chat.completions.create(
        model=MODELE_VERIF, temperature=0,
        response_format={"type": "json_object"},
        messages=[{"role": "system", "content": CONSIGNE_VERIF},
                  {"role": "user", "content": contenu}])
    contenu_rep = r.choices[0].message.content
    if isinstance(contenu_rep, list):
        morceaux = []
        for m in contenu_rep:
            if isinstance(m, dict):
                if m.get("type") == "text":
                    morceaux.append(m.get("text", ""))
            elif getattr(m, "type", None) == "text":
                morceaux.append(getattr(m, "text", ""))
        contenu_rep = "".join(morceaux)
    return json.loads(contenu_rep)


@observe(name="agent_v2")
def demander(question):
    preuves = []
    reponse = demander_v1(question, preuves=preuves)
    try:
        v = verifier(question, reponse, preuves)
    except Exception as e:
        print(f"  [verificateur] indisponible : {e}")
        return reponse + "\n(Non verifiee : verification humaine necessaire)"
    print(f"  [verificateur] valide={v.get('valide')} problemes={v.get('problemes')}")
    if v.get("valide"):
        return reponse
    return v.get("reponse_corrigee") or reponse


if __name__ == "__main__":
    print(demander(input("Question : ")))
