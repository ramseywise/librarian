# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""A phone line without a phone, for notes/04b: G.711 companding, keypad tones through packet loss, biasing, read-back.

Run from this folder (about ten seconds, standard library only, downloads no data):
    uv run phone_line_lab.py

Sections 1 and 2 are real signal processing on generated tones. Sections 3 and 4 use a toy recogniser: words are strings
of invented syllables, and the line swaps consonants that sound alike at a rate we assumed. No speech model runs, and no
product name is real. The scoring and arithmetic are real, and the numbers describe these assumptions, not any product.
"""
# %%
import heapq
import math
import random

SEED = 11
RATE = 8000  # samples per second on a G.711 line
FRAME = 160  # samples in a 20 ms packet
MU = 255


# %% 1. Eight bits, spent where quiet speech needs them
def mulaw(x):
    """Continuous mu-law formula, quantised to 8 bits. Real G.711 uses a piecewise-linear version of this curve."""
    y = math.copysign(math.log1p(MU * abs(x)) / math.log1p(MU), x)
    q = round(y * 127) / 127
    return math.copysign((math.pow(1 + MU, abs(q)) - 1) / MU, q)


def linear8(x):
    return round(x * 127) / 127


def snr_db(clean, coded):
    noise = sum((a - b) ** 2 for a, b in zip(clean, coded))
    return 10 * math.log10(sum(a * a for a in clean) / noise) if noise else math.inf


def companding_section():
    print("1. Signal-to-noise ratio of a 440 Hz tone after 8-bit coding")
    print("   peak level    linear 8-bit    mu-law 8-bit")
    for db in (-3, -20, -40):
        amp = 10 ** (db / 20)
        tone = [amp * math.sin(2 * math.pi * 440 * n / RATE) for n in range(RATE)]
        print(f"   {db:>5} dBFS {snr_db(tone, map(linear8, tone)):>11.1f} dB {snr_db(tone, map(mulaw, tone)):>12.1f} dB")
    print(f"   one 20 ms packet: {FRAME} samples, {FRAME} bytes; one way: {RATE * 8 // 1000} kbit/s before headers\n")


# %% 2. Keypad tones: sent as sound, or sent as events
ROWS, COLS = (697, 770, 852, 941), (1209, 1336, 1477, 1633)
KEYS = {k: (ROWS[r], COLS[c]) for r, row in enumerate(("123A", "456B", "789C", "*0#D")) for c, k in enumerate(row)}


def goertzel(frame, freq):
    """Power at one frequency, without a full Fourier transform."""
    coeff, s1, s2 = 2 * math.cos(2 * math.pi * freq / RATE), 0.0, 0.0
    for x in frame:
        s1, s2 = x + coeff * s1 - s2, s1
    return s1 * s1 + s2 * s2 - coeff * s1 * s2


def key_in(frame):
    if sum(x * x for x in frame) / len(frame) < 1e-3:
        return None
    row = max(ROWS, key=lambda f: goertzel(frame, f))
    col = max(COLS, key=lambda f: goertzel(frame, f))
    return next(k for k, pair in KEYS.items() if pair == (row, col))


def decode(packets):
    out, last = [], None
    for frame in packets:
        key = key_in(frame)
        if key and key != last:
            out.append(key)
        last = key
    return "".join(out)


def keypad_section(entries=500, digits=8, copies=3):
    print(f"2. {entries} entries of {digits} digits, 100 ms tone and 100 ms gap per digit, through mu-law")
    print("   packet loss    entries right, tones in the audio    entries right, events")
    tones = {k: [mulaw(0.4 * (math.sin(2 * math.pi * a * n / RATE) + math.sin(2 * math.pi * b * n / RATE)))
                 for n in range(5 * FRAME)] for k, (a, b) in KEYS.items()}
    silence = [0.0] * FRAME
    for loss in (0.0, 0.01, 0.05):
        rng = random.Random(SEED)
        tone_ok = event_ok = 0
        for _ in range(entries):
            sent = "".join(rng.choice("0123456789") for _ in range(digits))
            packets = []
            for k in sent:
                packets += [tones[k][i * FRAME:(i + 1) * FRAME] for i in range(5)] + [silence] * 5
            received = [silence if rng.random() < loss else p for p in packets]
            tone_ok += decode(received) == sent
            # An event is lost only if every copy of it is lost. Copies of one event share a timestamp, so they merge.
            event_ok += all(any(rng.random() >= loss for _ in range(copies)) for _ in sent)
        print(f"   {loss:>10.0%} {tone_ok / entries:>28.1%} {event_ok / entries:>29.1%}")
    print(f"   events: at least one of {copies} copies must arrive; losses are independent, which real ones are not\n")


# %% 3. Biasing: the list helps when the word is on it, and lies when it isn't
ALIKE = [set("sfh"), set("ptk"), set("bdg"), set("mn"), set("lr")]
CONSONANTS, VOWELS = "sfhptkbdgmnlr", "aeiou"
SWAP = 0.35  # chance that the line swaps a consonant for one that sounds like it, an assumption
RARE = 2.0  # how far a product name starts behind an everyday word, in the same units as the distance below


def word(rng, syllables=3):
    return "".join(rng.choice(CONSONANTS) + rng.choice(VOWELS) for _ in range(syllables))


def through_the_line(rng, w):
    out = []
    for ch in w:
        group = next((g for g in ALIKE if ch in g), None)
        out.append(rng.choice(sorted(group - {ch})) if group and rng.random() < SWAP else ch)
    return "".join(out)


COST = {(x, y): 0 if x == y else 1 if any(x in g and y in g for g in ALIKE) else 3
        for x in CONSONANTS + VOWELS for y in CONSONANTS + VOWELS}


def vocabulary(everyday=600, families=500, siblings=4):
    """Everyday words, and a catalogue where products come in families that differ by one sound-alike consonant."""
    rng = random.Random(SEED)
    words = list(dict.fromkeys(word(rng) for _ in range(4000)))
    catalogue = []
    for stem in words[everyday:everyday + families]:
        family = {stem}
        while len(family) < siblings:
            i = rng.choice((0, 2, 4))
            group = next(g for g in ALIKE if stem[i] in g)
            family.add(stem[:i] + rng.choice(sorted(group)) + stem[i + 1:])
        catalogue += sorted(family)
    catalogue = list(dict.fromkeys(w for w in catalogue if w not in set(words[:everyday])))
    regulars = random.Random(SEED + 3).sample(catalogue, 40)  # what this one buyer usually orders
    return words[:everyday], catalogue, regulars


def distances(heard, words):
    return [(sum(COST[pair] for pair in zip(heard, w)), w) for w in words]


def recognise(near_everyday, near_products, listed, boost):
    """Best word, and its margin over the runner-up. Lower cost wins."""
    costs = near_everyday + [(d + RARE - (boost if w in listed else 0), w) for d, w in near_products]
    (best, w), (second, _) = heapq.nsmallest(2, costs)
    return w, second - best


def biasing_section(n=400):
    everyday, products, regulars = vocabulary()
    rng = random.Random(SEED + 1)

    def hear(pool):
        said = [rng.choice(pool) for _ in range(n)]
        heard = [through_the_line(rng, w) for w in said]
        return [(w, distances(h, everyday), distances(h, products)) for w, h in zip(said, heard)]

    orders, chatter = hear(regulars), hear(everyday)
    print(f"3. {len(everyday)} everyday words, {len(products):,} product names in families of 4, {n} words per cell")
    print("   'missed' = a product this buyer orders was heard as something else")
    print("   'false'  = an everyday word was heard as a listed product")
    print("   boost     list of 40 regulars        whole catalogue")
    print("             missed      false         missed      false")
    for boost in (0, 1, 2, 3, 4, 6):
        cells = []
        for listed in (set(regulars), set(products)):
            missed = sum(recognise(e, p, listed, boost)[0] != w for w, e, p in orders)
            false = sum(recognise(e, p, listed, boost)[0] in listed for _, e, p in chatter)
            cells += [missed / n, false / n]
        print(f"   {boost:>5} {cells[0]:>12.1%} {cells[1]:>10.1%} {cells[2]:>14.1%} {cells[3]:>10.1%}")
    print()


# %% 4. Read-back: what it catches, and what it costs the caller
CATCH = 0.9  # chance a caller notices a wrong item when it is read back, an assumption
SECONDS = 4  # time for one "Did you say ...?" and the answer, an assumption


def readback_section(lines=2000, per_order=8, boost=2):
    everyday, products, regulars = vocabulary()
    rng, calls = random.Random(SEED + 2), []
    for _ in range(lines):
        said = rng.choice(regulars)
        heard = through_the_line(rng, said)
        got, margin = recognise(distances(heard, everyday), distances(heard, products), set(regulars), boost)
        calls.append((got == said, margin, rng.random() < CATCH))
    print(f"4. {lines:,} spoken products, list of 40, boost {boost}, {per_order} lines per call")
    print("   confirm when margin is     lines confirmed    wrong lines booked    added per call")
    for name, limit in (("never", -1), ("0 (a tie)", 0), ("1 or less", 1), ("2 or less", 2), ("always", math.inf)):
        asked = sum(margin <= limit for _, margin, _ in calls) / lines
        wrong = sum(not right and not (margin <= limit and caught) for right, margin, caught in calls) / lines
        print(f"   {name:<24} {asked:>13.1%} {wrong:>19.1%} {asked * per_order * SECONDS:>15.1f} s")


# %%
if __name__ == "__main__":
    companding_section()
    keypad_section()
    biasing_section()
    readback_section()
