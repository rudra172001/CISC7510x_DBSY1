                      # Flying Car Violation Detection — Hadoop MapReduce

Finds flying cars that stay within 10 feet of another car while airborne (`z > 0`)
for more than 1 continuous second. It runs as two Hadoop Streaming (Python) MapReduce
jobs over a `cars` dataset.

                                                    ## Files


| File | Purpose |
|------|---------|
| `datagen.py` | Generates synthetic test data |
| `map.py`, `reduce.py` | Job 1 — find close pairs at each timestamp |
| `reduce2.py` | Job 2 — find continuous violations |
| `cars.csv` | Input data (`VIN,timestamp,x,y,z`) |

                                               ## Requirements

- Hadoop with HDFS and YARN running (a single node is fine)
- Python 3.8 or newer
- The Hadoop Streaming JAR (ships with Hadoop)

Set the JAR path once so the commands below work on any machine:

```bash
STREAMING_JAR=$(find / -name 'hadoop-streaming*.jar' 2>/dev/null | head -1)
```

                                              ## Input format

CSV, no header: `VIN,timestamp,x,y,z`. Timestamps are in milliseconds, coordinates in
feet. A row with `z <= 0` is a parked car and is ignored.

                                            ## 1. Generate the data (optional)

Skip this if you already have `cars.csv`.

```bash
python3 datagen.py
```

This writes `cars.csv` with 20,000 cars logging 1,000 ticks each (20 million rows).

                                              ## 2. Load the data into HDFS

```bash
hdfs dfs -mkdir -p /use/hive/warehouse/cars
hdfs dfs -put -f cars.csv /use/hive/warehouse/cars/
```

                                              ## 3. Job 1 — close pairs

```bash
hadoop jar "$STREAMING_JAR" \
  -files map.py,reduce.py \
  -mapper "python3 map.py" \
  -reducer "python3 reduce.py" \
  -input /use/hive/warehouse/cars \
  -output /hw9/pairs
```

The mapper drops parked cars and places each car into a 10-foot grid cell, emitting it
to its own cell and the 26 neighboring cells. The reducer compares only cars that share
a cell, checks the distance, and emits each close pair per timestamp.

                                      ## 4. Job 2 — continuous violations

```bash
hadoop jar "$STREAMING_JAR" \
  -files reduce2.py \
  -mapper /bin/cat \
  -reducer "python3 reduce2.py" \
  -input /hw9/pairs \
  -output /hw9/violations
```

The reducer groups by car pair, sorts the timestamps, and flags any unbroken run longer
than 1,000 ms.

                                      ## 5. Pull out the unique violators

```bash
hdfs dfs -getmerge /hw9/violations/part-* violations.txt
awk -F '[,\t]' '{print $1; print $2}' violations.txt | sort -u > violators.txt
```

                                                    ## Output

- **pairs** — `VIN1,VIN2 <tab> timestamp`
- **violations** — `VIN1,VIN2 <tab> start,end,duration` (milliseconds)
- **violators** — one VIN per line

                                                  ## Notes

- If Hadoop says the output directory already exists, use a new one or delete the old.
- On the 20-million-row test set, Job 1 produces 101,117 close-pair observations,
  Job 2 produces 101 violation intervals, and there are 202 unique violators.
