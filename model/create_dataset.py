"""
create_dataset.py
=================
Generates a labeled CSV dataset for toxic comment classification.

Categories:
    - non_toxic   : Normal, friendly, or neutral comments
    - toxic       : Generally rude / mean comments
    - abusive     : Vulgar or threatening language
    - insult      : Personal attacks on individuals
    - hate_speech : Targeting groups by identity

The script creates ~1000+ examples via base comments + augmentation.
"""

import csv
import os
import random

# ─── reproducibility ───
random.seed(42)


def _base_comments():
    """Return hand-crafted base examples for every category."""

    data = [
        # ═══════════════════ NON-TOXIC ═══════════════════
        ("Great post, thanks for sharing!", "non_toxic"),
        ("I really enjoyed reading this article.", "non_toxic"),
        ("Can someone help me understand this better?", "non_toxic"),
        ("This is a wonderful explanation, well done!", "non_toxic"),
        ("I appreciate your perspective on this topic.", "non_toxic"),
        ("Happy birthday! Hope you have an amazing day!", "non_toxic"),
        ("The weather is beautiful today.", "non_toxic"),
        ("I learned something new from this, thank you.", "non_toxic"),
        ("What a beautiful photograph!", "non_toxic"),
        ("I agree with your point of view.", "non_toxic"),
        ("This recipe looks delicious, I will try it tonight.", "non_toxic"),
        ("Congratulations on your achievement!", "non_toxic"),
        ("Does anyone know where I can find more information?", "non_toxic"),
        ("This tutorial was really helpful.", "non_toxic"),
        ("Love the colors in this painting!", "non_toxic"),
        ("I respectfully disagree with your opinion.", "non_toxic"),
        ("Could you please explain this in more detail?", "non_toxic"),
        ("Thank you for your kind words.", "non_toxic"),
        ("This is exactly what I was looking for.", "non_toxic"),
        ("Good luck with your project!", "non_toxic"),
        ("I had a great experience at this restaurant.", "non_toxic"),
        ("The movie was entertaining and well made.", "non_toxic"),
        ("I am excited about this new feature.", "non_toxic"),
        ("What a great idea, I never thought of that!", "non_toxic"),
        ("Keep up the good work!", "non_toxic"),
        ("This community is very supportive.", "non_toxic"),
        ("I am looking forward to the next update.", "non_toxic"),
        ("Thanks for the quick response!", "non_toxic"),
        ("This is a fair and balanced analysis.", "non_toxic"),
        ("I hope everyone has a wonderful weekend.", "non_toxic"),
        ("The new design looks clean and modern.", "non_toxic"),
        ("I found this discussion very enlightening.", "non_toxic"),
        ("Well said, I completely agree.", "non_toxic"),
        ("This is my favorite channel.", "non_toxic"),
        ("Could you share the source for this information?", "non_toxic"),
        ("I have been following your work and it is impressive.", "non_toxic"),
        ("Have a great day everyone!", "non_toxic"),
        ("The customer service was excellent.", "non_toxic"),
        ("Nice work on the presentation!", "non_toxic"),
        ("I think both sides make valid points.", "non_toxic"),
        ("This product exceeded my expectations.", "non_toxic"),
        ("What a kind gesture!", "non_toxic"),
        ("The event was well organized.", "non_toxic"),
        ("I love how creative this is.", "non_toxic"),
        ("This is a thoughtful and well written piece.", "non_toxic"),
        ("Thanks for making this accessible to everyone.", "non_toxic"),
        ("Interesting point, I had not considered that.", "non_toxic"),
        ("You did a fantastic job on this project.", "non_toxic"),
        ("I am new here and everyone has been so welcoming.", "non_toxic"),
        ("This is very informative, bookmarking for later.", "non_toxic"),
        ("Please keep creating content like this.", "non_toxic"),
        ("I wish you all the best in your endeavors.", "non_toxic"),
        ("This made my day, thank you!", "non_toxic"),
        ("Your hard work really shows in the results.", "non_toxic"),
        ("Looking forward to more updates from you.", "non_toxic"),
        ("Such an inspiring story.", "non_toxic"),
        ("Really appreciate the effort you put into this.", "non_toxic"),
        ("You have a talent for explaining complex things.", "non_toxic"),
        ("This is one of the best tutorials I have seen.", "non_toxic"),
        ("Thanks for being so patient and helpful.", "non_toxic"),

        # ═══════════════════ TOXIC ═══════════════════
        ("This is the worst thing I have ever seen.", "toxic"),
        ("Nobody cares about your stupid opinion.", "toxic"),
        ("Just shut up already, you are so annoying.", "toxic"),
        ("What a waste of time this was.", "toxic"),
        ("You clearly have no idea what you are talking about.", "toxic"),
        ("This content is absolute garbage.", "toxic"),
        ("Stop posting this trash nobody wants to see it.", "toxic"),
        ("You are wasting everyone's time with this nonsense.", "toxic"),
        ("This is pathetic, do better.", "toxic"),
        ("How can anyone be this clueless?", "toxic"),
        ("You should be embarrassed by this.", "toxic"),
        ("Delete this garbage immediately.", "toxic"),
        ("You are a joke and everyone knows it.", "toxic"),
        ("I have seen better work from a child.", "toxic"),
        ("This is completely worthless.", "toxic"),
        ("Nobody asked for your terrible opinion.", "toxic"),
        ("Your content gets worse every day.", "toxic"),
        ("Please just stop, you are embarrassing yourself.", "toxic"),
        ("This is the most useless thing ever posted.", "toxic"),
        ("You clearly do not understand anything.", "toxic"),
        ("What a terrible waste of resources.", "toxic"),
        ("I regret wasting my time reading this.", "toxic"),
        ("This is laughably bad quality.", "toxic"),
        ("You should quit, this is clearly not for you.", "toxic"),
        ("I have never seen anything this terrible.", "toxic"),
        ("This proves how incompetent you really are.", "toxic"),
        ("What a pathetic attempt at content.", "toxic"),
        ("Your work is an embarrassment.", "toxic"),
        ("How do you even have followers with such garbage?", "toxic"),
        ("Everything about this is wrong and terrible.", "toxic"),
        ("Can you just stop ruining everything?", "toxic"),
        ("This channel is dying because of content like this.", "toxic"),
        ("You are making a fool of yourself.", "toxic"),
        ("What a disappointing and awful post.", "toxic"),
        ("You clearly put zero effort into this.", "toxic"),
        ("Nobody wants to hear from you anymore.", "toxic"),
        ("This is by far the dumbest thing I have ever read.", "toxic"),
        ("How about you learn something before posting?", "toxic"),
        ("Your opinions are trash and worthless.", "toxic"),
        ("I cannot believe how terrible this is.", "toxic"),

        # ═══════════════════ ABUSIVE ═══════════════════
        ("You are such a damn fool.", "abusive"),
        ("Go to hell, nobody likes you.", "abusive"),
        ("Screw you and your stupid ideas.", "abusive"),
        ("What the hell is wrong with you?", "abusive"),
        ("Shut your damn mouth right now.", "abusive"),
        ("Get the hell out of here.", "abusive"),
        ("You are a worthless piece of trash.", "abusive"),
        ("I hope something bad happens to you.", "abusive"),
        ("You are the worst person I have ever encountered.", "abusive"),
        ("Go away, nobody wants you here.", "abusive"),
        ("You make me want to puke.", "abusive"),
        ("You are nothing but human garbage.", "abusive"),
        ("I wish you would just disappear forever.", "abusive"),
        ("You are a complete waste of space on this planet.", "abusive"),
        ("Screw your feelings, nobody cares about them.", "abusive"),
        ("You deserve all the bad things coming to you.", "abusive"),
        ("You are the scum of the earth.", "abusive"),
        ("I hope you fail at everything you try.", "abusive"),
        ("You are a disgusting human being.", "abusive"),
        ("You make everyone around you miserable.", "abusive"),
        ("You are an absolute disgrace to humanity.", "abusive"),
        ("Nobody would miss you if you were gone.", "abusive"),
        ("You are a horrible excuse for a person.", "abusive"),
        ("You are pathetic and disgusting and everyone knows.", "abusive"),
        ("Get lost you piece of garbage.", "abusive"),
        ("I cannot stand breathing the same air as you.", "abusive"),
        ("You sicken me to my core.", "abusive"),
        ("Crawl back into the hole you came from.", "abusive"),
        ("The world would be better off without you.", "abusive"),
        ("You are the most vile creature I have ever met.", "abusive"),
        ("Rot in hell for what you said.", "abusive"),
        ("You are a stain on this community.", "abusive"),
        ("Drop dead nobody would care.", "abusive"),
        ("I hope karma gets you hard.", "abusive"),
        ("You are beneath contempt.", "abusive"),
        ("You are a toxic waste of oxygen.", "abusive"),
        ("Go choke on your own words.", "abusive"),
        ("You are filth, pure and simple filth.", "abusive"),
        ("I curse the day you joined this platform.", "abusive"),
        ("You are a cancerous presence here.", "abusive"),

        # ═══════════════════ INSULT ═══════════════════
        ("You are the dumbest person I have ever met.", "insult"),
        ("What an idiot, you cannot even spell properly.", "insult"),
        ("You look like a clown with that profile picture.", "insult"),
        ("Are you really that stupid or just pretending?", "insult"),
        ("You have the intelligence of a rock.", "insult"),
        ("What a loser, get a real life.", "insult"),
        ("You are a pathetic excuse for a human being.", "insult"),
        ("Even a monkey could do better work than you.", "insult"),
        ("You are the definition of incompetence.", "insult"),
        ("Your brain must be the size of a peanut.", "insult"),
        ("You are a complete and utter failure at life.", "insult"),
        ("I have met smarter rocks than you.", "insult"),
        ("You are about as useful as a screen door on a submarine.", "insult"),
        ("What a brainless fool you are.", "insult"),
        ("You are the weakest link in any group you join.", "insult"),
        ("Your stupidity knows absolutely no bounds.", "insult"),
        ("You are a disgrace to your profession.", "insult"),
        ("I have seen better thinking from a goldfish.", "insult"),
        ("You are so incompetent it is actually impressive.", "insult"),
        ("What a clown, nobody takes you seriously.", "insult"),
        ("You are the laughingstock of this entire community.", "insult"),
        ("Your IQ must be in single digits.", "insult"),
        ("You are a talentless hack with no skills.", "insult"),
        ("Even a toddler could outperform you easily.", "insult"),
        ("You are embarrassingly stupid.", "insult"),
        ("What a dense, clueless person you are.", "insult"),
        ("You could not find your way out of a paper bag.", "insult"),
        ("You are the worst at everything you attempt.", "insult"),
        ("Your existence is a cosmic joke.", "insult"),
        ("Did you eat paint chips as a kid?", "insult"),
        ("Your face could scare a scarecrow.", "insult"),
        ("You are living proof that evolution can go backwards.", "insult"),
        ("You have the personality of a wet sock.", "insult"),
        ("You are dumber than a bag of hammers.", "insult"),
        ("What a dim-witted fool you turned out to be.", "insult"),
        ("I have seen furniture smarter than you.", "insult"),
        ("You are the village idiot of the internet.", "insult"),
        ("Your opinions are as worthless as you are.", "insult"),
        ("You are a moron of the highest order.", "insult"),
        ("Calling you an idiot would be a compliment.", "insult"),

        # ═══════════════════ HATE SPEECH ═══════════════════
        ("People like you do not belong in this country.", "hate_speech"),
        ("Your kind should be banned from society.", "hate_speech"),
        ("Go back to where you came from, you do not belong.", "hate_speech"),
        ("All members of your group are criminals.", "hate_speech"),
        ("Your religion is a disease that needs to be stopped.", "hate_speech"),
        ("People of your race are inferior to us.", "hate_speech"),
        ("Women should not be allowed to have opinions.", "hate_speech"),
        ("Your culture is savage and uncivilized.", "hate_speech"),
        ("Immigrants are ruining everything about this country.", "hate_speech"),
        ("People with disabilities are a burden on society.", "hate_speech"),
        ("Your ethnic group is destroying our way of life.", "hate_speech"),
        ("All people from that country are terrorists.", "hate_speech"),
        ("Your gender does not deserve equal rights.", "hate_speech"),
        ("People of your orientation are disgusting.", "hate_speech"),
        ("Your people are genetically inferior to ours.", "hate_speech"),
        ("We need to cleanse our society of your kind.", "hate_speech"),
        ("Your community is a plague on all of humanity.", "hate_speech"),
        ("People like you should be locked up forever.", "hate_speech"),
        ("Your race is the cause of all problems in society.", "hate_speech"),
        ("Women are too emotional and weak to lead.", "hate_speech"),
        ("Foreigners should have no rights in our country.", "hate_speech"),
        ("Your beliefs make you subhuman.", "hate_speech"),
        ("People from your background are all the same.", "hate_speech"),
        ("Your minority group contributes nothing to society.", "hate_speech"),
        ("Your nationality makes you untrustworthy.", "hate_speech"),
        ("People of your faith are all extremists.", "hate_speech"),
        ("Your ethnicity is a stain on humanity.", "hate_speech"),
        ("Older people are worthless and should be ignored.", "hate_speech"),
        ("Your gender identity is a mental illness.", "hate_speech"),
        ("We do not want your kind living in our neighborhood.", "hate_speech"),
        ("All refugees are invaders and criminals.", "hate_speech"),
        ("People who look like you are all terrorists.", "hate_speech"),
        ("Your skin color makes you less than human.", "hate_speech"),
        ("Women belong in the kitchen, not the workplace.", "hate_speech"),
        ("Your religious practices are barbaric and evil.", "hate_speech"),
        ("Certain races are naturally more violent.", "hate_speech"),
        ("People of your caste deserve no respect.", "hate_speech"),
        ("Your accent proves you do not belong here.", "hate_speech"),
        ("Mixed race people are an abomination.", "hate_speech"),
        ("People with mental illness should be locked away.", "hate_speech"),
    ]

    return data


