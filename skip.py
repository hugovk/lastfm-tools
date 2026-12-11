#!/usr/bin/env python3
"""
Check what BBC radio station Apple Music/Winamp is now playing.
Stop playing until the next track starts.
"""

import time
from sys import platform as _platform

from bbcscrobbler import get_now_playing, normalise_station, osascript, output


def winamp_now_playing():
    """
    If not Windows, return None.
    If Windows, return BBC station Winamp is now playing or None.
    """
    station = None
    if _platform != "win32":
        return None

    else:
        # Is Winamp playing?

        if w.getPlayingStatus() == "playing":
            # Is Winamp playing BBC Radio?
            now_playing = w.getCurrentTrackName()
            if "bbc" not in now_playing.lower():
                print("Winamp:      Not BBC")
            else:
                station = normalise_station(now_playing)
    return station


def music_now_playing() -> bool:
    """
    If not Mac, return None.
    If Mac, return BBC station Apple Music is now playing or None.
    """
    station = None
    if _platform != "darwin":
        return None

    else:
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


def init():
    if _platform == "win32":
        global w
        import winamp  # http://www.shalabh.com/software/about_winamp_py.html

        w = winamp.winamp()


def media_player_now_playing():
    if _platform == "darwin":
        return music_now_playing()
    elif _platform == "win32":
        return winamp_now_playing()
    else:
        return None


def music_stop():
    return osascript("osascript -e 'tell application \"Music\" to stop'")


def music_play():
    return osascript("osascript -e 'tell application \"Music\" to play'")


def media_player_stop():
    if _platform == "darwin":
        return music_stop()
    elif _platform == "win32":
        w.stop()
    else:
        return None


def media_player_play():
    if _platform == "darwin":
        return music_play()
    elif _platform == "win32":
        w.play()
    else:
        return None


def format_track(track):
    return f"{track.artist} - {track.title}"


def skip_it():
    init()

    station = media_player_now_playing()
    print("Station:", station)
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

    skip_str = format_track(skip)
    print(skip_str)

    media_player_stop()

    while True:
        try:
            time.sleep(5)
            now = get_now_playing(station)
            if now is None:
                print(".", end="", flush=True)
                continue
            now_str = format_track(now)
            print(".", end="", flush=True)
            if now != skip:
                print()
                print(now_str)
                break

        except BaseException:
            break

    media_player_play()


if __name__ == "__main__":
    skip_it()

# End of file
