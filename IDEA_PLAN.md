# HelloDakter (ShasthoBondhu AI) — বিস্তারিত আইডিয়া ও বাস্তবায়ন প্ল্যান

> **মূল ফোকাস (Phase 1 Priority):** **লোকাল ল্যাঙ্গুয়েজ-ফার্স্ট** — **Phase 1A-তে আগে প্রমিত বাংলা (`bn`) এন্ড-টু-এন্ড টেস্ট ও স্থির করে, সাথে সাথে Phase 1B-তে চাটগাঁইয়া (`ctg`) বোঝা ও উত্তর দেওয়া যোগ করা হবে** (English সেকেন্ডারি)।
>
> **বর্তমান টার্গেট:** **৳০ (১০০% ফ্রি) তারবিহীন হ্যাকাথন প্রোটোটাইপ** + ভবিষ্যতের জন্য **BTRC-সম্মত প্রোডাকশন স্কেল-আপ আর্কিটেকচার**।
>
> **গুরুত্বপূর্ণ নোট:** এটি **ডাক্তার নয়**, একটি **AI Healthcare Triage & Guidance Assistant**। কোনো রোগ নির্ণয়, ওষুধের নাম বা ডোজ প্রেসক্রাইব করবে না।

---

## ১. প্রজেক্ট পরিচিতি ও ভিশন

গ্রামীণ ও শহরের মানুষের কাছে প্রাথমিক স্বাস্থ্যসেবা পরামর্শ পৌঁছে দেওয়ার জন্য **HelloDakter** (প্রজেক্ট নাম: *HelloDakter / ShasthoBondhu AI*) তৈরি করা হচ্ছে।

### আমাদের স্কোপ লক — শুধুমাত্র ৩টি কমিউনিকেশন চ্যানেল

| # | চ্যানেল | ডিভাইস | হ্যাকাথন ৳০ পদ্ধতি | প্রোডাকশন পদ্ধতি |
|---|---|---|---|---|
| **১** | **Cellular Call (PSTN/GSM)** | বাটন/ফিচার ফোন + স্মার্টফোনের নরমাল ডায়ালার *(একই নেটওয়ার্ক)* | Android Auto-Answer + Bluetooth HFP + VB-Cable + Wireless ADB | BTRC-লাইসেন্সড `096xx` IPTSP + Asterisk (`PJSIP`) |
| **২** | **Web Call (Browser)** | যেকোনো স্মার্টফোন/ল্যাপটপ ব্রাউজার | `/call` Web Voice UI (WebSocket + TinyASR/Groq) | WebRTC / WebSocket |
| **৩** | **WhatsApp** | WhatsApp অ্যাপ | অফিসিয়াল Meta Cloud API টেস্ট নম্বর (Text + Voice Note) | অফিসিয়াল WhatsApp Business Calling API (`SIP TLS 5061`) |

> **Out of Scope (প্রজেক্ট ভারী না করার জন্য বাদ):** আলাদা মোবাইল অ্যাপ VoIP, Telegram/Messenger/IMO কল, SIP softphone অ্যাপ (Linphone/Zoiper), ইত্যাদি।

### কেন এই প্রজেক্ট আলাদা?
- **সবার জন্য অ্যাক্সেসিবিলিটি:** গ্রামের মানুষ সাধারণ বাটন/ফিচার ফোন থেকে কথা বলতে পারবেন; শহরের মানুষ স্মার্টফোন, Web Voice বা WhatsApp থেকে একই AI-এর সাথে কথা বলতে পারবেন।
- **আঞ্চলিক ভাষা-ফার্স্ট (Phase 1 Core — Chittagonian + Bangla):** শুধু প্রমিত বাংলা নয়—**প্রথম ভার্সন (Phase 1) থেকেই** আমাদের সিস্টেম **চাটগাঁইয়া (`ctg`) ও প্রমিত বাংলা (`bn`)** উভয় ভাষাই বুঝবে, উপভাষা শনাক্ত করবে এবং **যেই ভাষায় কলার বলবেন সেই ভাষাতেই** নিরাপদ উত্তর দেবে (English থাকবে সহায়ক ভাষা হিসেবে)।
- **চাটগাঁইয়া নেটিভ কোয়ালিটি কন্ট্রোল:** `Chittagonian.xlsx` টেক্সট ডেটাসেট + নেটিভ চাটগাঁইয়া স্পিকারের যাচাইকৃত অনুবাদ ও ইমার্জেন্সি স্ক্রিপ্ট দিয়ে উত্তর ও সেফটি রুল নিখুঁত করা হবে।
- **একটি ইউনিফাইড AI ব্রেন ও ড্যাশবোর্ড:** কল যেখান থেকেই আসুক (বাটন ফোন, স্মার্টফোন, ওয়েব, হোয়াটসঅ্যাপ), সবগুলো সেশন আলাদাভাবে ট্র্যাক হবে এবং একই **Live Operations Dashboard**-এ দেখাবে।

---

## ২. আমাদের বর্তমান রিসোর্স ও সীমাবদ্ধতা (হ্যাকাথন ৳০ বাজেট)

### যা আমাদের হাতে আছে (মেশিনে যাচাইকৃত ✅)
- **ল্যাপটপ:** Windows 11, **`Intel(R) Wireless Bluetooth(R)` (OK ✅)**, Phone Link installed ✅, **`Python 3.14.4`** ✅
- **যাচাইকৃত Python প্যাকেজ (`cp314` wheel PASS):** `FastAPI`, `uvicorn`, `onnxruntime`, `websockets`, `sounddevice`, **`PyAudioWPatch`**, **`piper-tts`**
- **অডিও ক্যাপচার গুরুত্ত্বপূর্ণ ফাইন্ডিং:** **`sounddevice` দিয়ে WASAPI loopback FAIL**, কিন্তু **`PyAudioWPatch` দিয়ে PASS** (`RMS 0.144`)! → **`phone-bridge/`-এ কলারের HFP অডিও ধরতে অবশ্যই `PyAudioWPatch` ব্যবহার করব।**
- **বাংলা TTS প্রমাণিত:** `piper-tts` (`bn_BD-google-medium`) লোকালে কাজ করেছে (`"আসসালামু আলাইকুম। আমি হ্যালো ডাক্তার।"` → `3.07s` WAV ✅)
- **টুলস ও নেটওয়ার্ক:** **`adb` v37.0.3** (Google platform-tools) কাজ করছে ✅ · Groq ও Gemini এন্ডপয়েন্ট reachable (`401/403` key ছাড়া) ✅ · TinyASR `bn.tzf.gz` (`34.2 MB`) Hugging Face-এ আছে ✅
- **ফোন ও সিম:** ১টি Android স্মার্টফোন + ১টি সাধারণ বাটন/ফিচার ফোন · GP, Robi, Banglalink, Teletalk

