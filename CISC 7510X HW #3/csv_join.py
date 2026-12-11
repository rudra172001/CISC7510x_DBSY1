
import sys
import csv

CHUNK_SIZE = 10000


def nested_join(file1, file2, column, writer):
    with open(file1, newline="") as f1:
        for row1 in csv.reader(f1):
            with open(file2, newline="") as f2:
                for row2 in csv.reader(f2):
                    if row1[column] == row2[column]:
                        writer.writerow(
                            row1 + row2[:column] + row2[column + 1:]
                        )


def hash_join(file1, file2, column, writer):
    with open(file2, newline="") as f2:
        reader = csv.reader(f2)

        while True:
            data = {}
            count = 0

            for row in reader:
                key = row[column]
                if key not in data:
                    data[key] = []

                data[key].append(
                    row[:column] + row[column + 1:]
                )
                count += 1

                if count >= CHUNK_SIZE:
                    break

            if count == 0:
                break

            with open(file1, newline="") as f1:
                for row in csv.reader(f1):
                    if row[column] in data:
                        for match in data[row[column]]:
                            writer.writerow(row + match)


def main():
    if len(sys.argv) not in (4, 5):
        print(
            "Usage: python3 csv_join.py "
            "file1.csv file2.csv nested|hash [column]",
            file=sys.stderr
        )
        sys.exit(1)

    file1 = sys.argv[1]
    file2 = sys.argv[2]
    algorithm = sys.argv[3].lower()

    try:
        column = int(sys.argv[4]) if len(sys.argv) == 5 else 0

        if column < 0:
            raise ValueError("Column cannot be negative")

        if algorithm not in ("nested", "hash"):
            raise ValueError("Algorithm must be nested or hash")

        writer = csv.writer(sys.stdout)

        if algorithm == "nested":
            nested_join(file1, file2, column, writer)
        else:
            hash_join(file1, file2, column, writer)

    except (ValueError, IndexError, OSError, csv.Error) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
