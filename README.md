# tiny-River-canyon

- Small river canyon depth CLI by Eric Myers, Yogyakarta.
- Python 3.10+; standard library only.
- Input: UTF-8 CSV (with or without a BOM) with `name,rim_m,floor_m` columns. Elevations share one datum and use meters.
- Example CSV:

  ```csv
  name,rim_m,floor_m
  Bend,200,100
  Narrows,400,150
  ```

- Run: `python app.py profile.csv`
- Prints each section's depth and the deepest section; first section wins ties.
- Rejects empty profiles, blank names, non-finite elevations, and floors above rims.
- Test: `TZ=UTC python -m unittest -v`
