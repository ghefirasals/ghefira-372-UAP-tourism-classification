# Mengisi tabel hasil di README.md dari models/hasil_evaluasi.csv
import re
import pandas as pd

hasil = pd.read_csv("models/hasil_evaluasi.csv")
kolom = ["Model", "Accuracy", "Precision (macro)", "Recall (macro)", "F1 (macro)", "F1 (weighted)"]
baris = ["| " + " | ".join(kolom) + " |", "|" + "---|" * len(kolom)]
for _, r in hasil.iterrows():
    baris.append("| " + " | ".join([r["Model"]] + [f"{r[k]:.4f}" for k in kolom[1:]]) + " |")

with open("README.md", encoding="utf-8") as f:
    teks = f.read()
teks = re.sub(r"<!--TABLE-->.*<!--END-->", "<!--TABLE-->\n" + "\n".join(baris) + "\n<!--END-->", teks, flags=re.S)
with open("README.md", "w", encoding="utf-8") as f:
    f.write(teks)
print("\n".join(baris))
