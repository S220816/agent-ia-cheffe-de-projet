import pandas as pd

jalons = pd.read_csv("data/jalons.csv", parse_dates=["date_prevue"]).set_index("id")
dep = pd.read_csv("data/dependances.csv")


def propager(jalon_depart, retard_jours):
    nouvelles = {jalon_depart: jalons.loc[jalon_depart, "date_prevue"] + pd.Timedelta(days=retard_jours)}
    print(f"{jalon_depart} : retard de {retard_jours} j -> {nouvelles[jalon_depart].date()}")
    for _, ligne in dep.iterrows():
        avant = ligne["depend_de"]
        if avant not in nouvelles:
            continue
        prevue = jalons.loc[ligne["jalon_id"], "date_prevue"]
        au_plus_tot = nouvelles[avant] + pd.Timedelta(days=int(ligne["delai_min_jours"]))
        nouvelle = max(prevue, au_plus_tot)
        decalage = (nouvelle - prevue).days
        nouvelles[ligne["jalon_id"]] = nouvelle
        etat = f"decale de {decalage} j" if decalage > 0 else "tenu"
        print(f"{ligne['jalon_id']} ({jalons.loc[ligne['jalon_id'], 'nom']}) : {etat}")
    return nouvelles


if __name__ == "__main__":
    propager("J7", 4)
