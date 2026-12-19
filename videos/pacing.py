"""Editorial timing, independent of the graphics or speech packages.

All indices are one-based, as printed on the video. These are authored cues,
not estimates of how interested a viewer actually is.
"""


def validate(key, beats, count):
    if set(beats) != {"ask", "turn", "peak", "close"}:
        raise ValueError(f"{key}: missing narrative beats")
    peak = beats["peak"]
    if not (2 < peak < beats["close"] == count):
        raise ValueError(f"{key}: check the main reveal and ending")
    for kind in ("turn", "ask"):
        steps = beats[kind]
        if (not steps or steps != sorted(set(steps))
                or any(not 1 <= step < peak for step in steps)):
            raise ValueError(f"{key}: invalid {kind} cue")
    if set(beats["ask"]) & set(beats["turn"]):
        raise ValueError(f"{key}: allow time to guess before revealing")


def rhythm(beats, step, text):
    """Lead-in and tail in frames at 24 Hz. Let switching and thinking feel different."""
    if step in beats["ask"]:
        # Simple choices need less silence than a calculation; no timed input required.
        return (4 if step == 1 else 2, 54 if len(text) > 22 else 43)
    if step == beats["peak"]:
        return 6, 25
    if step == beats["close"]:
        return 3, 37
    if step in beats["turn"]:
        return 3, 18
    if step == 1:
        return 3, 12
    return 2, 14 if text.endswith("？") else 9
