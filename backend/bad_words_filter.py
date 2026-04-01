"""
bad_words_filter.py
===================
Rule-based fallback filter with comprehensive bad-words list.
Catches toxic words even if ML model misses them.

Features:
    - English bad words
    - Hindi/Hinglish bad words (Roman script)
    - Leetspeak detection (e.g., @ss, sh1t, f*ck)
    - Partial word matching (e.g., "fucking" matches "fuck")
    - Multi-word phrase detection
"""

import re


class BadWordsFilter:
    """
    Comprehensive keyword-based toxicity detector.
    Acts as a safety net alongside the ML classifier.
    """

    # ══════════════════════════════════════════
    #  ENGLISH BAD WORDS
    # ══════════════════════════════════════════
    ENGLISH_BAD_WORDS = {
        # profanity
        "fuck", "fucking", "fucked", "fucker", "fuckers", "fucks",
        "motherfucker", "motherfucking", "mf", "mofo",
        "shit", "shitty", "bullshit", "shitting", "shithead",
        "bitch", "bitches", "bitchy", "bitching",
        "ass", "asshole", "assholes", "arsehole", "arse",
        "bastard", "bastards",
        "damn", "damned", "dammit", "goddamn",
        "hell", "hellhole",
        "dick", "dickhead", "dicks",
        "cock", "cocksucker",
        "cunt", "cunts",
        "crap", "crappy",
        "piss", "pissed", "pissing",
        "slut", "sluts", "slutty",
        "whore", "whores",
        "wanker", "wankers",
        "twat", "twats",
        "douche", "douchebag",
        "jackass",
        "scumbag", "scum",

        # slurs
        "nigger", "nigga", "niggers", "niggas",
        "faggot", "faggots", "fag", "fags",
        "retard", "retarded", "retards",
        "tranny", "trannies",
        "spic", "spics",
        "chink", "chinks",
        "kike", "kikes",
        "dyke", "dykes",
        "wetback",
        "cracker", "crackers",
        "honky",
        "gook",
        "beaner",
        "coon", "coons",
        "towelhead",
        "raghead",
        "zipperhead",

        # sexual / vulgar
        "porn", "porno", "pornography",
        "boobs", "boob", "tits", "titties",
        "penis", "vagina",
        "dildo", "vibrator",
        "orgasm", "masturbate", "masturbation",
        "blowjob", "handjob",
        "nude", "nudes", "naked",
        "horny", "sexy",
        "rape", "raped", "raping", "rapist",

        # abbreviations
        "stfu", "gtfo", "lmfao", "wtf", "wth",
        "af", "pos", "sob", "smfh",
        "fml", "ffs", "jfc",
        "kys",

        # threats / violence
        "kill", "killing", "murder", "die",
        "shoot", "stab", "strangle", "choke",
        "suicide", "hang yourself",

        # insults
        "idiot", "idiots", "idiotic",
        "stupid", "stupidity",
        "moron", "morons", "moronic",
        "dumb", "dumbass", "dumbfuck",
        "loser", "losers",
        "pathetic",
        "trash", "garbage", "worthless",
        "ugly", "disgusting", "filthy",
        "pig", "pigs",
        "creep", "creepy", "pervert", "perv",
        "clown", "clowns",
        "fool", "foolish",
        "imbecile",
        "donkey",
        "brainless",
        "braindead",
    }

    # ══════════════════════════════════════════
    #  HINDI / HINGLISH BAD WORDS (Roman script)
    # ══════════════════════════════════════════
    HINDI_BAD_WORDS = {
        # common gaaliyan
        "madarchod", "madarjaat", "mc", "maderchod",
        "behenchod", "bhosdike", "bsdk", "bc",
        "chutiya", "chutiye", "chutiyapa", "chutiyap",
        "gandu", "gaandu",
        "lodu", "lodu", "laude", "laudu", "lavde", "lavda",
        "bhosdi", "bhosdiwale", "bhosdika", "bhosdiwala",
        "randi", "rand", "randwa", "randibaaz", "randii",
        "harami", "haramkhor", "haraamkhor", "haraami",
        "kutte", "kutta", "kuttiya", "kutiya", "kutti",
        "suar", "suwar", "suwwar",
        "gadha", "gadhe",
        "ullu", "ullu ka pattha", "ullu ke patthe",
        "bakchod", "bakchodi", "bakchodi mat kar",
        "jhatu", "jhaatu",
        "tatti", "tatti hai", "tatti khao",
        "gaand", "gand", "gaandu",
        "teri maa", "teri maa ki", "tmkb", "tmkc",
        "maa ki", "maa chod",
        "behen ki", "behenkelode",
        "bhenchod", "bhen ke lode",
        "lund", "lund fakir",
        "choos", "choosle", "choos le",
        "chodna", "chod", "chodu", "choddu",
        "kamina", "kamine", "kamini",
        "saala", "saale", "saali",
        "nalayak", "nikamma",
        "bewakoof", "bewkoof",
        "pagal", "paagal",
        "hijra", "hijre", "chakka",
        "dalla", "dalal", "dallal",
        "raand", "raandi",
        "haramzada", "haramzadi",
        "hatt", "hattbc",
        "chup", "chup kar", "chup be",
        "bkl", "bhadwa", "bhadwe",
        "sulle", "mulle",
        "katwe", "katua",
        "bhakt",
        "chinaal", "chinnal",
        "maadarchod",
        "jhant", "jhaat",
        "fuddu", "fuddi", "phuddu",
        "gandmasti", "gand mara",
        "tera baap", "tere baap",
        "maa ka bhosda",
        "bhosadpappu",
    }

    # ══════════════════════════════════════════
    #  LEETSPEAK PATTERNS  (common evasion tricks)
    # ══════════════════════════════════════════
    LEETSPEAK_MAP = {
        "@": "a",
        "0": "o",
        "1": "i",
        "3": "e",
        "4": "a",
        "5": "s",
        "$": "s",
        "7": "t",
        "!": "i",
        "+": "t",
        "|": "l",
    }

    # ══════════════════════════════════════════
    #  MULTI-WORD PHRASES (checked as substrings)
    # ══════════════════════════════════════════
    BAD_PHRASES = {
        # English
        "kill yourself", "hang yourself", "go die",
        "go to hell", "burn in hell",
        "shut the fuck up", "shut up",
        "i will kill you", "i will hurt you", "i will find you",
        "go back to your country",
        "your kind", "you people",
        "inferior race", "subhuman",
        "white power", "heil hitler",
        "gas the", "lynch the",
        "not welcome here",
        "you deserve to die",
        "should be killed",
        "kill them all",
        "piece of shit",
        "son of a bitch",
        "waste of space",
        "waste of oxygen",
        "dumb as fuck",
        "ugly as fuck",
        "fat as fuck",
        "your mother",
        "yo mama",

        # Hindi phrases
        "teri maa ki",
        "bhak be",
        "gand mara",
        "lund choos",
        "maa chuda",
        "maa chod",
        "behen ke lode",
        "ullu ka pattha",
        "tatti khao",
        "bakchodi mat kar",
        "gand marao",
        "chup be saale",
        "nikal be",
        "aukaat mein reh",
        "maa ka bhosda",
    }

    # ── Combine all single-word entries ──
    ALL_BAD_WORDS = ENGLISH_BAD_WORDS | HINDI_BAD_WORDS

    @classmethod
    def _decode_leetspeak(cls, text: str) -> str:
        """
        Convert leetspeak characters to normal letters.
        Example: "f*ck" → "fuck",  "@sshole" → "asshole"
        """
        result = text.lower()
        # Remove common separator tricks: f.u.c.k  f-u-c-k  f_u_c_k
        result = re.sub(r'[.\-_*]', '', result)
        # Replace leetspeak characters
        for leet, normal in cls.LEETSPEAK_MAP.items():
            result = result.replace(leet, normal)
        return result

    @classmethod
    def _clean_for_matching(cls, text: str) -> str:
        """
        Aggressively clean text for matching:
        - lowercase
        - remove repeated characters (fuuuck → fuck)
        - decode leetspeak
        """
        text = text.lower().strip()
        # Remove repeated chars:  fuuuuck → fuck,  stuuupid → stupid
        text = re.sub(r'(.)\1{2,}', r'\1', text)
        # Decode leetspeak
        text = cls._decode_leetspeak(text)
        return text

    @classmethod
    def check(cls, text: str) -> dict:
        """
        Check text against all bad-words lists.

        Parameters
        ----------
        text : str
            Raw comment from user.

        Returns
        -------
        dict
            flagged   : bool        — True if toxic words found
            matched   : list[str]   — words/phrases that matched
            severity  : str         — "none", "mild", "severe", "extreme"
        """

        if not text or not text.strip():
            return {"flagged": False, "matched": [], "severity": "none"}

        lower_text = text.lower().strip()
        cleaned_text = cls._clean_for_matching(text)
        matched = []

        # ─── 1. Check multi-word phrases FIRST ───
        for phrase in cls.BAD_PHRASES:
            if phrase in lower_text or phrase in cleaned_text:
                matched.append(phrase)

        # ─── 2. Check individual tokens ───
        # Split on spaces and common punctuation
        raw_tokens = re.split(r'[\s,;:!?.]+', lower_text)
        cleaned_tokens = re.split(r'[\s,;:!?.]+', cleaned_text)

        # Combine both raw and cleaned tokens for checking
        all_tokens = set(raw_tokens + cleaned_tokens)

        for token in all_tokens:
            if not token:
                continue

            # Strip surrounding punctuation
            clean_token = token.strip(".,!?;:'\"()-_*#@")

            # Direct match
            if clean_token in cls.ALL_BAD_WORDS:
                if clean_token not in matched:
                    matched.append(clean_token)
                continue

            # Partial/substring match — catches "fucking" from "fuck"
            for bad_word in cls.ALL_BAD_WORDS:
                if len(bad_word) >= 4 and bad_word in clean_token:
                    if bad_word not in matched:
                        matched.append(bad_word)
                    break

                if len(clean_token) >= 4 and clean_token in bad_word:
                    if clean_token not in matched:
                        matched.append(clean_token)
                    break

        # ─── 3. Check for repeated-char evasion in full text ───
        # e.g., "f u c k   y o u" or "s.h.i.t"
        no_spaces = re.sub(r'[\s.\-_*]+', '', lower_text)
        for bad_word in cls.ALL_BAD_WORDS:
            if len(bad_word) >= 4 and bad_word in no_spaces:
                if bad_word not in matched:
                    matched.append(bad_word)

        # ─── 4. Determine severity ───
        severity = "none"
        if matched:
            severe_words = cls.HINDI_BAD_WORDS | {
                "nigger", "faggot", "cunt", "rape", "kys",
                "kill yourself", "hang yourself", "go die",
            }
            extreme_found = any(m in severe_words for m in matched)
            if extreme_found:
                severity = "extreme"
            elif len(matched) >= 3:
                severity = "severe"
            elif len(matched) >= 1:
                severity = "mild"

        return {
            "flagged": len(matched) > 0,
            "matched": matched,
            "severity": severity,
        }


