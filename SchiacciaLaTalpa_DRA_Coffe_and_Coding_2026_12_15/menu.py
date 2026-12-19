# Import Tkinter for building the graphical user interface
import tkinter as tk
# Import random to generate unpredictable spawn delays, durations, hole choices, and mole types
import random
# Import time so worker threads can pause/sleep independently
import time
# Import threading for thread synchronization (Lock)
import threading
# Import ThreadPoolExecutor to manage a pool of independent worker threads
from concurrent.futures import ThreadPoolExecutor

def avvia_schermata_gioco(contenitore, torna_al_menu):
    """Initializes and runs the active Whac-A-Mole game screen with normal and golden moles."""

    # Flag used to signal all worker threads when the game ends or the user exits
    gioco_attivo = True
    # Dictionary mapping active (row, col) coordinates to mole type: "normal" or "golden"
    buche_occupate = {}
    # Mutual exclusion lock to prevent race conditions when reading/writing buche_occupate
    lock = threading.Lock()

    # Create a pool of 3 independent worker threads (allows up to 3 moles at once)
    pool = ThreadPoolExecutor(max_workers=3)

    # Display the header label at the top of the game screen
    tk.Label(
        contenitore,
        text="Partita in corso!",
        font=("Courier", 20),
        fg="#a6e3a1",
        bg="#1e1e2e"
    ).pack(pady=15)

    # Create a dedicated sub-frame so we can use .grid() without conflicting with .pack()
    griglia_frame = tk.Frame(contenitore, bg="#1e1e2e")
    griglia_frame.pack(pady=10)

    # 2D list to store references to all 9 button widgets: bottoni[row][col]
    bottoni = []

    def buca_cliccata(riga, colonna):
        """Handles player clicks on a specific hole at (riga, colonna)."""
        # Acquire the lock before checking or modifying shared hole state
        with lock:
            # Verify if a mole is currently active in the clicked hole
            if (riga, colonna) in buche_occupate:
                # Pop the mole type ("normal" or "golden") and free the hole
                tipo_talpa = buche_occupate.pop((riga, colonna))

                if tipo_talpa == "golden":
                    print(f"PRESA TALPA DORATA in ({riga}, {colonna})! (+5 punti)")
                else:
                    print(f"Presa talpa normale in ({riga}, {colonna})! (+1 punto)")

                # Immediately reset the button back to an empty hole appearance
                bottoni[riga][colonna].config(text="🕳️", bg="#313244", fg="#cdd6f4")

    # Build the 3x3 grid of hole buttons
    for riga in range(3):
        fila_bottoni = []  # Temporary list for the current row's buttons
        for colonna in range(3):
            # Create an individual hole button
            btn = tk.Button(
                griglia_frame,
                text="🕳️",               # Default text representing an empty hole
                font=("Courier", 20, "bold"),
                width=5,
                height=2,
                bg="#313244",           # Dark background for empty hole
                fg="#cdd6f4",           # Light text color
                bd=0,                   # Remove default button border
                # Bind click event with default args (r=riga, c=colonna) to lock current coordinates
                command=lambda r=riga, c=colonna: buca_cliccata(r, c)
            )
            # Place the button in the grid at its corresponding row and column
            btn.grid(row=riga, column=colonna, padx=8, pady=8)
            fila_bottoni.append(btn)
        # Add the completed row of 3 buttons to the 2D matrix
        bottoni.append(fila_bottoni)

    def ciclo_talpa():
        """Lifecycle loop executed independently by each thread in the pool."""
        while gioco_attivo:
            # Wait a random interval before attempting to spawn a new mole
            time.sleep(random.uniform(0.5, 2.0))
            if not gioco_attivo:
                break

            # Determine whether this spawn will be a rare golden mole (20% chance) or normal (80%)
            # Also ensure at most one golden mole is on the board at any given time
            buca = None
            tipo_talpa = "normal"

            with lock:
                # Find all (row, col) coordinates not currently occupied
                libere = [
                    (r, c) for r in range(3) for c in range(3)
                    if (r, c) not in buche_occupate
                ]
                if libere:
                    buca = random.choice(libere)
                    # Check if a golden mole is already active on the board
                    dorata_presente = "golden" in buche_occupate.values()
                    if not dorata_presente and random.random() < 0.25:
                        tipo_talpa = "golden"
                    # Reserve the hole with the chosen mole type
                    buche_occupate[buca] = tipo_talpa

            # Proceed only if this thread successfully claimed a free hole
            if buca is not None:
                r, c = buca
                # Schedule UI update on Tkinter's main thread
                contenitore.after(0, lambda r=r, c=c, t=tipo_talpa: mostra_talpa(r, c, t))

                # Golden moles stay visible for a shorter time (faster reaction required)
                if tipo_talpa == "golden":
                    time.sleep(random.uniform(0.5, 1.0))
                else:
                    time.sleep(random.uniform(0.9, 1.8))

                # After the duration expires, hide the mole if the player hasn't hit it yet
                with lock:
                    if (r, c) in buche_occupate:
                        del buche_occupate[(r, c)]
                        if gioco_attivo:
                            contenitore.after(0, lambda r=r, c=c: nascondi_talpa(r, c))

    def mostra_talpa(r, c, tipo_talpa):
        """Updates a button on the main thread to display either a normal ('T') or golden ('G') mole."""
        if gioco_attivo and bottoni[r][c].winfo_exists():
            if tipo_talpa == "golden":
                # Gold/amber background and 'G' symbol for the rare golden mole
                bottoni[r][c].config(text="✨🦫 ✨", bg="#fab387", fg="#1e1e2e")
            else:
                # Soft yellow background and 'T' symbol for a regular mole
                bottoni[r][c].config(text="🦫", bg="#f9e2af", fg="#1e1e2e")

    def nascondi_talpa(r, c):
        """Resets a button on the main thread back to an empty hole ('o')."""
        if gioco_attivo and bottoni[r][c].winfo_exists():
            bottoni[r][c].config(text="🕳️", bg="#313244", fg="#cdd6f4")

    def esci_dal_gioco():
        """Cleanly stops all worker threads and returns to the main menu."""
        nonlocal gioco_attivo
        gioco_attivo = False         # Signal all thread loops to terminate
        pool.shutdown(wait=False)    # Shut down the thread pool without blocking the UI
        torna_al_menu()              # Navigate back to the main menu screen

    # Create and place the Back to Menu button at the bottom of the screen
    tk.Button(
        contenitore,
        text="TORNA AL MENU",
        font=("Courier", 12),
        command=esci_dal_gioco,
        bg="#313244",
        fg="#cdd6f4",
        bd=0,
        pady=8,
        padx=15
    ).pack(pady=20)

    # Submit 3 independent mole lifecycle tasks to the thread pool
    for _ in range(3):
        pool.submit(ciclo_talpa)
