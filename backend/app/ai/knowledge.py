"""Curated primary-care guidance snippets aligned with WHO / DGHS Bangladesh public health advice.

Strictly educational triage guidance — NO prescription drugs or numeric dosages.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class KnowledgeSnippet:
    id: str
    topic: str
    keywords: list[str]
    guidance_bn: str
    guidance_en: str


KNOWLEDGE_BASE: list[KnowledgeSnippet] = [
    KnowledgeSnippet(
        id="kb_fever",
        topic="fever",
        keywords=["fever", "জ্বর", "গরম"],
        guidance_bn=(
            "হালকা জ্বরে পর্যাপ্ত বিশ্রাম নিন, পরিষ্কার পানি ও তরল খাবার বেশি খান এবং হালকা পোশাক পরুন। "
            "জ্বর ৩ দিনের বেশি থাকলে, খুব বেশি বেড়ে গেলে, অথবা ফুসকুড়ি/রক্তপাত/তীব্র দুর্বলতা থাকলে দ্রুত ডাক্তার দেখান (16263)।"
        ),
        guidance_en=(
            "For mild fever, rest well, drink plenty of clean fluids, and wear light clothing. "
            "Consult a doctor or call 16263 if fever lasts over 3 days, becomes very high, or comes with rash, bleeding, or severe weakness."
        ),
    ),
    KnowledgeSnippet(
        id="kb_cold_cough",
        topic="cough",
        keywords=["cough", "cold", "কাশি", "সর্দি"],
        guidance_bn=(
            "সাধারণ সর্দি-কাশিতে কুসুম গরম পানি, গার্গল ও পর্যাপ্ত বিশ্রাম আরাম দিতে পারে। "
            "শ্বাসকষ্ট, বুকে ব্যথা বা ১ সপ্তাহের বেশি কাশি থাকলে অবশ্যই চিকিৎসকের পরামর্শ নিন।"
        ),
        guidance_en=(
            "For common cold or mild cough, warm fluids, rest, and gentle throat care can help. "
            "See a doctor if you develop breathing trouble, chest pain, or cough lasting longer than a week."
        ),
    ),
    KnowledgeSnippet(
        id="kb_headache",
        topic="headache",
        keywords=["headache", "মাথাব্যথা", "মাথা ব্যথা", "মাতাত বেথা"],
        guidance_bn=(
            "সাধারণ মাথাব্যথায় পর্যাপ্ত পানি পান করুন, নীরব ও কম আলোর জায়গায় বিশ্রাম নিন এবং স্ক্রিন সময় কমান। "
            "হঠাৎ তীব্র মাথাব্যথা, জ্বর, ঘাড় শক্ত হওয়া, বমি বা দৃষ্টি ঝাপসা হলে দ্রুত হাসপাতালে যান।"
        ),
        guidance_en=(
            "For minor headaches, hydrate, rest in a quiet dim space, and take a break from screens. "
            "Seek urgent care for sudden severe headache, fever, stiff neck, vomiting, or blurred vision."
        ),
    ),
    KnowledgeSnippet(
        id="kb_diarrhea",
        topic="diarrhea",
        keywords=["diarrhea", "ডায়রিয়া", "পাতলা পায়খানা", "বমি", "vomit"],
        guidance_bn=(
            "পাতলা পায়খানা বা বমিতে পানিশূন্যতা রোধে প্যাকেটের নির্দেশনা অনুযায়ী খাবার স্যালাইন (ORS) ও পরিষ্কার পানি পান করুন। "
            "প্রস্রাব কমে যাওয়া, অতিরিক্ত দুর্বলতা, রক্ত পায়খানা বা বারবার বমি হলে দ্রুত স্বাস্থ্যকেন্দ্রে যান।"
        ),
        guidance_en=(
            "Prevent dehydration by taking oral rehydration solution (ORS) prepared per packet instructions along with clean water. "
            "Seek medical care quickly for reduced urination, severe weakness, blood in stool, or persistent vomiting."
        ),
    ),
    KnowledgeSnippet(
        id="kb_emergency",
        topic="emergency",
        keywords=["chest_pain", "breathing_difficulty", "unconsciousness", "stroke", "বুক", "শ্বাস", "অজ্ঞান"],
        guidance_bn="জরুরি বিপদ চিহ্নে (বুক ব্যথা, শ্বাসকষ্ট, অজ্ঞান, স্ট্রোকের লক্ষণ) বিলম্ব না করে 999 বা 16263-এ কল করুন অথবা নিকটস্থ হাসপাতালের জরুরি বিভাগে যান।",
        guidance_en="For red-flag warning signs (chest pain, breathing difficulty, unconsciousness, stroke signs), call 999 or 16263 immediately or go to the nearest emergency room.",
    ),
]


def retrieve_guidance(symptoms: list[str], query_text: str, language: str = "bn", top_k: int = 3) -> list[str]:
    lower = query_text.lower()
    scored: list[tuple[int, KnowledgeSnippet]] = []
    for item in KNOWLEDGE_BASE:
        score = 0
        for kw in item.keywords:
            if kw.lower() in lower:
                score += 2
            if any(kw.lower() == s.lower() for s in symptoms):
                score += 3
        if score > 0:
            scored.append((score, item))

    scored.sort(key=lambda x: x[0], reverse=True)
    selected = [s[1] for s in scored[:top_k]]
    if not selected:
        return []
    return [item.guidance_en if language == "en" else item.guidance_bn for item in selected]
