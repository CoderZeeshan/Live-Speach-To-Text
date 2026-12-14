import re


def normalize_word(word):
    return re.sub(r"[^\w]", "", word.lower())


def words_match(a, b):
    return normalize_word(a) == normalize_word(b)


def find_best_overlap(a, b):
    """
    Find the largest suffix of a that matches
    the prefix of b.
    """

    max_size = min(len(a), len(b))

    for size in range(max_size, 0, -1):

        if all(
            words_match(x, y)
            for x, y in zip(
                a[-size:],
                b[:size]
            )
        ):
            return size

    return 0


class TranscriptReconstructor:

    def __init__(self, stability_count=2):

        self.stability_count = stability_count

        self.stable_text = []

        self.previous_words = []

        self.candidate_words = []
        self.candidate_count = 0

    def update(self, whisper_text):

        whisper_text = whisper_text.strip()

        if not whisper_text:
            return self.get_stable_text()

        current_words = whisper_text.split()

        # First hypothesis
        if not self.previous_words:

            self.previous_words = current_words

            return self.get_stable_text()

        # ------------------------------------------------
        # Find overlap between previous and current
        # ------------------------------------------------

        overlap = find_best_overlap(
            self.previous_words,
            current_words
        )

        if overlap > 0:

            new_words = current_words[overlap:]

        else:

            new_words = current_words

        # ------------------------------------------------
        # Candidate stability
        # ------------------------------------------------

        if new_words:

            if self.candidate_words and self.words_equal(
                self.candidate_words,
                new_words
            ):

                self.candidate_count += 1

            else:

                self.candidate_words = new_words
                self.candidate_count = 1

            # Commit only after repeated confirmation
            if self.candidate_count >= self.stability_count:

                self.stable_text.extend(
                    self.candidate_words
                )

                self.candidate_words = []
                self.candidate_count = 0

        self.previous_words = current_words

        return self.get_stable_text()

    def words_equal(self, a, b):

        if len(a) != len(b):
            return False

        return all(
            words_match(x, y)
            for x, y in zip(a, b)
        )

    def get_stable_text(self):

        return " ".join(
            self.stable_text
        )

    def finalize(self, final_text):

        final_text = final_text.strip()

        if final_text:

            self.stable_text = final_text.split()

        return final_text

    def reset(self):

        self.stable_text = []

        self.previous_words = []

        self.candidate_words = []
        self.candidate_count = 0