# tools/invariance

Two builds are right when they deliver the same; no timing is judged.

| Entry | What it is |
| --- | --- |
| `equal.py` | a build against the recorded reference build: peer, library-call and wire scenarios |
| `run.py` | the original build against the current one, alone and beside an idle instance |
| `driver.cc` | the seeded two-context scenarios `equal.py` builds against each side |
| `tap.c` | preloaded tap of `run.py`; the product is not touched |
