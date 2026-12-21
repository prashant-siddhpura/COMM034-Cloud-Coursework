import statistics

sentence_lengths = [4, 5, 5, 3]

mean_length = statistics.mean(sentence_lengths)
median_length = statistics.median(sentence_lengths)

population_sd = statistics.pstdev(sentence_lengths)
sample_sd = statistics.stdev(sentence_lengths)

print(f"Sentence lengths: {sentence_lengths}")
print(f"Total sentences: {len(sentence_lengths)}")
print(f"Mean: {mean_length:.4f}")
print(f"Median: {median_length:.4f}")
print(f"Population SD: {population_sd:.4f}")
print(f"Sample SD: {sample_sd:.4f}")