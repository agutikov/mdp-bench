# tools/bench/validate

Known-answer checks that the harness measures what it claims.

| Entry | What it is |
| --- | --- |
| `validate.py` | runs the checks by name |
| `vlib.py` | what the checks and their test share |
| `netem_readback.py` | does `netem` loss read back as configured (needs root) |
| `sweeps/` | the sweep files of the checks (data) |
