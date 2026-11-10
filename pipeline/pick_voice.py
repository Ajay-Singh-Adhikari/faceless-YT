#!/usr/bin/env python3
"""Pick one of the channel's two locked Hinglish voices at random for a build:

  hf_beta  -> Hindi female
  hm_omega -> Hindi male

50/50 each run, so the narrator alternates between male and female across videos
instead of always being the female voice. Prints the chosen voice id (use it as
`voice` in script.json).

  python3 pick_voice.py        # -> hf_beta  or  hm_omega
"""
import random

VOICES = ("hf_beta", "hm_omega")

if __name__ == "__main__":
    print(random.choice(VOICES))
