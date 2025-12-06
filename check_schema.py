import sqlite3
import os

appdata_dir = os.path.join(os.path.expanduser("~"), "AppData", "Local", "EFinance")
db_path = os.path.join(appdata_dir, "finances_eglise.db")

conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute("PRAGMA table_info(employes)")
columns = [row[1] for row in cur.fetchall()]
print("Colonnes employes:", columns)
conn.close()