# ── Self-test ──
if __name__ == "__main__":
    test_cases = [
        "Hello, how are you?",
        "You are such an asshole!",
        "Go back to your country you loser",
        "I love this community!",
        "saale kamina hai tu",
        "tu chutiya hai bc",
        "bhak bsdk",
        "teri maa ki",
        "You are a f*cking idiot",
        "s.h.i.t this is bad",
        "fuuuuuck you",
        "What a great day!",
        "madarchod sala",
        "you piece of shit",
        "kys nobody likes you",
        "randi ke bacche",
        "aaj mausam accha hai",
        "gandu saala nikamma",
        "I really enjoyed this movie",
        "shut the fuck up idiot",
        "F U C K  Y O U",
        "@sshole go die",
        "This tutorial is amazing!",
        "haramkhor kutta kamina",
    ]

    print("\n" + "=" * 70)
    print("  🧪 BAD WORDS FILTER — TEST RESULTS")
    print("=" * 70)

    for t in test_cases:
        res = BadWordsFilter.check(t)
        flag = "🚫 BLOCKED" if res["flagged"] else "✅ SAFE   "
        severity = f"[{res['severity']:>7s}]" if res["flagged"] else "         "
        matched = ", ".join(res["matched"][:5]) if res["matched"] else ""
        print(f"  {flag} {severity}  {t}")
        if matched:
            print(f"                           ↳ matched: {matched}")

    print("=" * 70)