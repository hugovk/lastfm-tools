#!/usr/bin/env python3
"""
Check what BBC radio station Apple Music is now playing.
Stop playing until the next track starts.
"""

import time

from bbcscrobbler import get_now_playing, normalise_station, osascript, output
from termcolor import bold  # pip install termcolor

from mylast import format_track


def music_now_playing() -> bool:
    """
    Return BBC station Apple Music is now playing or None.
    """
    station = None

    # Is Music running?
    count = int(
        osascript(
            "osascript "
            "-e 'tell application \"System Events\"' "
            "-e 'count (every process whose name is \"Music\")'"
            " -e 'end tell'"
        )
    )
    if count == 0:
        output("Music:      not running")
    else:
        # Is Music playing?
        state = osascript(
            "osascript -e 'tell application \"Music\" to player state as string'"
        )

        if state != "playing":
            output("Music:      " + state)
        else:
            # Is Music playing BBC Radio?
            now_playing = osascript(
                "osascript "
                "-e 'tell application \"Music\"' "
                "-e 'set thisTitle to name of current track' "
                "-e 'set output to thisTitle' "
                "-e 'end tell'"
            )
            if "bbc" not in now_playing.lower():
                output("Music:      Not BBC")
            else:
                station = normalise_station(now_playing)

    return station


def music_stop():
    return osascript("osascript -e 'tell application \"Music\" to stop'")


def music_play():
    return osascript("osascript -e 'tell application \"Music\" to play'")


def skip_it():
    station = music_now_playing()
    print(f"Station: {bold(station)}")
    if station is None:
        return

    while True:
        skip = get_now_playing(station)
        if skip is None:
            print(".", end="", flush=True)
            time.sleep(5)
            continue
        else:
            print()
            break

    print(format_track(skip))

    music_stop()

    while True:
        try:
            time.sleep(5)
            now = get_now_playing(station)
            if now is None:
                print(".", end="", flush=True)
                continue
            print(".", end="", flush=True)
            if now != skip:
                print()
                print(format_track(now))
                break

        except BaseException:
            break

    music_play()


if __name__ == "__main__":
    skip_it()

# End of file