def _augment(comments):
    """
    Expand the dataset with simple augmentation.
    Adds prefixes / suffixes to create realistic variations.
    """

    prefixes = [
        "", "", "",           # keep originals (weighted)
        "honestly ",
        "seriously ",
        "omg ",
        "lol ",
        "wow ",
        "ugh ",
        "like ",
        "bruh ",
        "dude ",
        "man ",
        "yo ",
        "ngl ",
    ]

    suffixes = [
        "", "", "",           # keep originals (weighted)
        " lol",
        " smh",
        " honestly",
        " seriously",
        " tbh",
        " fr",
        " though",
        " ngl",
        " imo",
        " just saying",
    ]

    augmented = []
    for text, label in comments:
        # Always keep the original
        augmented.append((text, label))

        # Create 2-3 augmented copies
        n_aug = random.randint(2, 3)
        for _ in range(n_aug):
            pre = random.choice(prefixes)
            suf = random.choice(suffixes)
            new_text = pre + text + suf
            # Capitalize first letter
            new_text = new_text[0].upper() + new_text[1:]
            augmented.append((new_text, label))

    return augmented


def create_dataset(output_path=None):
    """
    Create the full dataset and save as CSV.

    Parameters
    ----------
    output_path : str or None
        Where to save the CSV.  Defaults to  data/dataset.csv
        relative to the project root.

    Returns
    -------
    str   – path of the created file
    int   – total number of rows
    """

    # ── resolve output path ──
    if output_path is None:
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        output_path = os.path.join(project_root, "data", "dataset.csv")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # ── build dataset ──
    base = _base_comments()
    full = _augment(base)
    random.shuffle(full)

    # ── write CSV ──
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["comment_text", "category"])
        for text, label in full:
            writer.writerow([text, label])

    # ── summary ──
    from collections import Counter
    counts = Counter(label for _, label in full)
    print(f"\n✅  Dataset created: {output_path}")
    print(f"   Total examples : {len(full)}")
    for cat, cnt in sorted(counts.items()):
        print(f"   {cat:12s} : {cnt}")

    return output_path, len(full)


# ── allow running standalone ──
if __name__ == "__main__":
    create_dataset()