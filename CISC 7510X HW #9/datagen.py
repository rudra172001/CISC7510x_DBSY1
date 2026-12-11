import random
import math

def generate(out, cars=20000, steps=1000):
    rng = random.Random(42)
    fleet = []

    for i in range(cars):
        x = rng.uniform(30000, 900000)
        y = rng.uniform(10000, 80000)

        parked = rng.random() < 0.10
        z = 0 if parked else rng.uniform(100, 850)

        speed = 0 if parked else rng.uniform(450, 500) * 5280 / 3600
        angle = rng.uniform(0, 2 * math.pi)

        vx = speed * math.cos(angle)
        vy = speed * math.sin(angle)
        vz = 0 if parked else rng.uniform(-3, 3)

        fleet.append((x, y, z, vx, vy, vz))

    # Controlled test cases
    fleet[:6] = [
        (10000, 1000, 100, 700, 0, 0),
        (10000, 1005, 100, 700, 0, 0),
        (10000, 2000, 100, 700, 0, 0),
        (10000, 2005, 100, 700, 5, 0),
        (10000, 3000, 0, 0, 0, 0),
        (10000, 3000, 5, 0, 0, 0)
    ]

    # Randomly introduce close-following cars
    airborne = [i for i in range(6, cars)
                if fleet[i][2] > 0]

    selected = rng.sample(
        airborne, min(200, len(airborne) // 2 * 2)
    )

    for a, b in zip(selected[::2], selected[1::2]):
        x, y, z, vx, vy, vz = fleet[a]
        fleet[b] = (
            x, y + rng.uniform(2, 8), z, vx, vy, vz
        )

    # Generate records every 10 milliseconds
    for i, (x, y, z, vx, vy, vz) in enumerate(fleet, 1):
        vin = f"CAR{i:014d}"

        for tick in range(steps):
            t = tick / 100
            out.write(
                f"{vin},{tick*10:05d},"
                f"{x+vx*t:09.2f},"
                f"{y+vy*t:08.2f},"
                f"{z+vz*t:06.2f}\n"
            )

with open("cars.csv", "x") as out:
    generate(out)

print("Dataset generated successfully.")