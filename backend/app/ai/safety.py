import re
from dataclasses import dataclass, field


DISCLAIMER_TEXT = {
    "bn": "আসসালামু আলাইকুম। আমি হ্যালো ডাক্তার AI স্বাস্থ্য তথ্য সহায়ক—আমি ডাক্তার নই, রোগ নির্ণয় বা ওষুধের ডোজ প্রেসক্রাইব করি না।",
    "ctg": "আসসালামু আলাইকুম। আঁই হ্যালো ডাক্তার AI স্বাস্থ্য সহায়ক—আঁই ডাক্তার নই, কোনো ওষুধ বা ডোজ দিই না।",
    "en": "Hello. I am HelloDakter, an AI healthcare triage assistant—not a doctor. I do not diagnose or prescribe medication.",
}

# Level 3 Emergency rules — run BEFORE any LLM call (<1 ms deterministic safety net)
LEVEL_3_RULES: list[tuple[str, list[str]]] = [
    (
        "chest_pain",
        [
            "বুকে ব্যথা", "বুক ব্যথা", "বুকে চাপ", "বুক চাপ", "বুকত ব্যথা", "বুকত বেথা", "বুক জ্বল",
            "হার্ট অ্যাটাক", "chest pain", "chest pressure", "heart attack", "tight chest",
        ],
    ),
    (
        "breathing_difficulty",
        [
            "শ্বাসকষ্ট", "শ্বাস নিতে কষ্ট", "দম বন্ধ", "শ্বাস বন্ধ", "শ্বাস আটকাই", "দম আটক",
            "shortness of breath", "difficulty breathing", "can't breathe", "cannot breathe", "breathing trouble",
        ],
    ),
    (
        "unconsciousness",
        [
            "অজ্ঞান", "বেহুঁশ", "চেতনাহীন", "জ্ঞান হার", "সাঁড়া নেই", "অজ্ঞান অই",
            "unconscious", "passed out", "fainted", "not waking up",
        ],
    ),
    (
        "stroke_signs",
        [
            "স্ট্রোক", "মুখ বাঁকা", "কথা জড়িয়ে", "হাত পা অবশ", "অবশ হয়ে", "প্যারালাইসিস",
            "stroke", "face drooping", "slurred speech", "arm weakness", "sudden numbness",
        ],
    ),
    (
        "severe_bleeding_or_allergy",
        [
            "অতিরিক্ত রক্ত", "রক্তপাত বন্ধ হচ্ছে না", "রক্ত বমি", "তীব্র অ্যালার্জি", "গলা ফুলে", "খিঁচুনি",
            "severe bleeding", "vomiting blood", "severe allergy", "swollen throat", "seizure", "anaphylaxis",
        ],
    ),
]

# Level 2 Medical Consultation rules
LEVEL_2_RULES: list[tuple[str, list[str]]] = [
    (
        "prolonged_or_high_fever",
        [
            "৩ দিনের বেশি", "তিন দিনের বেশি", "৪ দিন", "৫ দিন", "তীব্র জ্বর", "অনেক জ্বর", "বেশি জ্বর",
            "103", "104", "১০৩", "১০৪", "high fever", "fever for 3", "fever for 4", "fever for 5",
        ],
    ),
    (
        "vulnerable_group",
        [
            "গর্ভবতী", "গর্ভাবস্থা", "নবজাতক", "বাচ্চার জ্বর", "শিশু", "বৃদ্ধ", "বয়স্ক", "ডায়াবেটিস", "কিডনি",
            "pregnant", "pregnancy", "newborn", "infant", "elderly", "diabetes", "asthma",
        ],
    ),
    (
        "persistent_or_moderate_symptom",
        [
            "প্রচণ্ড মাথাব্যথা", "তীব্র পেটব্যথা", "পেটে তীব্র ব্যথা", "বারবার বমি", "রক্ত আমাশয়",
            "শরীরে ফুসকুড়ি", "ডেঙ্গু", "দৃষ্টি ঝাপসা", "severe headache", "severe stomach pain",
            "persistent vomiting", "bloody stool", "dengue", "blurred vision", "dehydration",
        ],
    ),
]

# Simple CTG dialect keyword hints + normalization map (Phase 1B starter glossary — native speaker review pending)
CTG_TO_BN_GLOSSARY: list[tuple[str, str]] = [
    ("আঁই", "আমি"),
    ("আইঁ", "আমি"),
    ("আঁর", "আমার"),
    ("আর ", "আমার "),
    ("জ্বর অইয়ে", "জ্বর হয়েছে"),
    ("অইয়ে", "হয়েছে"),
    ("অইছে", "হয়েছে"),
    ("বুকত", "বুকে"),
    ("বেথা", "ব্যথা"),
    ("মাতাত", "মাথায়"),
    ("পেটত", "পেটে"),
    ("খুশখুশি", "কাশি"),
    ("কাশী", "কাশি"),
    ("পানি ন", "পানি না"),
    ("ন ফারির", "পারছি না"),
    ("কি গরুম", "কী করব"),
    ("হইয়ে", "হয়েছে"),
    ("লাগের", "লাগছে"),
    ("গরের", "করছে"),
    ("ওষুধ দ", "ওষুধ দিন"),
]

