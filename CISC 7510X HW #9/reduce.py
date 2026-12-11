import sys
import math
from itertools import groupby

def get_key(line):
    return line.split("\t", 1)[0]

for key, records in groupby(sys.stdin, get_key):

    timestamp, gx, gy, gz = key.split(",")
    cell = (int(gx), int(gy), int(gz))
    cars = []

    for record in records:
        value = record.strip().split("\t")[1]
        vin, x, y, z = value.split(",")
        cars.append((vin, float(x), float(y), float(z)))

    for i in range(len(cars)):
        for j in range(i + 1, len(cars)):

            a = cars[i]
            b = cars[j]

            if a[0] == b[0]:
                continue

            cell_a = tuple(math.floor(v / 10) for v in a[1:])
            cell_b = tuple(math.floor(v / 10) for v in b[1:])

            # Avoid duplicate comparisons across cells
            if cell != min(cell_a, cell_b):
                continue

            distance = math.dist(a[1:], b[1:])

            if distance <= 10:
                vin1, vin2 = sorted([a[0], b[0]])
                print(f"{vin1},{vin2}\t{timestamp}")