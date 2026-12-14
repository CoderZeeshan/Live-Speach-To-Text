from reconstructor import TranscriptReconstructor


partials = [
    "Welcome to the Airlines Air India",
    "Airlines Air India. We are about to take off.",
    "We are about to take off. Please wait.",
    "takeoff please wear your seat belt",
    "your seat belt and be seated",
    "and be seated. Have a great day."
]


reconstructor = TranscriptReconstructor()


for text in partials:

    full = reconstructor.update(text)

    print("Whisper:", text)
    print("Full   :", full)
    print("-" * 50)