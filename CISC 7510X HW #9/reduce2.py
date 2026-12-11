import sys
from itertools import groupby

def get_key(line):
    return line.split("\t", 1)[0]

for pair, records in groupby(sys.stdin, get_key):

    timestamps = sorted(set(
        int(line.strip().split("\t")[1])
        for line in records
    ))

    start = timestamps[0]
    previous = start

    for t in timestamps[1:]:

        if t - previous != 10:
            if previous - start > 1000:
                print(f"{pair}\t{start},{previous},{previous-start}")

            start = t

        previous = t

    if previous - start > 1000:
        print(f"{pair}\t{start},{previous},{previous-start}")