from audio import CHUNK


def producer(shared_buffer, stream, stop_event):

    while not stop_event.is_set():

        data = stream.read(
            CHUNK,
            exception_on_overflow=False
        )

        shared_buffer.put(data)

    # Tell the consumer that streaming has stopped
    shared_buffer.put(None)