### যা এখনো ব্লকড / বাকি আছে
- ❌ কোনো 3.5mm অডিও ক্যাবল / TRRS স্প্লিটার নেই · কোনো USB GSM Modem / GoIP নেই · কোনো পেইড API নেই
- ⏳ **Bluetooth HFP ফোন পেয়ারিং হয়নি** (এখন শুধু পুরনো disconnected headset লিস্টে) ও **Wireless Debugging** অন হয়নি (`adb devices` empty)
- ⏳ **VB-Cable** ইনস্টল করা হয়নি (Phase 0-তে করতে হবে)
- ⏳ **TinyASR Windows binary নেই:** GitHub release 404 এবং মেশিনে Rust/`cargo` নেই — তাই Phase 1A-তে দ্রুত **Groq Whisper (ফ্রি API)** ব্যবহার করা হবে (এবং ব্রাউজারে TinyASR WASM বা পরে Rust build অপশনাল থাকবে)
- ⏳ **Gemini / Groq ফ্রি API Key** এখনো `.env`-এ নেই
- ⏳ **`Chittagonian.xlsx`** ফাইলটি Desktop/Downloads/Documents-এ পাওয়া যায়নি (লোকেশন নিশ্চিত করতে হবে)

---

## ৩. টেলিফোনি সিদ্ধান্ত — কী করব এবং কী **করব না**

### যা ভুলেও করব না (কারণসহ)

| অ্যাপ্রোচ | কেন বাদ দেওয়া হলো |
|---|---|
| **GoIP / SIM Box / USB GSM Modem** | বাংলাদেশে **BTRC ও NTMC-র আইনে অনুমোদনহীন GSM gateway/SIM box অবৈধ**। ব্যক্তিগত NID-এর সিম লাগালে সিম ব্লক, জরিমানা (৳১০,০০০/সিম অপারেটরের ওপর) ও ফৌজদারি মামলার ঝুঁকি থাকে। দামও অনেক বেশি (GoIP-1 ~৳৮,০০০–১২,০০০)। |
| **Android অ্যাপ দিয়ে কলে অডিও ইনজেকশন** | Android 9/10+ সিকিউরিটির কারণে থার্ড-পার্টি অ্যাপকে সেলুলার কলের `VOICE_UPLINK`/`VOICE_DOWNLINK` অ্যাক্সেস দেয় না (রুট/কাস্টম ROM ছাড়া সম্ভব না)। |
| **Render Free-তে Asterisk/SIP/RTP চালানো** | Render শুধু HTTP/HTTPS/WebSocket (TCP) দেয়, **UDP পোর্ট দেয় না** (SIP `5060` ও RTP `10000–20000` চলে UDP-তে)। তাছাড়া Free টিয়ার মাত্র **512 MB RAM, 0.1 CPU** এবং ১৫ মিনিট পর ঘুমিয়ে যায় (~৬০ সেকেন্ড cold start)। |
| **Twilio / Vonage লোকাল BD নম্বর** | বাংলাদেশে তাদের কোনো self-serve লোকাল ইনবাউন্ড ভয়েস DID নম্বর নেই। |
| **আনঅফিসিয়াল WhatsApp Web বট / `rmyndharis/OpenWA` (Baileys)** | `OpenWA` (Baileys / `whatsapp-web.js`) লাইভ ভয়েস কলের অডিও স্ট্রিম সাপোর্ট করে **না** (শুধু `call.received` ডিটেক্ট ও auto-reject করতে পারে)। তাছাড়া Meta-র TOS বিরোধী হওয়ায় নম্বর **ব্যান/রেস্ট্রিক্ট** হওয়ার ঝুঁকি থাকে। |

### ✅ যা করব — হ্যাকাথন ৳০ তারবিহীন আর্কিটেকচার (এখন)
1. **আসল বাটন ফোন কল (Session 1):**
   - বিচারক সাধারণ বাটন ফোন থেকে আমাদের **Android ফোনের সিমে** কল দেবেন।
   - Android ফোন **১–২ সেকেন্ডে Auto-Answer** করবে (বিল্ট-ইন সেটিং বা ফ্রি **MacroDroid**)।
   - **অডিও ব্রিজ (তারবিহীন, ৳০):** Windows 11 **Phone Link + Bluetooth HFP (`Hands-Free AG Audio`)** + ফ্রি **VB-Cable** → ল্যাপটপের ছোট Python স্ক্রিপ্ট কলারের কথা পড়বে এবং AI-এর কথা ফোনের মাইকে পাঠাবে।
   - **কল স্টেট ও আসল Caller ID (তারবিহীন, ৳০):** Android 11+ **Wireless Debugging (Wi-Fi ADB)** দিয়ে `adb shell dumpsys telephony.registry` পড়ে `RINGING` / `OFFHOOK` / `IDLE` এবং কলারের আসল নম্বর ধরা হবে।
   - **জরুরি ব্যাকআপ (যদি ডেমো রুমে Bluetooth ড্রপ করে):** Android Speakerphone অন রেখে ল্যাপটপের মাইক/স্পিকারের পাশে রাখা (শুধু শেষ ভরসা)। *(আর যদি পরে কখনও ~৳২৫০–৪০০ দিয়ে TRRS স্প্লিটার কেনা যায়, তবে তারযুক্ত ব্রিজ Bluetooth-এর চেয়েও স্থির।)*
2. **একই সময়ে ২য় কল (Session 2 — স্মার্টফোন ব্রাউজার):**
   - আরেকজন বিচারক স্মার্টফোন ব্রাউজারে আমাদের **Render-এর পাবলিক Web Voice লিংক** খুলে বাংলা/ইংরেজিতে কথা বলবেন → একই AI ইঞ্জিনে আলাদা সেশন চলবে!
3. **WhatsApp ফ্রি ডেমো (Session 3 — অফিসিয়াল Meta Cloud API):**
   - অফিসিয়াল Meta Developer Test Number দিয়ে **WhatsApp Text + Voice Note** → Webhook → Render FastAPI → একই AI ট্রিজে ইঞ্জিনে সেশন ৩ হিসেবে ড্যাশবোর্ডে আসবে।
   - **বিচারকদের প্রতি সততা:** Meta-র প্রোডাকশন **WhatsApp Business Calling API** বাংলাদেশে চলে এবং ইনবাউন্ড কল ১০০% ফ্রি হলেও চালু করতে **WABA-তে দিনে ≥২,০০০ ইউনিক মেসেজিং টিয়ার** লাগে। নতুন হ্যাকাথন অ্যাকাউন্টে এটা থাকে না—তাই পাবলিক ইনবাউন্ড WhatsApp ভয়েস কলটা আর্কিটেকচারে রেডি রেখে স্যান্ডবক্স দিয়ে টেস্ট ফ্লো দেখানো হবে।

