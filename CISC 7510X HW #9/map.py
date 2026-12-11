import sys
import math

for line in sys.stdin:
    vin, timestamp, x, y, z = line.strip().split(",")

    x = float(x)
    y = float(y)
    z = float(z)

    # Ignore parked cars
    if z <= 0:
        continue

    # Find the car's grid cell
    gx = math.floor(x / 10)
    gy = math.floor(y / 10)
    gz = math.floor(z / 10)

    # Include neighboring cells
    for dx in range(-1, 2):
        for dy in range(-1, 2):
            for dz in range(-1, 2):

                key = f"{timestamp},{gx+dx},{gy+dy},{gz+dz}"

                value = f"{vin},{x},{y},{z}"

                print(f"{key}\t{value}")