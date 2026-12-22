import unittest
import tempfile

from pathlib import Path

from analysis.text_analysis import (
    word_frequency,
    sentence_start_frequency,
    sentence_length_statistics
)


class TestTextAnalysis(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

        self.filepath = (
            Path(self.temp_dir.name) / "test_input.txt"
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def write_text(self, text):
        self.filepath.write_text(
            text,
            encoding="utf-8"
        )

        return self.filepath

    # =====================================
    # Function 1: Word Frequency
    # =====================================

    def test_word_frequency(self):

        file = self.write_text(
            "Cloud cloud CLOUD computing computing Python."
        )

        self.assertEqual(
            word_frequency(file),
            [
                ("cloud", 3),
                ("computing", 2),
                ("python", 1)
            ]
        )

    def test_stopword_removal(self):

        file = self.write_text(
            "The cloud is powerful and the cloud is scalable."
        )

        self.assertEqual(
            word_frequency(file),
            [
                ("cloud", 2),
                ("powerful", 1),
                ("scalable", 1)
            ]
        )

    def test_all_stopwords(self):

        file = self.write_text(
            "The and is a an of to."
        )

        self.assertEqual(word_frequency(file), [])

    def test_word_frequency_limit(self):

        words = [
            "word" + chr(97 + i // 26) + chr(97 + i % 26)
            for i in range(60)
        ]

        file = self.write_text(" ".join(words))

        self.assertEqual(
            len(word_frequency(file)),
            50
        )

    def test_unicode_words(self):

        file = self.write_text(
            "Café café naïve."
        )

        self.assertEqual(
            word_frequency(file),
            [
                ("café", 2),
                ("naïve", 1)
            ]
        )

    # =====================================
    # Function 2: Sentence Start Frequency
    # =====================================

    def test_sentence_start_frequency(self):

        file = self.write_text(
            "The cloud is powerful. "
            "Python is useful. "
            "The cloud is scalable."
        )

        self.assertEqual(
            sentence_start_frequency(file),
            [
                ("the", 2),
                ("python", 1)
            ]
        )

    def test_sentence_start_abbreviation(self):

        file = self.write_text(
            "Mr. Darcy entered the room. Elizabeth smiled."
        )

        self.assertEqual(
            sentence_start_frequency(file),
            [
                ("mr", 1),
                ("elizabeth", 1)
            ]
        )

    def test_sentence_start_dialogue(self):

        file = self.write_text(
            '"How are you?" she asked. He smiled.'
        )

        self.assertEqual(
            sentence_start_frequency(file),
            [
                ("how", 1),
                ("he", 1)
            ]
        )

    def test_sentence_start_limit(self):

        words = [
            "Word" + chr(97 + i // 26) + chr(97 + i % 26)
            for i in range(40)
        ]

        file = self.write_text(
            " ".join(
                f"{word} appears here."
                for word in words
            )
        )

        self.assertEqual(
            len(sentence_start_frequency(file)),
            30
        )

    # =====================================
    # Function 3: Sentence Length Statistics
    # =====================================

    def test_sentence_length_statistics(self):

        file = self.write_text(
            "The cloud is powerful. "
            "Python is easy to learn. "
            "Cloud computing supports scalable applications. "
            "Developers build software."
        )

        result = sentence_length_statistics(file)

        self.assertEqual(result["sentence_count"], 4)
        self.assertEqual(result["total_words"], 17)

        self.assertAlmostEqual(result["mean"], 4.25)
        self.assertAlmostEqual(result["median"], 4.5)

        self.assertAlmostEqual(
            result["standard_deviation"],
            0.82915619758885
        )

    def test_single_word_sentence(self):

        file = self.write_text("Hello.")

        result = sentence_length_statistics(file)

        self.assertEqual(result["sentence_count"], 1)
        self.assertEqual(result["total_words"], 1)
        self.assertEqual(result["mean"], 1)
        self.assertEqual(result["median"], 1)
        self.assertEqual(result["standard_deviation"], 0)

    def test_dialogue_statistics(self):

        file = self.write_text(
            '"How are you?" she asked. He smiled.'
        )

        result = sentence_length_statistics(file)

        self.assertEqual(result["sentence_count"], 2)
        self.assertEqual(result["total_words"], 7)
        self.assertAlmostEqual(result["mean"], 3.5)
        self.assertAlmostEqual(result["median"], 3.5)

        self.assertAlmostEqual(
            result["standard_deviation"], 1.5
        )

    # =====================================
    # Shared Edge Cases
    # =====================================

    def check_empty_results(self, file):

        self.assertEqual(word_frequency(file), [])
        self.assertEqual(sentence_start_frequency(file), [])

        self.assertEqual(
            sentence_length_statistics(file),
            {
                "sentence_count": 0,
                "total_words": 0,
                "mean": None,
                "median": None,
                "standard_deviation": None
            }
        )

    def test_empty_file(self):

        file = self.write_text("")

        self.check_empty_results(file)

    def test_whitespace_only_file(self):

        file = self.write_text("   \n\t   ")

        self.check_empty_results(file)

    def test_punctuation_only_file(self):

        file = self.write_text("... !!! ???")

        self.check_empty_results(file)

    def test_missing_file(self):

        for function in (
            word_frequency,
            sentence_start_frequency,
            sentence_length_statistics
        ):

            with self.subTest(function=function.__name__):

                with self.assertRaises(FileNotFoundError):

                    function(self.filepath)


if __name__ == "__main__":
    unittest.main()