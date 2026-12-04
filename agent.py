import json
import os
from dotenv import load_dotenv
from dotenv import load_dotenv
load_dotenv()
from langfuse.openai import OpenAI
from langfuse import observe
from marge import analyser_jalon
from propagation import propager, jalons
from rag import rechercher

load_dotenv()
client = OpenAI(api_key=os.getenv("MISTRAL_API_KEY"), base_url="https://api.mistral.ai/v1")
MODELE = "mistral-small-latest"


@observe(name="propager")
def outil_propager(jalon_id, retard_jours):
    dates = propager(jalon_id, retard_jours)
    return {j: {"nouvelle_date": str(d.date()),
                "decalage_jours": (d - jalons.loc[j, "date_prevue"]).days}
            for j, d in dates.items()}


OUTILS = {
    "analyser_jalon": observe(name="analyser_jalon")(analyser_jalon),
    "propager": outil_propager,
    "rechercher": observe(name="rechercher")(rechercher),
}

SCHEMAS = [
    {"type": "function", "function": {
        "name": "analyser_jalon",
        "description": "Calcule la marge d'un jalon (J4, J7, J10, J12) a partir des commandes et de la fabrication.",
        "parameters": {"type": "object",
            "properties": {"jalon_id": {"type": "string", "description": "ex: J7"}},
            "required": ["jalon_id"]}}},
    {"type": "function", "function": {
        "name": "propager",
        "description": "Calcule l'impact d'un retard sur les jalons suivants.",
        "parameters": {"type": "object",
            "properties": {"jalon_id": {"type": "string"},
                           "retard_jours": {"type": "integer"}},
            "required": ["jalon_id", "retard_jours"]}}},
    {"type": "function", "function": {
        "name": "rechercher",
        "description": "Cherche dans les mails fournisseurs, comptes rendus et contrats.",
        "parameters": {"type": "object",
            "properties": {"question": {"type": "string"}},
            "required": ["question"]}}},
]

SYSTEME = """Tu es l'assistante d'une cheffe de projet industriel. Date du jour : 2027-03-20.
Tu reponds uniquement a partir des resultats des outils, jamais de memoire.
Pour un jalon : 1) analyser_jalon ; 2) s'il est MENACE, propager avec le retard en jours (marge en valeur positive) ;
3) rechercher la cause et le contrat du fournisseur de la commande bloquante.
Reponse finale courte : jalon, retard, cause, impact sur la suite, sources (noms de fichiers), action proposee.
Tu proposes, la cheffe de projet decide."""


@observe()
def demander(question, max_etapes=6, preuves=None):
    messages = [{"role": "system", "content": SYSTEME},
                {"role": "user", "content": question}]
    for _ in range(max_etapes):
        reponse = client.chat.completions.create(model=MODELE, messages=messages, tools=SCHEMAS, temperature=0)
        msg = reponse.choices[0].message
        if not msg.tool_calls:
            return msg.content
        messages.append({"role": "assistant", "content": msg.content or "",
            "tool_calls": [{"id": a.id, "type": "function",
                            "function": {"name": a.function.name, "arguments": a.function.arguments}}
                           for a in msg.tool_calls]})
        for appel in msg.tool_calls:
            nom = appel.function.name
            args = json.loads(appel.function.arguments)
            print(f"  [outil] {nom} {args}")
            try:
                resultat = OUTILS[nom](**args)
            except Exception as e:
                resultat = {"erreur": str(e)}
            if preuves is not None:
                preuves.append({"outil": nom, "arguments": args, "resultat": resultat})
            messages.append({"role": "tool", "tool_call_id": appel.id, "name": nom,
                             "content": json.dumps(resultat, ensure_ascii=False, default=str)})
    return "Arret : trop d'etapes, verification humaine necessaire."


if __name__ == "__main__":
    question = input("Question : ")
    print(demander(question))
