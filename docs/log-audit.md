# Log audit rules

A tower has a data problem if its log in `data/logs` shows any of:

1. a battery reading that differs **more than 25** points from the previous battery reading
2. a battery value below 0 or above 100
3. a line whose time is earlier than the line before it
4. the exact same line twice
5. **more than 1 hour** between two lines in a row, or a last line more than 1 hour before
   2026-12-04 00:00 UTC
