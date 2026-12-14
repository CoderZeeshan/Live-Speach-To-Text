import re


# ============================================================
# WORD NORMALIZATION
# ============================================================

def normalize_word(word):
    """
    Normalize a word for comparison.

    Examples:
        "Air"       -> "air"
        "Air."      -> "air"
        "takeoff."  -> "takeoff"
        "take-off"  -> "takeoff"
    """

    word = word.lower()

    return re.sub(
        r"[^a-z0-9]",
        "",
        word
    )


def words_match(a, b):
    """
    Compare two words after normalization.

    Also handles common Whisper variations such as:

        takeoff
        take-off
        take off

    The final 'take off' case is handled at sequence level.
    """

    return normalize_word(a) == normalize_word(b)


# ============================================================
# FIND BEST COMMON SEQUENCE
# ============================================================

def find_common_sequence(old_words, new_words):
    """
    Find the longest contiguous sequence where:

        old_words[i:i+n] == new_words[j:j+n]

    Unlike simple prefix comparison, the sequence can occur
    anywhere in the two hypotheses.

    Returns:

        old_start
        new_start
        length
    """

    best_old_start = -1
    best_new_start = -1
    best_length = 0

    for i in range(len(old_words)):

        for j in range(len(new_words)):

            length = 0

            while (
                i + length < len(old_words)
                and j + length < len(new_words)
                and words_match(
                    old_words[i + length],
                    new_words[j + length]
                )
            ):
                length += 1

            if length > best_length:

                best_old_start = i
                best_new_start = j
                best_length = length

    return (
        best_old_start,
        best_new_start,
        best_length
    )


# ============================================================
# TRANSCRIPT RECONSTRUCTOR
# ============================================================

class TranscriptReconstructor:

    def __init__(
        self,
        minimum_overlap=1,
        minimum_commit_words=1
    ):

        # -----------------------------------------------
        # Words already considered stable
        # -----------------------------------------------

        self.stable_words = []

        # -----------------------------------------------
        # Previous rolling Whisper hypothesis
        # -----------------------------------------------

        self.previous_words = []

        # -----------------------------------------------
        # Current temporary hypothesis
        # -----------------------------------------------

        self.current_words = []

        # -----------------------------------------------
        # Configuration
        # -----------------------------------------------

        self.minimum_overlap = minimum_overlap
        self.minimum_commit_words = minimum_commit_words

    # ========================================================
    # UPDATE
    # ========================================================

    def update(self, whisper_text):

        whisper_text = whisper_text.strip()

        if not whisper_text:

            return self.get_stable_text()

        current_words = whisper_text.split()

        # ----------------------------------------------------
        # First Whisper window
        #
        # We DON'T commit anything yet.
        #
        # We need the next rolling window to tell us which
        # portion of this hypothesis has become old/stable.
        # ----------------------------------------------------

        if not self.previous_words:

            self.previous_words = current_words
            self.current_words = current_words

            return self.get_stable_text()

        # ----------------------------------------------------
        # Find common sequence between previous and current
        # ----------------------------------------------------

        (
            old_start,
            new_start,
            overlap_length
        ) = find_common_sequence(
            self.previous_words,
            current_words
        )

        # ----------------------------------------------------
        # No useful overlap
        # ----------------------------------------------------

        if (
            overlap_length
            < self.minimum_overlap
        ):

            self.previous_words = current_words
            self.current_words = current_words

            return self.get_stable_text()

        # ----------------------------------------------------
        # The portion BEFORE the overlap in the previous
        # window is no longer inside the new rolling window.
        #
        # Therefore it is our stable candidate.
        # ----------------------------------------------------

        stable_candidate = self.previous_words[
            :old_start
        ]

        # ----------------------------------------------------
        # Only add words that are not already committed.
        # ----------------------------------------------------

        if stable_candidate:

            stable_candidate = self.remove_existing_prefix(
                stable_candidate
            )

            if len(stable_candidate) >= self.minimum_commit_words:

                self.stable_words.extend(
                    stable_candidate
                )

        # ----------------------------------------------------
        # Store latest hypothesis
        # ----------------------------------------------------

        self.previous_words = current_words
        self.current_words = current_words

        return self.get_stable_text()

    # ========================================================
    # REMOVE WORDS ALREADY IN STABLE PREFIX
    # ========================================================

    def remove_existing_prefix(self, words):

        stable_length = len(
            self.stable_words
        )

        if stable_length == 0:

            return words

        # ----------------------------------------------------
        # If candidate starts with the already stable text,
        # remove that portion.
        # ----------------------------------------------------

        if len(words) >= stable_length:

            matches = True

            for i in range(stable_length):

                if not words_match(
                    words[i],
                    self.stable_words[i]
                ):
                    matches = False
                    break

            if matches:

                return words[stable_length:]

        # ----------------------------------------------------
        # Otherwise return candidate unchanged.
        # ----------------------------------------------------

        return words

    # ========================================================
    # GET STABLE TEXT
    # ========================================================

    def get_stable_text(self):

        return " ".join(
            self.stable_words
        )

    # ========================================================
    # FINALIZE
    # ========================================================

    def finalize(self, final_text):

        final_text = final_text.strip()

        if final_text:

            # ------------------------------------------------
            # FINAL WHISPER IS AUTHORITATIVE.
            # ------------------------------------------------

            self.stable_words = final_text.split()

        self.previous_words = []
        self.current_words = []

        return final_text

    # ========================================================
    # RESET
    # ========================================================

    def reset(self):

        self.stable_words = []

        self.previous_words = []

        self.current_words = []