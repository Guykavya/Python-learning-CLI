## Hint 1

Keep three small tables on paper: `wanted`, `locked`, `installed`. After every line of the program,
update only the tables that the method really changes. Which of the three does `p.sync()` change? Which
one does a direct assignment such as `p.wanted["requests"] = 6` change?

## Hint 2

```
line 1: wanted {requests:2}   locked {requests:5}   installed {requests:5}
NEWEST["requests"] = 6        -> nothing in the three tables changes (a new release exists, no lock ran)
add six: lock() keeps requests 5 because 5 >= 2 ("lock is stable"); six has no old version -> NEWEST 3
wanted["requests"] = 6 by hand, then sync(): sync copies locked -> installed, locked is still 5
lock(): old 5 >= 6 is False -> take NEWEST 6.  installed is still 5 until the next sync()
```

Line 8 prints three dicts after the last package is removed: what is left in each?
