import tkinter as tk
from tkinter import filedialog, messagebox
import csv
import sqlite3
from typing import List

from nm_stats import StatisztikaNM, normalizal_nm

DB_PATH = "nm_adatok.db"

class StatisztikaAppNM:
    def __init__(self, master: tk.Tk):
        self.master = master
        self.master.title("NM Adatelemző (offline)")
        self.master.geometry("720x520")

        self.adatok: List[float] = []
        self.stat = StatisztikaNM()

        self._epit_gui()
        self._init_db()

    def _epit_gui(self):
        keret = tk.Frame(self.master, padx=10, pady=10)
        keret.pack(fill="both", expand=True)

        self.info = tk.StringVar(value="Nincs adat. Tölts be TXT/CSV fájlt vagy generálj számokat.")
        tk.Label(keret, textvariable=self.info, anchor="w").pack(fill="x")

        gombok = tk.Frame(keret)
        gombok.pack(fill="x", pady=8)

        tk.Button(gombok, text="Fájl betöltése (TXT/CSV)", command=self.betolt_fajl).pack(side="left", padx=4)
        tk.Button(gombok, text="Véletlen generálása", command=self.general_veletlen).pack(side="left", padx=4)
        tk.Button(gombok, text="Elemzés futtatása", command=self.futtat_elemzes).pack(side="left", padx=4)
        tk.Button(gombok, text="Normalizálás (0–1)", command=self.normalizal).pack(side="left", padx=4)

        mentes = tk.Frame(keret)
        mentes.pack(fill="x", pady=8)
        tk.Button(mentes, text="Mentés TXT", command=self.mentes_txt).pack(side="left", padx=4)
        tk.Button(mentes, text="Mentés CSV", command=self.mentes_csv).pack(side="left", padx=4)
        tk.Button(mentes, text="Mentés SQL", command=self.mentes_sql).pack(side="left", padx=4)
        tk.Button(mentes, text="SQL összefoglaló", command=self.megjelenit_osszefoglalas).pack(side="left", padx=4)

        self.kimenet = tk.Text(keret, height=18)
        self.kimenet.pack(fill="both", expand=True)

    def _init_db(self):
        with sqlite3.connect(DB_PATH) as conn:
            c = conn.cursor()
            c.execute("""
                CREATE TABLE IF NOT EXISTS nm_mintak (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    forras TEXT NOT NULL,
                    n INTEGER NOT NULL,
                    atlag REAL,
                    median REAL,
                    modusz REAL,
                    min REAL,
                    max REAL,
                    datum TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    def _kiir(self, szoveg: str):
        self.kimenet.insert("end", szoveg + "\n")
        self.kimenet.see("end")

    def betolt_fajl(self):
        path = filedialog.askopenfilename(
            title="Válassz TXT vagy CSV fájlt",
            filetypes=[("Számok", "*.txt *.csv"), ("Minden", "*.*")]
        )
        if not path:
            return
        try:
            be: List[float] = []
            if path.lower().endswith(".csv"):
                with open(path, "r", encoding="utf-8", newline="") as f:
                    rdr = csv.reader(f)
                    for sor in rdr:
                        for cell in sor:
                            cell = cell.strip().replace(",", ".")
                            if cell:
                                be.append(float(cell))
            else:
                with open(path, "r", encoding="utf-8") as f:
                    for ln in f:
                        ln = ln.strip().replace(",", ".")
                        if ln:
                            be.append(float(ln))
            if not be:
                messagebox.showinfo("Információ", "Nem találtam beolvasható számot.")
                return
            self.adatok.extend(be)
            self.stat.frissit(be)
            self.info.set(f"Betöltve: {len(be)} érték. Összesen: {len(self.adatok)}.")
            self._kiir(f"[FÁJL] Hozzáadva {len(be)} érték: {path}")
        except Exception as e:
            messagebox.showerror("Hiba", f"Betöltési hiba: {e}")

    def general_veletlen(self):
        try:
            import random
            be = [random.uniform(0, 100) for _ in range(50)]
            self.adatok.extend(be)
            self.stat.frissit(be)
            self.info.set(f"Generálva 50 érték. Összesen: {len(self.adatok)}.")
            self._kiir("[GENERÁLÁS] 50 darab 0–100 közötti szám.")
        except Exception as e:
            messagebox.showerror("Hiba", f"Generálás sikertelen: {e}")

    def futtat_elemzes(self):
        if not self.adatok:
            messagebox.showinfo("Információ", "Nincs adat az elemzéshez.")
            return
        atlag = self.stat.atlag()
        median = self.stat.median()
        modusz = self.stat.modusz()
        mn = self.stat.minimum()
        mx = self.stat.maximum()
        self._kiir("Eredmények:")
        self._kiir(f"- N = {len(self.adatok)}")
        self._kiir(f"- Átlag = {atlag:.4f}")
        self._kiir(f"- Medián = {median:.4f}")
        self._kiir(f"- Módusz = {modusz:.4f}")
        self._kiir(f"- Minimum = {mn:.4f}")
        self._kiir(f"- Maximum = {mx:.4f}")
        self.info.set("Elemzés kész.")

    def normalizal(self):
        if not self.adatok:
            messagebox.showinfo("Információ", "Nincs adat a normalizáláshoz.")
            return
        self.adatok = normalizal_nm(self.adatok)
        self.stat = StatisztikaNM(self.adatok)
        self._kiir("[NORM] 0–1 tartományra átskálázva.")
        self.info.set(f"Normalizálva. N = {len(self.adatok)}")

    def mentes_txt(self):
        if not self.adatok:
            messagebox.showinfo("Információ", "Nincs adat a mentéshez.")
            return
        path = filedialog.asksaveasfilename(
            title="Mentés TXT",
            defaultextension=".txt",
            filetypes=[("TXT", "*.txt")]
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                for x in self.adatok:
                    f.write(f"{x}\n")
            self._kiir(f"[MENTÉS] TXT: {path}")
        except Exception as e:
            messagebox.showerror("Hiba", f"TXT mentés sikertelen: {e}")

    def mentes_csv(self):
        if not self.adatok:
            messagebox.showinfo("Információ", "Nincs adat a mentéshez.")
            return
        path = filedialog.asksaveasfilename(
            title="Mentés CSV",
            defaultextension=".csv",
            filetypes=[("CSV", "*.csv")]
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8", newline="") as f:
                w = csv.writer(f)
                for x in self.adatok:
                    w.writerow([x])
            self._kiir(f"[MENTÉS] CSV: {path}")
        except Exception as e:
            messagebox.showerror("Hiba", f"CSV mentés sikertelen: {e}")

    def mentes_sql(self):
        if not self.adatok:
            messagebox.showinfo("Információ", "Nincs adat a mentéshez.")
            return
        try:
            atlag = self.stat.atlag()
            median = self.stat.median()
            modusz = self.stat.modusz()
            mn = self.stat.minimum()
            mx = self.stat.maximum()
            with sqlite3.connect(DB_PATH) as conn:
                c = conn.cursor()
                c.execute("""
                    INSERT INTO mn_mintak (forras, n, atlag, median, modusz, min, max)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, ("app-offline", len(self.adatok), atlag, median, modusz, mn, mx))
                conn.commit()
            self._kiir("[SQL] Minta összefoglaló mentve.")
        except Exception as e:
            messagebox.showerror("Hiba", f"SQL mentés sikertelen: {e}")

    def megjelenit_osszefoglalas(self):
        try:
            with sqlite3.connect(DB_PATH) as conn:
                c = conn.cursor()
                c.execute("""
                    SELECT id, forras, n, atlag, median, modusz, min, max, datum
                    FROM mn_mintak
                    ORDER BY id DESC
                    LIMIT 10
                """)
                sorok = c.fetchall()
            self._kiir("Utolsó 10 bejegyzés:")
            for s in sorok:
                self._kiir(str(s))
        except Exception as e:
            messagebox.showerror("Hiba", f"Lekérdezés sikertelen: {e}")
