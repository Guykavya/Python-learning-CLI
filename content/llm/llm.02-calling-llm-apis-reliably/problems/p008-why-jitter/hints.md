## Hint 1

With no jitter, each client waits exactly its ceiling after every failed attempt. What are the ceilings for attempts 1, 2 and 3 with the base in the statement? Build one row per client: its start time, then the arrival time after each wait (start plus the waits so far).

## Hint 2

How does `int()` turn an arrival time such as 3.4 into a slot number? Do clients whose start times differ by less than a second land in the same slot or in different ones? Count the arrivals per slot, then ask what the busiest slot and the number of slots used tell you about collisions.
