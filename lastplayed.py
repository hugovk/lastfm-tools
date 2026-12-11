#!/usr/bin/env python3
"""
Show 20 last played tracks
"""

import argparse

import pylast
from termcolor import yellow

from mylast import format_track, lastfm_network, lastfm_username


def get_recent_tracks(username, number):
    recent_tracks = lastfm_network.get_user(username).get_recent_tracks(limit=number)
    for i, track in enumerate(recent_tracks):
        print(f"{i+1:>2} {yellow(track.playback_date)}\t{format_track(track.track)}")
    return recent_tracks


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Show 20 last played tracks",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("-u", "--username", help="Last.fm username")
    parser.add_argument(
        "-n", "--number", default=20, type=int, help="Number of tracks to show"
    )
    args = parser.parse_args()

    if not args.username:
        args.username = lastfm_username

    print(args.username + " last played:")
    try:
        get_recent_tracks(args.username, args.number)
    except pylast.WSError as e:
        print("Error: " + str(e))

# End of file
