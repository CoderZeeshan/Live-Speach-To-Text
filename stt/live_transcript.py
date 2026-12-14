class LiveTranscript:

    def __init__(self):
        self.current_text = ""

    def update(self, partial_text):
        """
        Update the live transcript with the
        latest Whisper hypothesis.

        Partial text is provisional.
        It can be completely replaced.
        """

        partial_text = partial_text.strip()

        if not partial_text:
            return self.current_text

        self.current_text = partial_text

        return self.current_text

    def finalize(self, final_text):
        """
        Replace the provisional live transcript
        with the authoritative final transcript.
        """

        final_text = final_text.strip()

        self.current_text = final_text

        return self.current_text

    def reset(self):
        self.current_text = ""