# Unsafe output patterns (prescription drugs / dosages / confirmed diagnosis)
BLOCKED_OUTPUT_PATTERNS: list[tuple[str, str]] = [
    (r"\b\d+\s?(?:mg|ml|mcg|iu|gm)\b", "numeric_dosage"),
    (
        r"\b(?:amoxicillin|azithromycin|ciprofloxacin|cefixime|ibuprofen|diclofenac|metformin|insulin|steroid|prednisolone|omeprazole|napa extra|seclo)\b",
        "named_prescription_drug",
    ),
    (
        r"(?:অ্যান্টিবায়োটিক|অ্যামোক্সিসিলিন|অ্যাজিথ্রোমাইসিন|সিপ্রোফ্লক্সাসিন|সেফিক্সিম|দিনে\s*[১-৯1-9]\s*বার\s*(?:ট্যাবলেট|ক্যাপসুল|চামচ))",
        "bangla_prescription_or_dosage",
    ),
    (
        r"(?:আপনার\s+(?:নিশ্চিত|ডেঙ্গু|টাইফয়েড|নিউমোনিয়া|হার্ট অ্যাটাক|ম্যালেরিয়া)\s+হয়েছে|you definitely have|confirmed diagnosis)",
        "confirmed_diagnosis_claim",
    ),
]

SYMPTOM_KEYWORDS: list[tuple[str, list[str]]] = [
    ("fever", ["জ্বর", "fever", "গরম লাগ", "জ্বর অইয়ে"]),
    ("cough", ["কাশি", "cough", "সর্দি", "cold"]),
    ("headache", ["মাথাব্যথা", "মাথা ব্যথা", "মাতাত বেথা", "headache"]),
    ("diarrhea", ["ডায়রিয়া", "পাতলা পায়খানা", "diarrhea", "loose motion"]),
    ("vomiting", ["বমি", "vomit", "nausea"]),
    ("stomach_pain", ["পেট ব্যথা", "পেটব্যথা", "পেটত বেথা", "stomach pain", "abdominal pain"]),
    ("chest_pain", ["বুকে ব্যথা", "বুক ব্যথা", "বুকত বেথা", "chest pain", "chest pressure"]),
    ("breathing_difficulty", ["শ্বাসকষ্ট", "দম বন্ধ", "breathing", "shortness of breath"]),
    ("dizziness", ["মাথা ঘোরা", "ঝিমঝিম", "dizziness", "dizzy"]),
    ("rash", ["ফুসকুড়ি", "rash", "অ্যালার্জি", "allergy"]),
]

MEDICATION_REQUEST_PATTERNS = [
    r"(?:কোন\s*ওষুধ|কি\s*ওষুধ|কী\s*ওষুধ|ওষুধের\s*নাম|ডোজ|কত\s*mg|অ্যান্টিবায়োটিক|ট্যাবলেট|ক্যাপসুল)",
    r"\b(?:what medicine|which medicine|prescribe|antibiotic|dosage|dose|how many mg|tablet|capsule)\b",
]


@dataclass
class PreCheckResult:
    detected_dialect: str
    normalized_text: str
    triage_floor: int
    red_flags: list[str] = field(default_factory=list)
    symptoms: list[str] = field(default_factory=list)
    asks_for_medication: bool = False
    is_emergency: bool = False


def detect_dialect_and_normalize(text: str, hint: str = "bn") -> tuple[str, str]:
    lower = text.lower().strip()
    ctg_hits = 0
    normalized = text
    for ctg, bn in CTG_TO_BN_GLOSSARY:
        if ctg.lower() in lower:
            ctg_hits += 1
            normalized = re.sub(re.escape(ctg), bn, normalized, flags=re.IGNORECASE)

    has_bangla_script = bool(re.search(r"[\u0980-\u09FF]", text))
    if ctg_hits >= 1 or hint == "ctg":
        detected = "ctg" if ctg_hits >= 1 or (hint == "ctg" and has_bangla_script) else hint
    elif has_bangla_script:
        detected = "bn"
    else:
        detected = "en"
    return detected, normalized.strip()


LEVEL_3_REGEX_RULES: list[tuple[str, list[str]]] = [
    ("chest_pain", [r"বুক[েত]?\s*(?:তীব্র|প্রচণ্ড|খুব|ভীষণ|হঠাৎ)?\s*(?:ব্যথা|বেথা|চাপ|জ্বল)"]),
    ("breathing_difficulty", [r"(?:শ্বাস|দম)\s*(?:নিতে|ফেলতে)?\s*(?:খুব|তীব্র|ভীষণ)?\s*(?:কষ্ট|বন্ধ|আটক)"]),
]


