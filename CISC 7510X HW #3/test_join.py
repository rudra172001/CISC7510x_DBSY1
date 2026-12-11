
import csv
import subprocess
import time

for filename in ["large1.csv", "large2.csv"]:
    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)
        for i in range(1, 2001):
            writer.writerow([i, f"Value{i}"])

for algorithm in ["nested", "hash"]:
    start = time.perf_counter()

    with open("benchmark_output.txt", "w") as output:
        subprocess.run(
            ["python3", "csv_join.py",
             "large1.csv", "large2.csv", algorithm],
            stdout=output,
            check=True
        )

    elapsed = time.perf_counter() - start
    print(f"{algorithm}: {elapsed:.4f} seconds")
