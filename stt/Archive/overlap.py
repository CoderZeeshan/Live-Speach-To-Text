import re


def normalize_word(word):
    return re.sub(
        r"[^\w]",
        "",
        word.lower()
    )


def words_match(a, b):

    a = normalize_word(a)
    b = normalize_word(b)

    return a == b


def find_overlap(old, new):

    old_words = old.split()
    new_words = new.split()

    max_size = min(
        len(old_words),
        len(new_words)
    )

    for size in range(
        max_size,
        0,
        -1
    ):

        old_part = old_words[-size:]
        new_part = new_words[:size]

        if all(
            words_match(a, b)
            for a, b in zip(
                old_part,
                new_part
            )
        ):
            return size

    return 0