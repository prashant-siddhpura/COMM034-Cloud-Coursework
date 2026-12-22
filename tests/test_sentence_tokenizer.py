import unittest

from analysis.sentence_tokenizer import (
    corrected_sentence_tokenize
)


class TestSentenceTokenizer(unittest.TestCase):

    def test_question_attribution(self):
        text = '"How are you?" she asked.'

        expected = [
            '"How are you?" she asked.'
        ]

        self.assertEqual(
            corrected_sentence_tokenize(text),
            expected
        )

    def test_exclamation_attribution(self):
        text = '"Stop!" he shouted.'

        expected = [
            '"Stop!" he shouted.'
        ]

        self.assertEqual(
            corrected_sentence_tokenize(text),
            expected
        )

    def test_inverted_attribution(self):
        text = '"What happened?" asked he.'

        expected = [
            '"What happened?" asked he.'
        ]

        self.assertEqual(
            corrected_sentence_tokenize(text),
            expected
        )

    def test_curly_quotes(self):
        text = '“Where are you going?” she asked.'

        expected = [
            '“Where are you going?” she asked.'
        ]

        self.assertEqual(
            corrected_sentence_tokenize(text),
            expected
        )

    def test_independent_sentences(self):
        text = '"Are you ready?" He opened the door.'

        expected = [
            '"Are you ready?"',
            'He opened the door.'
        ]

        self.assertEqual(
            corrected_sentence_tokenize(text),
            expected
        )

    def test_lowercase_independent_sentence(self):
        text = '"Stop!" she walked away.'

        expected = [
            '"Stop!"',
            'she walked away.'
        ]

        self.assertEqual(
            corrected_sentence_tokenize(text),
            expected
        )

    def test_abbreviation(self):
        text = "Mr. Darcy entered the room. Elizabeth smiled."

        expected = [
            "Mr. Darcy entered the room.",
            "Elizabeth smiled."
        ]

        self.assertEqual(
            corrected_sentence_tokenize(text),
            expected
        )

    def test_decimal_number(self):
        text = "The price was £10.50. He paid immediately."

        expected = [
            "The price was £10.50.",
            "He paid immediately."
        ]

        self.assertEqual(
            corrected_sentence_tokenize(text),
            expected
        )

    def test_mixed_dialogue(self):
        text = '"Where are you going?" she asked. He looked at her.'

        expected = [
            '"Where are you going?" she asked.',
            "He looked at her."
        ]

        self.assertEqual(
            corrected_sentence_tokenize(text),
            expected
        )

    def test_empty_text(self):
        self.assertEqual(
            corrected_sentence_tokenize(""),
            []
        )

    def test_whitespace_only(self):
        self.assertEqual(
            corrected_sentence_tokenize("   \n\t  "),
            []
        )

    def test_long_sentence_preservation(self):
        text = "word " * 10000 + "end."

        self.assertEqual(
            corrected_sentence_tokenize(text),
            [text]
        )

    def test_normal_sentences(self):
        text = "Python is powerful. Cloud computing is scalable."

        expected = [
            "Python is powerful.",
            "Cloud computing is scalable."
        ]

        self.assertEqual(
            corrected_sentence_tokenize(text),
            expected
        )

    def test_unquoted_question(self):
        text = "Are you ready? She opened the door."

        expected = [
            "Are you ready?",
            "She opened the door."
        ]

        self.assertEqual(
            corrected_sentence_tokenize(text),
            expected
        )

    def test_uppercase_speech_verb(self):
        text = '"Stop!" He shouted again.'

        expected = [
            '"Stop!"',
            "He shouted again."
        ]

        self.assertEqual(
            corrected_sentence_tokenize(text),
            expected
        )


if __name__ == "__main__":
    unittest.main()