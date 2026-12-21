import time
import json

from analysis.text_analysis import sentence_length_statistics

filename = "sample_texts/PrideAndPrejudice.txt"

start_time = time.perf_counter()

results = sentence_length_statistics(filename)

elapsed_ms = (time.perf_counter() - start_time) * 1000

print(f"File: {filename}")
print("-" * 50)

print(json.dumps(results, indent=4))

print("-" * 50)
print(f"Execution time: {elapsed_ms:.3f} ms")