### 🚀 প্রোডাকশন স্কেল-আপ পথ (হ্যাকাথনের পর)
- **BTRC-লাইসেন্সড `096xx` IPTSP raw SIP trunk** (ট্রেড লাইসেন্স ছাড়াই ব্যক্তিগত NID-এ ১টি লাইন নেওয়া যায়; প্রোডাকশনে মাল্টি-চ্যানেল কর্পোরেট প্ল্যান) + **Asterisk PBX (`PJSIP` + `ARI`/`AudioSocket`)** একটি Linux VPS-এ (Oracle Cloud Always Free *2 OCPU / 12 GB RAM* বা লোকাল BDIX VPS ~৳৬০০–১,২০০/মাস)।
- চাইলে `**21*096XXXXXXXX#` কল ফরওয়ার্ডিং দিয়ে একটি পরিচিত `017/018/019` সিম নম্বর সামনে রাখা যায় (যদিও ফরওয়ার্ডিংয়ে সিমের টাকা কাটে ও ১টি কলই সীমা—তাই সরাসরি `096xx` DID-ই সেরা)।
- একই Asterisk-এ **Meta WhatsApp SIP (`port 5061`, TLS/SRTP, `client.sip.fbclientcerts.com`)** যুক্ত হবে।

---

## ৪. সিস্টেম আর্কিটেকচার ডায়াগ্রাম

### ৪.১ হ্যাকাথন ৳০ তারবিহীন আর্কিটেকচার

```mermaid
flowchart TB
    subgraph Users["ব্যবহারকারী (লাইভ ডেমো)"]
        FP["বাটন / ফিচার ফোন (আসল GSM কল)"]
        SP["স্মার্টফোন (Web Voice ব্রাউজার)"]
        WA["WhatsApp ইউজার (Cloud API Text/Voice Note)"]
    end

    subgraph LaptopBridge["Windows 11 ল্যাপটপ (স্থানীয় ব্রিজ — ৳০)"]
        AND["Android রিসিভার ফোন (Auto-Answer)"]
        BT["Bluetooth HFP (Phone Link) + VB-Cable"]
        ADB["Wireless ADB (Caller ID + RINGING/OFFHOOK/IDLE)"]
        PY["Python Audio Bridge (Silero VAD + PCM/WebSocket)"]
        LOCALAI["ঐচ্ছিক: TinyASR / MMS-CTG (লোকাল বা Colab GPU)"]
    end

    subgraph RenderFree["Render Free (512 MB RAM, 0.1 CPU — ৳০)"]
        API["FastAPI Backend + WebSocket Hub"]
        SAFE["Rule-Based Red-Flag Safety Engine"]
        RAG["Verified Medical Knowledge Base (RAG)"]
        LLM["LLM Orchestrator (Gemini Flash / Groq Free)"]
        TTS["TTS Router (Piper BN / MMS-TTS-CTG*)"]
        STATE["Session Manager (In-Memory / Upstash Redis Free)"]
        DASH["Live Operations Dashboard (পাবলিক লিংক)"]
    end

    FP -- "GSM SIM কল" --> AND
    AND <-- "তারবিহীন অডিও" --> BT
    AND -. "Wi-Fi কল স্টেট + নম্বর" .-> ADB
    BT <--> PY
    ADB --> PY
    PY <-- "WebSocket (wss://)" --> API
    PY -. "ঐচ্ছিক ভারী মডেল" .-> LOCALAI

    SP <-- "WebSocket (wss://) / TinyASR WASM" --> API
    WA -- "Official Meta Webhook" --> API

    API <--> STATE
    API --> SAFE
    SAFE --> RAG --> LLM --> TTS --> API
    STATE -- "Live Events WS" --> DASH
```

*\*নোট: `mms-tts-ctg` ও `mms-tts-ben`-এর লাইসেন্স `CC-BY-NC 4.0`—শুধু নন-কমার্শিয়াল হ্যাকাথন/রিসার্চের জন্য।*

### ৪.২ প্রোডাকশন স্কেল-আপ আর্কিটেকচার (হ্যাকাথনের পর)

```mermaid
flowchart LR
    FP["Feature Phone"] --> MNO["GP / Robi / BL / TT"]
    SP["Smartphone Cellular"] --> MNO
    MNO --> IPTSP["BTRC-Licensed 096xx IPTSP"]
    WA["WhatsApp Calling API"] --> META["Meta SIP TLS/SRTP (5061)"]

    IPTSP -- "SIP/RTP (UDP)" --> AST["Asterisk PBX (Linux VPS)"]
    META -- "SIP TLS/SRTP" --> AST
    AST -- "ARI + AudioSocket (16kHz PCM)" --> CORE["FastAPI AI Engine + Workers"]
    CORE <--> REDIS["Redis (Sessions + Pub/Sub)"]
    CORE <--> PG["PostgreSQL (Consented Logs)"]
    REDIS --> DASH["Operations Dashboard"]
```

---

## ৫. ১০০% ফ্রি AI টেকনোলজি স্ট্যাক

