from whisper_engine import transcribe

import time
import numpy as np


# ============================================================
# VAD SETTINGS
# ============================================================

THRESHOLD = 170

# Audio:
# 16,000 samples/sec
# 1,024 samples/chunk
# = 64 ms/chunk
#
# 20 chunks = approximately 1.28 seconds
# of continuous silence before speech ends.
SILENCE_CHUNKS = 20


# ============================================================
# VAD CONSUMER
# ============================================================

def vad_consumer(shared_buffer):

    # Complete audio for the current speech turn
    utterance_chunks = []

    # VAD state
    speaking = False
    silence_count = 0

    while True:

        # ====================================================
        # GET AUDIO
        # ====================================================

        data = shared_buffer.get()

        if data is None:

            print("VAD stopping...")
            break

        # ====================================================
        # CONVERT AUDIO TO FLOAT
        # ====================================================

        audio_chunk = np.frombuffer(
            data,
            dtype=np.int16
        ).astype(np.float32)

        # ====================================================
        # CALCULATE RMS
        # ====================================================

        rms = np.sqrt(
            np.mean(
                np.square(audio_chunk)
            )
        )

        # ====================================================
        # SPEECH
        # ====================================================

        if rms > THRESHOLD:

            # New speech turn
            if not speaking:

                print("Speech started")

                speaking = True
                silence_count = 0

            # Person is speaking again,
            # so reset silence counter.
            silence_count = 0

            # Store speech audio
            utterance_chunks.append(data)

        # ====================================================
        # SILENCE
        # ====================================================

        else:

            if speaking:

                silence_count += 1

                print(
                    "silence",
                    silence_count
                )

                # =================================================
                # SPEECH END
                # =================================================

                if silence_count >= SILENCE_CHUNKS:

                    print("Speech ended")

                    # ---------------------------------------------
                    # Make sure we actually have audio
                    # ---------------------------------------------

                    if not utterance_chunks:

                        speaking = False
                        silence_count = 0
                        continue

                    # ---------------------------------------------
                    # Combine complete utterance
                    # ---------------------------------------------

                    raw_audio = b"".join(
                        utterance_chunks
                    )

                    audio_data = np.frombuffer(
                        raw_audio,
                        dtype=np.int16
                    ).astype(np.float32) / 32768.0

                    # ---------------------------------------------
                    # FINAL WHISPER
                    # ---------------------------------------------

                    print("Processing final...")

                    start = time.time()

                    final_text = transcribe(
                        audio_data,
                        is_final=True
                    )

                    end = time.time()

                    # ---------------------------------------------
                    # RESULT
                    # ---------------------------------------------

                    print()
                    print("=" * 60)
                    print("FINAL TRANSCRIPT")
                    print("=" * 60)
                    print(final_text)
                    print("=" * 60)

                    print(
                        "Final Whisper processing time:",
                        round(end - start, 3),
                        "seconds"
                    )

                    # ---------------------------------------------
                    # RESET FOR NEXT TURN
                    # ---------------------------------------------

                    utterance_chunks.clear()

                    speaking = False
                    silence_count = 0

                    print()
                    print("Ready for next speech...")
                    print()

        # ====================================================
        # CONTINUE
        # ====================================================