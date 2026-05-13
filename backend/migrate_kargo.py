import sqlite3

db = sqlite3.connect('kobi.db')
cols = [r[1] for r in db.execute('PRAGMA table_info(siparisler)').fetchall()]
print("Mevcut sütunlar:", cols)

for col in ['kargo_firmasi', 'takip_kodu']:
    if col not in cols:
        db.execute(f'ALTER TABLE siparisler ADD COLUMN {col} TEXT DEFAULT ""')
        print(f"'{col}' sütunu eklendi.")
    else:
        print(f"'{col}' zaten var.")

db.commit()
db.close()
print("DONE")
