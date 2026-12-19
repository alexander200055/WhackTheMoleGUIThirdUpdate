## ✨ What's New: Golden Mole Mechanic (`menu.py`)

To make gameplay more dynamic, a rare **Golden Mole (`"G"`)** has been introduced alongside regular moles (`"T"`). Below is a line-by-line breakdown of how it works:

### 1. State Tracking with a Dictionary
* **`buche_occupate = {}`**: Replaced the previous `set()` with a dictionary mapping active `(row, col)` coordinates to the mole type (`"normal"` or `"golden"`). This allows both background threads and click handlers to know which kind of mole occupies a hole.

### 2. Spawning & Uniqueness Logic (`ciclo_talpa`)
* **`dorata_presente = "golden" in buche_occupate.values()`**: Inside the `with lock:` block, the worker checks if a Golden Mole is already active on the board, guaranteeing that **at most one Golden Mole** appears at any given time.
* **`if not dorata_presente and random.random() < 0.25:`**: Gives each spawn a **25% probability** of becoming a `"golden"` mole when none is currently visible.
* **`buche_occupate[buca] = tipo_talpa`**: Reserves the chosen hole and stores its assigned mole type atomically before releasing the lock.
* **Shorter Visibility Window**:
  * **`if tipo_talpa == "golden": time.sleep(random.uniform(0.5, 1.0))`**: Golden Moles stay visible for only **0.5 to 1.0 seconds**, requiring faster player reflexes.
  * **`else: time.sleep(random.uniform(0.9, 1.8))`**: Regular moles remain visible for **0.9 to 1.8 seconds**.

### 3. Visual Differentiation (`mostra_talpa`)
* **`contenitore.after(0, lambda r=r, c=c, t=tipo_talpa: mostra_talpa(r, c, t))`**: Passes the mole type (`t`) safely to the Tkinter main thread.
* **`if tipo_talpa == "golden":`**: Styles the button with a bright gold/amber background (`#fab387`) and `"G"` label, distinguishing it from regular moles (`"T"` on `#f9e2af`).

### 4. Hit Detection (`buca_cliccata`)
* **`tipo_talpa = buche_occupate.pop((riga, colonna))`**: Atomically removes the mole from `buche_occupate` upon a valid click and retrieves its type (`"golden"` vs `"normal"`) to award bonus points (`+5` vs `+1`).
