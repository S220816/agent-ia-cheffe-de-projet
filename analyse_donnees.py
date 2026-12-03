from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

fichier = next(Path("data/usaid").glob("*.csv"))
d = pd.read_csv(fichier, encoding="latin-1")
print("Fichier :", fichier.name, "|", len(d), "commandes")

# Dates : les valeurs non lisibles ("Date Not Captured"...) deviennent vides
d["prevue"] = pd.to_datetime(d["Scheduled Delivery Date"], errors="coerce", format="mixed")
d["reelle"] = pd.to_datetime(d["Delivered to Client Date"], errors="coerce", format="mixed")
d = d.dropna(subset=["prevue", "reelle"])
d["retard"] = (d["reelle"] - d["prevue"]).dt.days

en_retard = d[d["retard"] > 0]
print("Part en retard :", round(len(en_retard) / len(d) * 100, 1), "%")
print("Retard median (commandes en retard) :", en_retard["retard"].median(), "jours")
print("Retard moyen (commandes en retard) :", round(en_retard["retard"].mean(), 1), "jours")
print("Part des retards de plus de 14 jours :", round((d["retard"] > 14).mean() * 100, 1), "%")

print("\nPar mode de transport (part en retard, retard moyen)")
print(d.groupby("Shipment Mode")["retard"].agg([lambda s: (s > 0).mean(), "mean"]).round(2))

print("\n10 fournisseurs avec le plus de commandes (part en retard)")
top = d["Vendor"].value_counts().head(10).index
print(d[d["Vendor"].isin(top)].groupby("Vendor")["retard"].apply(lambda s: round((s > 0).mean(), 2)))

en_retard["retard"].clip(upper=120).plot(kind="hist", bins=24)
plt.title("Retards fournisseurs (USAID), commandes en retard")
plt.xlabel("Retard en jours (plafonne a 120)")
plt.ylabel("Nombre de commandes")
plt.tight_layout()
plt.savefig("histogramme_retards.png")
print("\nHistogramme enregistre : histogramme_retards.png")