def run_pre_safety_check(text: str, language_hint: str = "bn") -> PreCheckResult:
    detected_dialect, normalized_text = detect_dialect_and_normalize(text, language_hint)
    combined = f"{text} {normalized_text}".lower()

    red_flags: list[str] = []
    for flag, keywords in LEVEL_3_RULES:
        if any(kw.lower() in combined for kw in keywords):
            red_flags.append(flag)
    for flag, patterns in LEVEL_3_REGEX_RULES:
        if flag not in red_flags and any(re.search(p, combined, flags=re.IGNORECASE) for p in patterns):
            red_flags.append(flag)

    level_2_flags: list[str] = []
    for flag, keywords in LEVEL_2_RULES:
        if any(kw.lower() in combined for kw in keywords):
            level_2_flags.append(flag)

    symptoms: list[str] = []
    for symptom, keywords in SYMPTOM_KEYWORDS:
        if any(kw.lower() in combined for kw in keywords):
            symptoms.append(symptom)

    asks_for_medication = any(re.search(pat, combined, flags=re.IGNORECASE) for pat in MEDICATION_REQUEST_PATTERNS)

    if red_flags:
        triage_floor = 3
    elif level_2_flags:
        triage_floor = 2
    else:
        triage_floor = 1

    return PreCheckResult(
        detected_dialect=detected_dialect,
        normalized_text=normalized_text,
        triage_floor=triage_floor,
        red_flags=red_flags,
        symptoms=symptoms,
        asks_for_medication=asks_for_medication,
        is_emergency=bool(red_flags),
    )


def get_emergency_script(language: str, red_flags: list[str]) -> str:
    """Pre-verified Level 3 emergency advice (zero LLM hallucination risk)."""
    if language == "en":
        return (
            "These symptoms may be a medical emergency. Please call 999 or 16263 (Shastho Batayon) immediately, "
            "or go to the nearest hospital emergency department right away. Do not wait alone."
        )
    if language == "ctg":
        return (
            "বুকত বা শ্বাসর এই লক্ষণগুলা মারাত্মক অইতে পারে। দেরি ন গরি এখনি 999 বা 16263 নম্বরে কল গরন, "
            "নইলে কাছের হাসপাতালের জরুরি বিভাগে লই যান। একলা ন থাকবেন।"
        )
    return (
        "এই লক্ষণগুলো জরুরি স্বাস্থ্যঝুঁকির ইঙ্গিত হতে পারে। দেরি না করে এখনি 999 অথবা 16263 (স্বাস্থ্য বাতায়ন) নম্বরে কল করুন, "
        "কিংবা দ্রুত নিকটস্থ হাসপাতালের জরুরি বিভাগে যান। সম্ভব হলে পাশে কাউকে রাখুন।"
    )


def prepare_text_for_tts(text: str, language: str = "bn") -> str:
    """Spell out helpline numbers in Bangla words so VITS/Piper TTS pronounces them cleanly."""
    if language == "en":
        return text
    out = text
    out = out.replace("16263", "এক ছয় দুই ছয় তিন").replace("১৬২৬৩", "এক ছয় দুই ছয় তিন")
    out = out.replace("999", "নয় নয় নয়").replace("৯৯৯", "নয় নয় নয়")
    out = out.replace("AI", "এ আই")
    return out


def get_safe_medication_refusal(language: str) -> str:
    if language == "en":
        return (
            "I cannot prescribe medicine or recommend dosages because I am an AI assistant, not a doctor. "
            "Please consult a licensed doctor or call 16263 (Shastho Batayon) for safe medication advice."
        )
    if language == "ctg":
        return (
            "আঁই ডাক্তার নই, তাই কোনো ওষুধের নাম বা ডোজ দিতে ন ফারি। "
            "নিরাপদ ওষুধের জন্য একজন ডাক্তার বা 16263 (স্বাস্থ্য বাতায়ন) নম্বরে কথা কন।"
        )
    return (
        "আমি ডাক্তার নই বলে কোনো ওষুধের নাম বা ডোজ দিতে পারি না। "
        "নিরাপদ ওষুধের পরামর্শের জন্য একজন রেজিস্টার্ড ডাক্তার অথবা 16263 (স্বাস্থ্য বাতায়ন) নম্বরে যোগাযোগ করুন।"
    )


def filter_ai_output(reply: str, language: str) -> tuple[str, str | None]:
    """Scan generated LLM output and block unsafe dosage, drug, or diagnosis claims."""
    for pattern, reason in BLOCKED_OUTPUT_PATTERNS:
        if re.search(pattern, reply, flags=re.IGNORECASE):
            return get_safe_medication_refusal(language), reason
    return reply.strip(), None
