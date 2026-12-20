import time
from analysis.text_analysis import word_frequency

filename = "sample_texts/PrideAndPrejudice.txt"

# Record starting time
start_time = time.perf_counter()

# Perform word frequency analysis
result = word_frequency(filename)

# Record finishing time
end_time = time.perf_counter()

# Display results
print(f"File: {filename}")
print(f"Total results: {len(result)}")
print("-" * 35)

for rank, (word, count) in enumerate(result, start=1):
    print(f"{rank:2}. {word:<20} {count}")

print("-" * 35)
print(f"Execution time: {end_time - start_time:.6f} seconds")