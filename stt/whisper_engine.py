import whisper
import torch
import re

MODEL_SIZE = "small"

device = "cuda" if torch.cuda.is_available() else "cpu"
model = whisper.load_model(MODEL_SIZE, device=device)

FORCED_LANGUAGE = "hi"


def clean_text(text):
    if not text:
        return ""

    text = text.replace("\ufffd", "")
    text = re.sub(r"\s+", " ", text).strip()

    # Remove extreme repeated characters
    text = re.sub(r"(.)\1{5,}", r"\1", text)

    # Remove immediately repeated words
    words = text.split()
    cleaned_words = []

    for word in words:
        if not cleaned_words or word != cleaned_words[-1]:
            cleaned_words.append(word)

    return " ".join(cleaned_words).strip()


def transcribe(audio_data, is_final=False):

    if audio_data is None or len(audio_data) == 0:
        return ""

    audio = whisper.pad_or_trim(audio_data)

    # ==========================================
    # LIVE PARTIAL
    # ==========================================
    if not is_final:

        mel = whisper.log_mel_spectrogram(
            audio,
            n_mels=model.dims.n_mels
        ).to(model.device)

        options = whisper.DecodingOptions(
            language=FORCED_LANGUAGE,
            task="transcribe",
            temperature=0,
            fp16=torch.cuda.is_available(),
        )

        result = whisper.decode(
            model,
            mel,
            options
        )

        return clean_text(result.text)


    # ==========================================
    # FINAL TRANSCRIPTION
    # ==========================================
    result = model.transcribe(
        audio,
        language=FORCED_LANGUAGE,
        task="transcribe",
        temperature=0,
        beam_size=1,
        condition_on_previous_text=False,
        no_speech_threshold=0.6,
        fp16=torch.cuda.is_available(),
        verbose=False,
    )

    text = clean_text(result["text"])

    print()
    print("=" * 60)
    print("[Whisper] FINAL TRANSCRIPT")
    print("=" * 60)
    print(text)
    print("=" * 60)
    print()

    return text