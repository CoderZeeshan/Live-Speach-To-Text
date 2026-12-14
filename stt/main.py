import queue
import threading
import time

from audio import create_audio_stream
from streaming import producer
from vad import vad_consumer


# --------------------------------
# Create microphone
# --------------------------------

audio, stream = create_audio_stream()

print("Recording...")


# --------------------------------
# Create shared queue
# --------------------------------

shared_buffer = queue.Queue()


# --------------------------------
# Stop signal
# --------------------------------

stop_event = threading.Event()


# --------------------------------
# Producer thread
# --------------------------------

producer_thread = threading.Thread(
    target=producer,
    args=(
        shared_buffer,
        stream,
        stop_event
    )
)


# --------------------------------
# VAD thread
# --------------------------------

vad_thread = threading.Thread(
    target=vad_consumer,
    args=(
        shared_buffer,
    )
)


# --------------------------------
# Start threads
# --------------------------------

producer_thread.start()
vad_thread.start()


# --------------------------------
# Keep program running
# --------------------------------

try:

    while True:
        time.sleep(0.1)

except KeyboardInterrupt:

    print("\nStopping...")

    stop_event.set()


# --------------------------------
# Wait for producer
# --------------------------------

producer_thread.join()


# --------------------------------
# Wait for VAD
# --------------------------------

vad_thread.join()


# --------------------------------
# Cleanup microphone
# --------------------------------

stream.stop_stream()
stream.close()

audio.terminate()

print("Recording stopped.")