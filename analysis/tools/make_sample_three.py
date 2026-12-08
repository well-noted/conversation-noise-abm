"""Write data/sample-three-friends.csv: an invented three-speaker conversation (210 turns).

Three friends plan a summer: a garden, a river bike trip, a shared supper, and music for a
street fair. The talk wanders among the four themes and comes back to each. The text is
original and built from fixed sentence frames with a fixed seed, so the file is the same
on every run. It exists to show the meaning map of the transcript mode; it is not data.

    python3 -I tools/make_sample_three.py
"""
import csv
import random
from pathlib import Path

NAMES = ["Maya", "Theo", "Jun"]

THEMES = {
    "garden": {
        "a": ["tomatoes", "beans", "squash", "sunflowers", "carrots", "lettuce", "peppers", "herbs"],
        "b": ["the clay bed", "the sandy bed", "the fence", "the path", "the compost pile", "the north corner", "the shed box"],
        "frames": [
            'The {a} in the garden need water before ten, the soil by {b} dries fast.',
            'Should we move the {a} closer to {b}? The garden soil is better there.',
            'I weeded the garden this morning, the soil near {b} is dry around the {a}.',
            'The {a} came up! Small, but green, right along {b} in the garden.',
            'We need more compost for the garden, the soil at {b} is thin for {a}.',
            'Slugs got into the {a} again near {b}, the whole garden bed.',
            "Let's plant a second row of {a} along {b}, the garden has room.",
            'The seeds for the {a} are in the shed box with the gloves and the garden hose.',
            'If we mulch the {a} the garden soil keeps its water longer.',
            'Who dug the garden bed for the {a}? The soil at {b} looks great.',
            'My grandmother grew {a} in soil like this, she watered her garden at dawn.',
            'The garden looks so different since we planted the {a} by {b}.',
        ],
    },
    "bike": {
        "a": ["the river path", "the old rail trail", "the bridge", "the lake loop", "the hill road", "the campsite"],
        "b": ["thirty miles", "forty miles", "two days", "one long day", "a slow morning", "the whole weekend"],
        "frames": [
            'If we ride {a} it is about {b} on the bikes, there and back.',
            'My back bike tire is flat again, I need a new tube before we ride {a}.',
            'Can we camp near {a}? A bike ride of {b} with bags is a lot.',
            'I checked the map, the ride along {a} is paved most of the way.',
            'Bring a pump, a spare tube and a lock for the bikes on the ride.',
            'Last time we rode {a} the wind was against our bikes for {b}.',
            'The train takes bikes, so we could ride {a} one way and train back.',
            'My bike needs new brakes before any long ride, especially {a}.',
            "I'd rather ride {a} early, before the heat, the bikes are slow uphill.",
            'Is a ride of {b} too far for your knee? We can stop the bikes at {a}.',
            'The bike shop said the chain is fine, just oil it before the ride.',
            'We could ride the bikes out on {a} and sleep at the campsite.',
        ],
    },
    "supper": {
        "a": ["soup", "bread", "noodles", "dumplings", "a curry", "a stew", "flatbread", "a salad"],
        "b": ["garlic", "ginger", "lemon", "chili", "fresh basil", "cumin", "sesame", "butter"],
        "frames": [
            'For supper I could cook {a} with {b} in my kitchen.',
            'Who is cooking supper on Friday? I can cook {a}.',
            'My recipe for {a} always needs more {b} than it says, taste as you cook.',
            "Let's each cook one dish for supper: I will do {a}.",
            "The recipe for {a} is in my aunt's cooking notebook, with lots of {b}.",
            'Taste the {a}, I think the supper needs salt and a bit of {b}.',
            'Do we have enough bowls and spoons for supper? The kitchen is short of plates.',
            'I burned the {a} last supper, so someone watch the pot while I cook.',
            'We can cook supper in my kitchen, the oven is big enough for {a}.',
            'If there is {a} for supper I will bring the {b} and the plates.',
            'The kitchen smelled of {b} all evening after we cooked the {a}.',
            "Let's cook the {a} early so it can simmer for hours before supper.",
        ],
    },
    "music": {
        "a": ["the guitar", "the drums", "the fiddle", "the bass", "the accordion", "the harmonica"],
        "b": ["the street fair", "the stage", "the first song", "the slow song", "the last set", "the encore"],
        "frames": [
            'Can you play {a} for {b}? The band needs it on that song.',
            "The band should rehearse {b} twice more, the song's tempo drifts.",
            'I restrung {a}, it sounds bright now for the songs at the fair.',
            'Who sings the song at {b}? My voice cracks on the high notes when the band plays.',
            'The band needs a name before {b}, they print it on the fair poster.',
            "Let's open the fair with a loud song, {a} and a big chorus from the band.",
            'I wrote a verse of a song for {b}, the band can play it slow.',
            'Band practice is Tuesday, bring {a} and the songbook.',
            'The sound check for {b} is at four, the band plays the fair after that.',
            'If {a} comes in late on {b} the whole song wobbles and the band loses it.',
            'My neighbor has {a} the band can borrow for the fair.',
            'Three songs or four? The fair gives each band twenty minutes to play.',
        ],
    },
}

# the talk wanders among the themes and returns: (theme, turns)
PLAN = [("garden", 28), ("bike", 22), ("garden", 14), ("supper", 26), ("music", 22),
        ("bike", 18), ("supper", 16), ("garden", 20), ("music", 18), ("supper", 14), ("garden", 12)]

SHORT = ["Sure.", "Yes, I think so.", "Ha, fair enough.", "Hmm, maybe.", "Right.", "Okay, deal."]


def main():
    rng = random.Random(20261117)
    rows = []
    speaker = 0
    last = {t: -1 for t in THEMES}
    for theme, n in PLAN:
        pool = THEMES[theme]
        for _ in range(n):
            # mostly a round robin, sometimes the same pair goes back and forth
            speaker = (speaker + (1 if rng.random() < 0.7 else 2)) % 3
            if rows and rng.random() < 0.08:
                text = rng.choice(SHORT)
            else:
                k = rng.randrange(len(pool["frames"]))
                while k == last[theme]:
                    k = rng.randrange(len(pool["frames"]))
                last[theme] = k
                text = pool["frames"][k].format(a=rng.choice(pool["a"]), b=rng.choice(pool["b"]))
            rows.append((NAMES[speaker], text[0].upper() + text[1:]))
    out = Path(__file__).resolve().parent.parent / "data" / "sample-three-friends.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, quoting=csv.QUOTE_NONNUMERIC, lineterminator="\n")
        w.writerow(["speaker", "text"])
        w.writerows(rows)
    print(f"{len(rows)} turns -> {out}")


if __name__ == "__main__":
    main()