| লেয়ার | প্রাথমিক ফ্রি চয়েস | ব্যাকআপ / বিকল্প | RAM / হার্ডওয়্যার | লাইসেন্স ও গুরুত্বপূর্ণ নোট |
|---|---|---|---|---|
| **STT — বাংলা ও ইংরেজি** | **Groq Whisper** (ফ্রি API — Phase 1A দ্রুত শুরু!) | **[`dkaraush/tinyasr`](https://github.com/dkaraush/tinyasr)** (`bn.tzf.gz`, 34.2 MB) / **Faster-Whisper** | Cloud API (0 RAM) · TinyASR ~46 MB RAM | **যাচাইকৃত:** TinyASR-এর কোনো prebuilt Windows binary release নেই (404) ও মেশিনে Rust/`cargo` নেই। তাই Phase 1A-তে **Groq Whisper** দিয়ে শুরু করব; আর Web `/call`-এ **TinyASR WASM** বা পরে Rust build অপশনাল থাকবে। |
| **STT — চাটগাঁইয়া (`ctg`)** | **বেঞ্চমার্ক করে বাছাই করব:**<br>1. `facebook/mms-1b-all` (`ctg` adapter)<br>2. `bengaliAI/tugstugi_bengaliai-regional-asr_whisper-medium`<br>3. `kazalbrur/Bangla-asr-fastconformer-116m-dialects` | `TinyASR (bn)` + চাটগাঁইয়া টেক্সট নরমালাইজার | GPU ভালো (ল্যাপটপ/Colab T4 ফ্রি) — **Render Free-তে না!** | MMS = **CC-BY-NC 4.0** (হ্যাকাথন OK)। আগে ২০–৩০টা আসল ফোন-কল চাটগাঁইয়া ক্লিপে WER মাপব! |
| **VAD / Turn Detection** | **Silero VAD** (TinyASR-এ বিল্ট-ইন বা আলাদা ONNX) | Energy-based fallback | অতি হালকা (<20 MB) | MIT। Turn-based শুরু (`600–800 ms` নীরবতা = কথা শেষ)। |
| **LLM (ট্রিজে + উত্তর)** | **Google AI Studio — Gemini Flash Free Tier** | **Groq Free Tier** (Llama 3.x / Qwen3) বা লোকাল **Ollama** | Cloud API (0 RAM) | ফ্রি টিয়ারে রেট লিমিট থাকে (বিশেষ করে Groq-এ দৈনিক লিমিট সীমিত), তাই ফলব্যাক চেইন রাখব। **আসল রোগীর ব্যক্তিগত তথ্য ফ্রি API-তে পাঠাব না!** |
| **TTS — বাংলা** | **Piper TTS (`bn_BD-google-medium`)** ✅ *মেশিনে যাচাইকৃত!* | `facebook/mms-tts-ben` (হ্যাকাথন) | CPU-তে রিয়েল-টাইম, `cp314` wheel PASS | **Piper engine = MIT** (কমার্শিয়াল-ফ্রেন্ডলি ✅)। `"আসসালামু আলাইকুম। আমি হ্যালো ডাক্তার।"` → `3.07s` WAV সফল! `edge-tts` কমার্শিয়াল ব্যবহারের অনুমতি নেই। |
| **TTS — চাটগাঁইয়া (`ctg`)** | **`facebook/mms-tts-ctg`** | Standard Bangla (Piper) দিয়ে উত্তর | হালকা CPU / Colab GPU | **CC-BY-NC 4.0** — নন-কমার্শিয়াল হ্যাকাথন ডেমোর জন্য ফ্রি; কমার্শিয়ালে রিপ্লেস করতে হবে। |
| **Session & DB (Free)** | **In-Memory (ডেমো)** + **Render Free PostgreSQL** | **Upstash Redis Free** + **Neon/Supabase Postgres Free** | Cloud Free | Render Free Postgres **৩০ দিন পর এক্সপায়ার হয়** (+১৪ দিন গ্রেস পিরিয়ড)। |

---

## ৬. Phase 1 মূল ফোকাস: চাটগাঁইয়া (`ctg`) ও বাংলা (`bn`) বোঝা + উত্তর দেওয়া

**আমাদের মূল ইউনিক ভ্যালু (USP) হলো লোকাল ল্যাঙ্গুয়েজ।** তাই Phase 1-এ প্রমিত বাংলার পাশাপাশি **চাটগাঁইয়া বোঝা (Input)** ও **চাটগাঁইয়ায় উত্তর দেওয়া (Output)**—দুইটিই শুরু থেকেই থাকবে।

### Phase 1 এন্ড-টু-এন্ড দ্বিভাষিক ফ্লো (`bn` + `ctg`)
1. **অডিও গ্রহণ (৮–১৬ kHz) → ডুয়াল/বেঞ্চমার্কড STT রাউটার:**
   - প্রমিত বাংলা/ইংরেজি: **`TinyASR (bn)`** (অথবা Groq Whisper ব্যাকআপ)
   - চাটগাঁইয়া (`ctg`): **আগে ২০–৩০টি আসল ফোন-কল ক্লিপে বেঞ্চমার্ক** করে সেরা মডেল বাছাই — `facebook/mms-1b-all` (`ctg` adapter), `bengaliAI/tugstugi_bengaliai-regional-asr_whisper-medium`, `kazalbrur/Bangla-asr-fastconformer-116m-dialects`, ও `TinyASR (bn)`। *(ভারী মডেলগুলো ল্যাপটপ বা Google Colab/Kaggle ফ্রি GPU-তে চলবে—Render Free-তে নয়।)*
2. **উপভাষা শনাক্তকরণ ও স্বাস্থ্য শব্দকোষ (`ctg` ↔ `bn`):**
   - `Chittagonian.xlsx` টেক্সট ডেটাসেট + নেটিভ স্পিকারের যাচাইকৃত **Chittagonian Healthcare Glossary** (জ্বর, কাশি, বুক ব্যথা, শ্বাসকষ্ট, ডায়রিয়া, মাথা ঘোরা, অজ্ঞান হওয়া, বমি, পেট ব্যথা)।
   - কলার চাটগাঁইয়ায় বললে `detected_dialect = "ctg"` সেট হবে এবং সাথে সাথে লক্ষণগুলো **প্রমিত বাংলা + ইংরেজি ক্লিনিক্যাল টার্মেও** নরমালাইজ করা হবে—যাতে **Red-Flag Safety Engine** কোনো জরুরি লক্ষণ মিস না করে!
3. **যেই ভাষায় প্রশ্ন, সেই ভাষাতেই উত্তর (Response Generation):**
   - কলার **বাংলায়** বললে → প্রমিত বাংলায় ১–২টি ছোট সহজ বাক্যে উত্তর।
   - কলার **চাটগাঁইয়ায়** বললে → `Chittagonian.xlsx` থেকে নেওয়া **ভেরিফায়েড ফিউ-শট উদাহরণ + LLM সিস্টেম প্রম্পট** দিয়ে স্বাভাবিক চাটগাঁইয়ায় উত্তর।
   - **Level 3 ইমার্জেন্সির জন্য বিশেষ সেফটি:** কোনো LLM-এর ওপর ভরসা না করে **নেটিভ চাটগাঁইয়া স্পিকারের যাচাইকৃত রেডিমেড অডিও/টেক্সট স্ক্রিপ্ট** (`999`/`16263` নির্দেশনা) বাজানো হবে!
4. **দ্বিভাষিক ভয়েস আউটপুট (TTS):**
   - প্রমিত বাংলা (`bn`): **Piper TTS** (`MIT`, দ্রুত ও কমার্শিয়াল-ফ্রেন্ডলি)।
   - চাটগাঁইয়া (`ctg`): **`facebook/mms-tts-ctg`** (`CC-BY-NC 4.0` — হ্যাকাথন/নন-কমার্শিয়াল ডেমোতে ফ্রি)। *নেটিভ কান দিয়ে উচ্চারণ যাচাই করা হবে; কোনো জরুরি বাক্য অস্পষ্ট শোনালে নেটিভ-রেকর্ডেড WAV ক্লিপ ফলব্যাক হিসেবে থাকবে।*

### `Chittagonian.xlsx` ডেটাসেটের সঠিক ব্যবহার ও ভবিষ্যৎ ফাইন-টিউনিং
আমাদের হাতে থাকা `Chittagonian.xlsx` / `Sylheti.xlsx` ফাইলটি **শুধু টেক্সট ডেটাসেট** (অডিও নয়)—তাই এটা দিয়ে সরাসরি অ্যাকুস্টিক ASR ট্রেন করা যাবে না, কিন্তু **Phase 1-এই** এটা ৩টি দারুণ কাজে লাগবে:
1. **CTG ↔ BN হেলথকেয়ার গ্লসারি ও নরমালাইজেশন ম্যাপ** তৈরি করা।
2. **LLM ফিউ-শট প্রম্পটিং + Dialect-Aware Red-Flag ও Intent Classifier** তৈরি করা (CPU/Colab ফ্রি GPU-তে দ্রুত)।
3. **নেটিভ স্পিকারের যাচাইসহ সঠিক চাটগাঁইয়া উত্তর টেমপ্লেট** তৈরি করা।

**Phase 2+ ফাইন-টিউনিংয়ের dataset strategy (2027-01-02-এ যাচাইকৃত):**

| Resource | কী | License | ভূমিকা | সতর্কতা |
|---|---|---|---|---|
| **Chittagonian Speech Corpus (Mendeley `n9xttk45df` v2)** | 8,004 WAV (16 kHz mono, মোট 9.04 ঘণ্টা) + CTG/BN/EN transcript XLSX; train/val/test = 6,403/801/800 | CC BY 4.0 | **প্রধান training + fair evaluation** (test split) | XLSX-এ filename column নাই, তবে mapping যাচাইকৃত: XLSX data row = WAV ID−1 (duration correlation r=0.94, সব 8,004 clip); generic bn Whisper CTG-তে ব্যর্থ (local benchmark CER≈chance) — তাই Colab GPU-তে MMS-ctg বনাম dialect-Whisper benchmark-ই পরের ধাপ। Local copy: `data/chittagonian-corpus/` (gitignore-কৃত, zip sha256 যাচাইসহ download সম্পন্ন) |
| **BanglaAccento (Mendeley `777wsgjgtm` v6 / GitHub)** | 6,650 manually-verified WAV, 49 native speaker, ৫ dialect, ~6 ঘণ্টা, 16 kHz mono | Mendeley পেজে CC BY 4.0, কিন্তু GitHub policy-তে CC BY-NC + **access-on-request** | Gold-quality **evaluation** (CTG subset) | License/access-এ discrepancy আছে — ব্যবহারের আগে author-এর সাথে confirm করা জরুরি |
| **BanglaMix (HF `niloycste68/...`)** | 41,499 clips, 15 dialect (Chittagong 2,993 clips ~9.1h), 16 kHz, code-switching | CC BY-NC 4.0 | Extra training data + dialect diversity | **Silver-standard:** transcript Whisper large-v3 + LLM judge দিয়ে তৈরি — Whisper-family model বাছাইয়ে benchmark bias হবে; fairness-এর জন্য Corpus test split primary রাখতে হবে |
| **ChatgaiyyaBench (HF)** | CTG text benchmark | — | Text-side evaluation | Audio নয় |

- Kaggle/Colab ফ্রি T4 GPU-তে: Corpus দিয়ে benchmark (MMS-ctg vs Whisper vs TinyASR-bn) → সেরা model স্বল্প fine-tune (`TinyASR` `train/finetune.sh` অথবা Whisper-small LoRA) → নেটিভ স্পিকারের ১০০–৩০০টি ৮ kHz ফোন-ব্যান্ড ক্লিপে যাচাই। (শুধু বেঞ্চমার্কড পাইপলাইন চালু হওয়ার পর।)
- **TTS fine-tuning সতর্কতা:** এই corpus গুলো ASR-এর জন্য ভালো, কিন্তু production-quality TTS voice-এর জন্য speaker identity/clean consistent recording দরকার — Corpus-এ speaker metadata XLSX-এ নাই, তাই আপাতত MMS-TTS-ctg (pre-trained) + native-recorded emergency WAV fallback-ই থাকবে।

---

## ৭. হেলথকেয়ার সেফটি ও ৩-লেভেল ট্রিজে আর্কিটেকচার

**কঠোর নিয়ম:**
- কলের প্রথম ৩ সেকেন্ডে পরিষ্কার ঘোষণা: *"আমি হ্যালো ডাক্তার AI স্বাস্থ্য তথ্য সহায়ক—আমি ডাক্তার নই এবং ওষুধ প্রেসক্রাইব করি না।"*
- **Hybrid Pipeline (শুধু LLM নয়!):**
  1. **Deterministic Red-Flag Rule Engine (<1 ms, LLM-এর আগে)** — জরুরি লক্ষণ দেখলেই সরাসরি পূর্ব-যাচাইকৃত Level 3 নির্দেশনা!
  2. **Symptom/Intent Extractor** (JSON: `symptoms`, `duration`, `age_group`, `severity`, `red_flags`)
  3. **Curated Medical RAG** (শুধু WHO / DGHS Bangladesh প্রাইমারি কেয়ার নির্দেশিকা)
  4. **Constrained LLM** (সর্বোচ্চ ১–২টি ছোট সহজ বাক্য, ডায়াগনোসিস/ডোজ নিষিদ্ধ)
  5. **Output Safety Filter** (`mg`, `ml`, প্রেসক্রিপশন ড্রাগ/ডোজ প্যাটার্ন ব্লক)

| ট্রিজে লেভেল | উদাহরণ লক্ষণ | AI-এর কাজ | ড্যাশবোর্ড অ্যাকশন |
|---|---|---|---|
| **Level 1 — প্রাথমিক পরামর্শ** | হালকা জ্বর, সাধারণ সর্দি, মৃদু মাথাব্যথা | বিশ্রাম, পর্যাপ্ত পানি/ORS (প্রযোজ্য ক্ষেত্রে), লক্ষণ পর্যবেক্ষণ | সবুজ ব্যাজ (`LOW`) |
| **Level 2 — ডাক্তারের পরামর্শ জরুরি** | ৩ দিনের বেশি জ্বর, তীব্র কাশি, মাঝারি ব্যথা, গর্ভাবস্থা/শিশু/বয়স্ক ঝুঁকি | নিকটস্থ উপজেলা স্বাস্থ্য কমপ্লেক্স / লাইসেন্সড ডাক্তার / **16263 (Shastho Batayon)**-এ যোগাযোগের পরামর্শ | হলুদ ব্যাজ (`MEDIUM`) |
| **Level 3 — জরুরি / ইমার্জেন্সি** | শ্বাসকষ্ট, বুক ব্যথা, অজ্ঞান হওয়া, স্ট্রোকের লক্ষণ, তীব্র অ্যালার্জি, অতিরিক্ত রক্তক্ষরণ | তাৎক্ষণিক প্রশ্ন থামিয়ে শান্তভাবে প্রাথমিক সতর্কতা + **এখনি `999` বা `16263`-এ কল করার নির্দেশ** | **লাল অ্যালার্ট + সাউন্ড + হিউম্যান কলব্যাক কিউ (`EMERGENCY`)** |

> **API সত্যতা:** বাংলাদেশে **`999` (National Emergency Service)** এবং **`16263` (Shastho Batayon — DGHS MIS / Synesis IT)**-এর কোনো পাবলিক API নেই। তাই ডেমোতে কখনো অটো-ডিসপ্যাচ API দাবি করা হবে না; ভয়েস অ্যাডভাইজরি ও ড্যাশবোর্ড রেড অ্যালার্ট দেখানো হবে।

---

## ৮. হ্যাকাথন-উইনিং ফিচার প্রায়োরিটি (জাজদের ইমপ্রেস করার লিস্ট)

### Must-Have কোর ফিচার (১০০% লাইভ কাজ করবে)
1. **আসল বাটন ফোন কল → AI** (জিরো ইন্টারনেট ইউজার সাইডে — Wireless ADB + Bluetooth HFP)
2. **প্রমিত বাংলা (`bn`) ও চাটগাঁইয়া (`ctg`)** বোঝা ও সেই ভাষাতেই নিরাপদ উত্তর (Phase 1A → Phase 1B)
3. **৩-লেভেল ট্রিজে + লাল ইমার্জেন্সি অ্যালার্ট** (LLM-এর আগে Rule-Based Red-Flag চেকার + `999`/`16263`)
4. **জিরো-হ্যালুসিনেশন সেফটি গার্ড** (ওষুধ/ডোজ জিজ্ঞেস করলে ভদ্রভাবে অস্বীকার + লগ)

### High-Impact "WOW" ফিচার (বানাতে সহজ, মার্ক বেশি!)
5. **কলের শেষে অটো "Doctor Handoff Summary"** (বাংলা + ইংরেজি: লক্ষণ, সময়কাল, রিস্ক গ্রুপ, ট্রিজে লেভেল, নেক্সট স্টেপ — ডাক্তার ৫ সেকেন্ডে বুঝে যাবেন)
6. **কনফিডেন্স চেক ও ক্ল্যারিফিকেশন** (নয়েজ/কঠিন চাটগাঁইয়ায় *"আপনি কি জ্বরের কথা বলছেন?"* জিজ্ঞেস করা)
7. **প্রাইভেসি-ফার্স্ট মাস্কিং** (`+88017****1234`) + কলের শুরুতে শর্ট কনসেন্ট
8. **কল-পরবর্তী অ্যাকশনেবল SMS/WhatsApp প্রি-ভিউ কার্ড** (কোনো পেইড SMS API ছাড়াই ড্যাশবোর্ডে দেখানো)
9. **আর্কিটেকচার ও কমপ্লায়েন্স স্বচ্ছতা** (BTRC আইন, `OpenWA` কেন নয়, Meta ≥2,000 টিয়ার, `999`/`16263` API নেই)

### যা এখনই বানাব না (সময় নষ্ট এড়াতে)
- লগইন/সাইনআপ/পেমেন্ট · হাসপাতাল বুকিং/ই-কমার্স · ডেমোর আগে বড় মডেল ফাইন-টিউনিং · আনঅফিসিয়াল WhatsApp/SIM-box হ্যাক

---

## ৯. ফ্রন্টএন্ড ডিজাইন — জাজদের স্ক্রিনে কী দেখাবো?

আমাদের ফ্রন্টএন্ডে **১টি সাধারণ ও পরিষ্কার ওয়েব অ্যাপে ৩টি পেজ/ভিউ** থাকবে (ফ্রি হোস্টিং: **Render Static Site / Vercel**, অথবা FastAPI থেকে সরাসরি serve — **0 MB অতিরিক্ত ব্যাকএন্ড RAM**):

### ভিউ ১: Live Operations Dashboard (`/`) — **জাজদের দেখানোর মূল স্ক্রিন**
- **উপরে KPI বার (৪টি কার্ড):** `Active Calls` · `Total Sessions Today` · `Emergency Alerts` · `Avg Response Latency`
- **লাইভ কল কার্ড গ্রিড (মাল্টি-সেশন পাশাপাশি):**
  - প্রতিটি কার্ডে: **চ্যানেল ব্যাজ** (`Feature Phone GSM` / `Smartphone Web` / `WhatsApp`) · **মাস্কড Caller ID** (`+88017****1234`) · **শনাক্তকৃত ভাষা ব্যাজ** (`BN` / `CTG` / `EN`) · **কলের সময়কাল** · **লাইভ ট্রান্সক্রিপ্ট বাবল (কলার + AI)** · **ট্রিজে ব্যাজ** (`Level 1 সবুজ` / `Level 2 হলুদ` / `Level 3 লাল`)
- **লাল ইমার্জেন্সি অ্যালার্ট ব্যানার (Level 3 এলেই):** ফ্ল্যাশিং কার্ড + হালকা অ্যালার্ম + `999` / `16263` অ্যাডভাইজরি + `"Mark Escalated / Doctor Callback"` বাটন
- **ডান পাশে / নিচে "Doctor Handoff Summary" প্যানেল:** কল শেষ হলেই স্বয়ংক্রিয়ভাবে তৈরি হওয়া সংক্ষিপ্ত ক্লিনিক্যাল নোট + SMS প্রি-ভিউ কার্ড

### ভিউ ২: Web Voice Call Page (`/call`) — **২য় বিচারকের লাইভ কলের জন্য**
- মোবাইল-ফ্রেন্ডলি ১টি পরিষ্কার স্ক্রিন: বড় **Start Call** বাটন, ভাষা সিলেক্টর (`বাংলা` / `চাটগাঁইয়া` / `English`), লাইভ মাইক পালস, রিয়েল-টাইম সাবটাইটেল (ট্রান্সক্রিপ্ট), এবং ট্রিজে কার্ড।
- বিচারক নিজের স্মার্টফোনে লিংক খুলেই **Session 2** হিসেবে আসল বাটন ফোনের সাথে **একই সময়ে** কথা বলতে পারবেন!

### ভিউ ৩: Call History & Safety Audit (`/history`) — **ট্রাস্ট ও প্রুফ ভিউ**
- আগের সব কলের টেবিল (ফিল্টার: চ্যানেল, ভাষা `BN`/`CTG`/`EN`, ট্রিজে লেভেল)।
- ক্লিক করলে পুরো ট্রান্সক্রিপ্ট, **Handoff Summary**, এবং **Safety Guard Audit Log** (যেমন: *`"Blocked unsafe antibiotic dosage request"`* — জাজদের কাছে হেলথকেয়ার সেফটির বড় প্রমাণ!)।

---

## ১০. প্রস্তাবিত রিপোজিটরি ফোল্ডার স্ট্রাকচার

```text
HelloDakter/
├── README.md                  # প্রজেক্ট পরিচিতি ও কুইক স্টার্ট
├── IDEA_PLAN.md               # এই বিস্তারিত পরিকল্পনা ডকুমেন্ট
├── docs/                      # রিসার্চ নোট, ডায়াগ্রাম, ডেমো স্ক্রিপ্ট
├── backend/                   # Render Free-উপযোগী হালকা FastAPI ব্যাকএন্ড
│   ├── app/
│   │   ├── main.py            # FastAPI + WebSocket এন্ডপয়েন্ট
│   │   ├── config.py          # env ভ্যারিয়েবল ও ফ্রি API কনফিগ
│   │   ├── sessions.py        # সেশন আইসোলেশন ও ইভেন্ট ব্রডকাস্ট
│   │   ├── safety/            # Red-flag রুল ইঞ্জিন + আউটপুট গার্ড (bn/ctg/en)
│   │   ├── rag/               # যাচাইকৃত WHO/DGHS প্রাইমারি কেয়ার স্নিপেট
│   │   ├── ai/                # LLM (Gemini/Groq fallback), STT ও TTS রাউটার
│   │   └── webhooks/          # অফিসিয়াল Meta WhatsApp Cloud API হ্যান্ডলার
│   ├── requirements.txt
│   └── render.yaml            # Render Free ডেপ্লয় কনফিগ
├── phone-bridge/              # Windows 11 তারবিহীন ল্যাপটপ ব্রিজ (৳০)
│   ├── adb_watcher.py         # Wireless ADB → Caller ID + RINGING/OFFHOOK/IDLE
│   ├── audio_bridge.py        # Bluetooth HFP + VB-Cable ↔ WebSocket (wss://)
│   └── requirements.txt
├── dashboard/                 # Live Operations Dashboard + Web Voice টেস্ট UI
├── dialects/                  # চাটগাঁইয়া গ্লসারি, বেঞ্চমার্ক স্ক্রিপ্ট ও ম্যাপিং
└── infra/production-asterisk/ # (হ্যাকাথন পরবর্তী) Asterisk PJSIP/ARI/WhatsApp TLS
```

---

## ১১. হ্যাকাথন লাইভ ডেমো স্ক্রিপ্ট (বিচারকদের সামনে)

1. **প্রস্তুতি (ডেমোর ২ মিনিট আগে):** Render Free সার্ভিসকে পিং করে জাগিয়ে রাখা (১৫ min sleep এড়াতে); Android ফোন Bluetooth + Phone Link + Wireless ADB + Auto-Answer অন; VB-Cable রেডি।
2. **ডেমো ১ — আসল বাটন ফোন (চাটগাঁইয়া):**
   - বিচারক সাধারণ বাটন ফোন থেকে Android ফোনের সিমে কল দেবেন → অটো-রিসিভ → **ড্যাশবোর্ডে আসল (মাস্কড) Caller ID ও `Feature Phone` কার্ড খুলে যাবে!**
   - বিচারক চাটগাঁইয়া/বাংলায় লক্ষণ বলবেন (যেমন জ্বর বা বুক ব্যথা) → AI বাংলা/চাটগাঁইয়ায় নিরাপদ ট্রিজে উত্তর দেবে → বুক ব্যথা বললে সাথে সাথে **Level 3 লাল ইমার্জেন্সি অ্যালার্ট** ও `999`/`16263` পরামর্শ!
3. **ডেমো ২ — একসাথে ২য় কল (স্মার্টফোন ব্রাউজার):**
   - প্রথম কল চলাকালীনই আরেকজন বিচারক স্মার্টফোনে **Web Voice লিংক** খুলে ইংরেজিতে মাথাব্যথা নিয়ে কথা বলবেন → **ড্যাশবোর্ডে ২টি আলাদা স্বাধীন সেশন লাইভ দেখাবে!**
4. **ডেমো ৩ — WhatsApp ইন্টিগ্রেশন:**
   - অফিসিয়াল Meta Cloud API টেস্ট নম্বর থেকে **WhatsApp ভয়েস নোট/টেক্সট** পাঠিয়ে দেখাবেন একই AI ইঞ্জিন ও একই ড্যাশবোর্ডে সেশন ৩ আসছে।
5. **সৎ কারিগরি ব্যাখ্যা (১০ সেকেন্ডে):** মাল্টি-কল GSM-এর জন্য প্রোডাকশনে BTRC-লাইসেন্সড `096xx` IPTSP + Asterisk এবং ≥2,000-টিয়ার WABA হলে WhatsApp SIP `5061` যুক্ত হবে।

---

## ১২. ধাপে ধাপে বাস্তবায়ন রোডম্যাপ

### Phase 0 — তারবিহীন ফোন হার্ডওয়্যার যাচাই (দিন ১) *(কোনো কোড না)*
- [ ] Windows 11 **Phone Link + Bluetooth**-এ Android ফোন পেয়ার করে বাটন ফোন থেকে রিয়েল কল টেস্ট
- [ ] ফ্রি **VB-Cable** ইনস্টল করে অডিও ইন/আউট ডিভাইস চেক
- [ ] Google **Platform Tools (`adb`)** ডাউনলোড করে Android **Wireless Debugging** দিয়ে Caller ID ও `RINGING/OFFHOOK/IDLE` চেক
- [ ] Android-এ Auto-Answer (বিল্ট-ইন বা **MacroDroid**) সেটআপ

### Phase 1A — রিয়েল টু-ওয়ে ফোন অডিও + প্রমিত বাংলা (`bn`) এন্ড-টু-এন্ড (দিন ২–৩) *(আগে স্থির!)*
- [ ] `phone-bridge/adb_watcher.py` — কল স্টেট ও Caller ID ডিটেক্ট
- [ ] `phone-bridge/audio_bridge.py` — VB-Cable থেকে অডিও ধরে ইকো-ব্যাক টেস্ট (আসল বাটন ফোনে স্পষ্ট শোনা যাচ্ছে কি না নিশ্চিত!)
- [ ] **প্রমিত বাংলা (`bn`) দিয়ে প্রথম সম্পূর্ণ কল পাইপলাইন টেস্ট:** **`TinyASR (bn)`** (অথবা Groq Whisper ব্যাকআপ) → সাধারণ নিরাপদ উত্তর → **`Piper TTS (bn)`** (<3 সেকেন্ড টার্ন-অ্যারাউন্ড ও দুই-মুখী অডিও নিশ্চিত!)

### Phase 1B — চাটগাঁইয়া (`ctg`) বোঝা ও উত্তর দেওয়া যোগ (দিন ৪–৬) *(Phase 1A পাশ করলে!)*
- [ ] `chittagonian_dataset/` Excel ফাইল রিপোতে এনে **`ctg ↔ bn` হেলথকেয়ার গ্লসারি, Red-Flag কীওয়ার্ড ও নেটিভ ইমার্জেন্সি স্ক্রিপ্ট** তৈরি
- [ ] ২০–৩০টি আসল ফোন-কল/8 kHz চাটগাঁইয়া ক্লিপে **`mms-1b-all (ctg)` vs `bengaliAI Whisper` vs `FastConformer` vs `TinyASR (bn)`** বেঞ্চমার্ক করে সেরা STT বাছাই
- [ ] **`ctg` বোঝা ও উত্তর দেওয়া এন্ড-টু-এন্ড চালু:** `MMS-CTG / সেরা STT` → CTG Normalizer + LLM (few-shot CTG prompt) → **`mms-tts-ctg`** *(নেটিভ কান দিয়ে উচ্চারণ যাচাইসহ + জরুরি স্ক্রিপ্টের জন্য WAV ফলব্যাক)*

### Phase 2 — FastAPI ব্যাকএন্ড + সেফটি + Render Free ডেপ্লয় (দিন ৬–৮)
- [ ] WebSocket অডিও হাব ও সেশন আইসোলেশন (<3 সেকেন্ড টার্ন-অ্যারাউন্ড টার্গেট)
- [ ] Level 1/2/3 deterministic Red-Flag ইঞ্জিন (`ctg`, `bn`, `en`) + WHO/DGHS প্রাইমারি কেয়ার RAG + ডোজ/ডায়াগনোসিস ব্লকার গার্ড
- [ ] Gemini Flash + Groq ফলব্যাক LLM রাউটার
- [ ] Render Free-তে ডেপ্লয় করে ল্যাপটপ ব্রিজ থেকে `wss://` কানেকশন যাচাই *(ভারী CTG মডেল Colab/ল্যাপটপ ওয়ার্কারে থাকবে)*

### Phase 3 — Operations Dashboard + Web Voice + WhatsApp টেস্ট (দিন ৯–১১)
- [ ] Live Operations Dashboard (মাল্টি-সেশন, `CTG` বনাম `BN` ব্যাজ, লাল ইমার্জেন্সি অ্যালার্ট, মাস্কড Caller ID)
- [ ] স্মার্টফোন ব্রাউজার Web Voice UI (Session 2 — বাংলা/চাটগাঁইয়া/ইংরেজি)
- [ ] Meta Cloud API Test Webhook — Text/Voice Note (Session 3)

### Phase 4 — ফুল রিহার্সাল ও ব্যাকআপ প্ল্যান (দিন ১২+)
- [ ] GP, Robi, Banglalink—একাধিক সিমে রিয়েল **চাটগাঁইয়া + বাংলা** কল টেস্ট
- [ ] Bluetooth বনাম Speakerphone ব্যাকআপ টেস্ট
- [ ] API রেট লিমিট ফেল হলে ফলব্যাক চেইন + নেটিভ-রেকর্ডেড ইমার্জেন্সি অডিও ক্লিপ পরীক্ষা
- [ ] জাজদের জন্য ২–৩ মিনিটের টাইট ডেমো স্ক্রিপ্ট রিহার্সাল

---

## ১৩. রিস্ক রেজিস্টার (ঝুঁকি ও সমাধান)

| # | ঝুঁকি | গুরুত্ব | সমাধান / ব্যাকআপ |
|---|---|---|---|
| ১ | **Bluetooth HFP অডিও ড্রপ / ইকো (Windows 11)** | উচ্চ | আগে বাসায় ভলিউম টিউন ও VB-Cable টেস্ট; ব্যাকআপ হিসেবে Speakerphone acoustic coupling (বা সম্ভব হলে ৳২৫০–৪০০ TRRS ক্যাবল)। |
| ২ | **Render Free ১৫ min Sleep / 512 MB RAM OOM** | উচ্চ | ডেমোর আগে পিং করে জাগানো; ভারী মডেল (Whisper/MMS) কখনো Render-এ লোড না করা—শুধু হালকা TinyASR বা Cloud API। |
| ৩ | **Groq / Gemini ফ্রি রেট লিমিট শেষ হওয়া** | উচ্চ | মাল্টি-প্রোভাইডার ফলব্যাক (`Gemini → Groq → cached safe script`) এবং ডেমোর সময় অপ্রয়োজনীয় টেস্ট কল বন্ধ রাখা। |
| ৪ | **চাটগাঁইয়া ৮ kHz ফোন অডিও ভুল শোনা** | উচ্চ | আসল ক্লিপে ৩টি মডেল বেঞ্চমার্ক + *"আপনি কি জ্বরের কথা বলছেন?"* ধরনের কনফার্মেশন প্রশ্ন + প্রমিত বাংলায় সুইচ অপশন। |
| ৫ | **মেডিকেল হ্যালুসিনেশন / জরুরি লক্ষণ মিস** | **সর্বোচ্চ** | LLM-এর আগেই deterministic Red-Flag চেকার; কিউরেটেড RAG; ডোজ/প্রেসক্রিপশন আউটপুট ফিল্টার। |
| ৬ | **রোগীর প্রাইভেসি / ফ্রি API ডেটা পলিসি** | উচ্চ | কলের শুরুতে কনসেন্ট/ডিসক্লেইমার; ড্যাশবোর্ডে নম্বর মাস্কিং; হ্যাকাথন ডেমোতে আসল রোগীর PII না পাঠানো। |
| ৭ | **WhatsApp ≥২,০০০ টিয়ার লিমিট** | মাঝারি | অফিসিয়াল Cloud API স্যান্ডবক্স Text/Voice Note দিয়ে Session 3 দেখানো এবং প্রোডাকশন SIP `5061` প্ল্যান খোলাখুলি ব্যাখ্যা করা। |
| ৮ | **BTRC আইনি ঝুঁকি (GoIP/SIM Box)** | **সর্বোচ্চ** | কখনোই GSM gateway/SIM box ব্যবহার না করা; প্রোডাকশনে শুধু লাইসেন্সড `096xx` IPTSP ব্যবহার করা। |
| ৯ | **Python 3.14-এ কিছু অডিও/ML প্যাকেজের হুইল না থাকা** | মাঝারি | দরকার হলে আলাদা **Python 3.11/3.12** ভার্চুয়াল এনভায়রনমেন্ট (`venv`) ব্যবহার করা। |
| ১০ | **Non-commercial মডেল লাইসেন্স (`mms-tts-ctg`, `edge-tts`)** | মাঝারি | হ্যাকাথনে শুধু নন-কমার্শিয়াল রিসার্চ হিসেবে `mms-tts-ctg`; কমার্শিয়াল লঞ্চের আগে Piper (MIT) বা পেইড Azure AI Speech-এ সুইচ। |

---

## ১৪. টিমের পরের immediate কাজ (এখনই শুরু করার মতো)

1. **Phone Link + Bluetooth** দিয়ে Android ফোন ল্যাপটপে পেয়ার করে বাটন ফোন থেকে ১টি আসল কল টেস্ট করুন।
2. **VB-Cable** ইনস্টল করুন।
3. আপনার **`chittagonian_dataset/`** ফোল্ডারের অবস্থান নিশ্চিত করুন।
4. উপরের ৩টি রেডি হলেই আমরা **Phase 1 (`phone-bridge/`)** দিয়ে কোডিং শুরু করব!

---

## ১৫. রেফারেন্স সোর্স ও যাচাইকৃত লিংক

- **TinyASR (Telegram):** [GitHub](https://github.com/dkaraush/tinyasr) · [Hugging Face](https://huggingface.co/TelegramMessenger/TinyASR)
- **Meta MMS (Chittagonian):** [`facebook/mms-tts-ctg`](https://huggingface.co/facebook/mms-tts-ctg) · [`facebook/mms-1b-all`](https://huggingface.co/facebook/mms-1b-all)
- **Regional Bangla ASR:** [`bengaliAI/tugstugi_bengaliai-regional-asr_whisper-medium`](https://huggingface.co/bengaliAI/tugstugi_bengaliai-regional-asr_whisper-medium) · [`AsifZaman1912/ChatgaiyyaBench`](https://huggingface.co/datasets/AsifZaman1912/ChatgaiyyaBench) · [Mendeley Chittagonian Corpus](https://data.mendeley.com)
- **Piper TTS:** [PiperHub](https://piperhub.org)
- **Meta WhatsApp Business Calling API:** [Meta Developers](https://developers.facebook.com) *(Note: [`rmyndharis/OpenWA`](https://github.com/rmyndharis/OpenWA) evaluated & rejected — no live call audio, ban risk)*
- **Render Limitations:** [Render Docs](https://render.com)
- **Bangladesh Telecom / Emergency:** [BTRC](https://www.btrc.gov.bd) · [DGHS 16263](https://dghs.gov.bd) · [BTCL](https://www.btcl.gov.bd) · [Link3](https://www.link3.net) · [Amber IT](https://www.amberit.com.bd)
