"""Shared helpers for the Pixar-3D story scripts (episodes 3-10): voice + timing only, the picture is three.js."""


def sc(id, *parts, tail=0.35, sfx=(), quiet=False):
    """parts: (speaker, [sentence, ...], pause_before)."""
    return dict(id=id, parts=[(spk, [(line, "") for line in lines], pause) for spk, lines, pause in parts],
                tail=tail, sfx=list(sfx), quiet=quiet)


F_NARR = dict(voice="en-US-AvaNeural", rate="+2%", pitch="+0Hz")
F_YOUNG = dict(voice="en-US-EmmaMultilingualNeural", rate="+2%", pitch="+0Hz")
M_NARR = dict(voice="en-US-AndrewMultilingualNeural", rate="+2%", pitch="+0Hz")
M_YOUNG = dict(voice="en-US-BrianMultilingualNeural", rate="-2%", pitch="+0Hz")
OLD_W = dict(voice="en-US-JennyNeural", rate="-12%", pitch="-6Hz")
OLD_M = dict(voice="en-US-ChristopherNeural", rate="-10%", pitch="-4Hz")
