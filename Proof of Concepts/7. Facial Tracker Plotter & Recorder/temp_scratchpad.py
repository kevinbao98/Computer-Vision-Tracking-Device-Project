import time

# 1. Capture the start time immediately when the program begins
start_time = time.perf_counter()
print(f"Program started at: {start_time:.4f} seconds")
# --- Your program code runs here ---
time.sleep(1.5)  # Simulating work
print(f"Checkpoint 1: {time.perf_counter() - start_time:.2f} seconds elapsed")

time.sleep(2.0)  # Simulating more work
# ------------------------------------

# 2. Calculate total elapsed time at the end (or inside a loop)
elapsed_time = time.perf_counter() - start_time
print(f"Total runtime: {elapsed_time:.4f} seconds")