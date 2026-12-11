import sqlite3
import csv
import gzip
import os
import subprocess
from datetime import date

folder = "/Users/rudra/Desktop/College/Database/CiscHW8"
backup_dir = folder + "/backups"
os.makedirs(backup_dir, exist_ok=True)

today = date.today().strftime("%Y-%m-%d")
gz_file = f"{backup_dir}/customers_{today}.csv.gz"

# read the table
conn = sqlite3.connect(folder + "/shop.db")
cur = conn.execute("SELECT * FROM customers")
headers = [col[0] for col in cur.description]

# write it as csv, gzipped
with gzip.open(gz_file, "wt", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(headers)
    writer.writerows(cur)
conn.close()

# encrypt with my public key
subprocess.run(["/opt/homebrew/bin/gpg", "--yes", "--trust-model", "always",
                "-r", "rudrapatel172001@gmail.com", "-e", gz_file])

# delete the unencrypted copy
os.remove(gz_file)