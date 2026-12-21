from analysis.text_analysis import sentence_start_frequency

filename = "tests/sample_sentence_start.txt"

results = sentence_start_frequency(filename)

for word, count in results:
    print(f"{word}: {count}")