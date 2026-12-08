import csv

HA = {
    "CS-001": "Ta yaya zan duba ko na yi rajistar zaɓe kuma in gano rumfar zaɓe ta?",
    "CS-002": "A ina zan iya yin zaɓe?",
    "CS-003": "Me nake bukata domin a ba ni damar yin zaɓe?",
    "CS-004": "Menene BVAS kuma yaya za a tantance ni?",
    "CS-005": "Idan BVAS ta kasa karanta yatsana fa?",
    "CS-006": "Yaya zan kada ƙuri'a ta?",
    "CS-007": "Yaya zan koma wata rumfar zaɓe ko in maye PVC da na rasa?",
    "CS-008": "A ina zan ga sakamakon zaɓe?",
}
old = {r["file"]: r["text"] for r in csv.DictReader(open("voice_test/refs_old.csv", encoding="utf-8"))
       if not r["file"].endswith("_ig.wav")}  # old Igbo refs were all wrong

with open("voice_test/refs.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["file", "language", "text"])
    for lang in ["en", "pcm", "ha", "yo", "ig"]:
        for n in range(1, 9):
            cid, name = f"CS-00{n}", f"CS-00{n}_{lang}.wav"
            text = HA[cid] if lang == "ha" else old.get(name, "TODO")
            w.writerow([name, lang, text])
print("wrote 40 rows")
