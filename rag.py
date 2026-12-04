from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

documents = []
for fichier in sorted(Path("data/documents").glob("*.txt")):
    documents.append({"source": fichier.name, "texte": fichier.read_text()})

MOTS_VIDES = ["le","la","les","de","des","du","un","une","et","a","est","quelle","quelles","quel","quand","pourquoi","pour","en","au","aux","ce","se","sur","par","que","qui","nous","vous","il"]
vectoriseur = TfidfVectorizer(strip_accents="unicode", lowercase=True, stop_words=MOTS_VIDES)
matrice = vectoriseur.fit_transform([d["texte"] for d in documents])


def rechercher(question, k=2, seuil=0.1):
    scores = cosine_similarity(vectoriseur.transform([question]), matrice)[0]
    meilleurs = scores.argsort()[::-1][:k]
    resultats = []
    for i in meilleurs:
        if scores[i] >= seuil:
            resultats.append({"source": documents[i]["source"], "score": round(float(scores[i]), 2), "texte": documents[i]["texte"]})
    return resultats


if __name__ == "__main__":
    questions = [
        "Pourquoi la commande C3 des puces Wi-Fi est en retard ?",
        "Quand arrivent les cartes electroniques de Gamma PCB ?",
        "Quelles penalites de retard pour Alpha Semi ?",
        "Quelle est la meteo a Paris ?",
    ]
    for q in questions:
        print(q)
        print("   ->", rechercher(q) or "aucun document pertinent")
