import os
import re
import base64
import random
from collections import Counter
import streamlit as st

st.set_page_config(page_title="每日单词填空生成器 · 四六级", layout="centered")


def get_bg_css():
    for name in ["bg.jpg.jpg", "bg.jpg", "bg.jpeg", "bg.png"]:
        if os.path.exists(name):
            try:
                with open(name, "rb") as f:
                    b64 = base64.b64encode(f.read()).decode()
                ext = name.split(".")[-1].lower()
                mime = "jpeg" if ext in ("jpg", "jpeg") else ext
                return f"""
                .stApp {{
                    background-image: url("data:image/{mime};base64,{b64}");
                    background-size: cover;
                    background-position: center;
                    background-attachment: fixed;
                }}
                """
            except Exception:
                pass
    return """
    .stApp {
        background: linear-gradient(135deg, #EEF2F7 0%, #FDF3F7 100%);
    }
    """


st.markdown(f"""
<style>
{get_bg_css()}

.block-container {{
    background: rgba(255, 255, 255, 0.90);
    border-radius: 20px;
    padding: 24px !important;
    margin-top: 18px;
    box-shadow: 0 8px 24px rgba(120, 140, 170, 0.15);
}}

.article-box {{
    background: rgba(248, 250, 252, 0.94);
    border: 1.5px dashed #D8E2EE;
    border-radius: 14px;
    padding: 16px;
    font-size: 17px;
    line-height: 2.0;
    color: #2B3648;
    margin-bottom: 12px;
    text-align: justify;
}}

.blank-empty {{
    display: inline-block;
    min-width: 76px;
    border-bottom: 2px solid #7FA6D6;
    text-align: center;
    color: #2B5D99;
    font-weight: 600;
    margin: 0 3px;
    padding: 0 4px;
}}

.blank-filled {{
    display: inline-block;
    min-width: 76px;
    border-bottom: 2px solid #7FA6D6;
    text-align: center;
    color: #1F5FA8;
    font-weight: 700;
    margin: 0 3px;
    padding: 0 4px;
    background: #EAF3FF;
    border-radius: 4px;
}}

.blank-correct {{
    display: inline-block;
    min-width: 76px;
    border-bottom: 2px solid #2C8A5E;
    text-align: center;
    color: #2C8A5E;
    font-weight: 700;
    margin: 0 3px;
    padding: 0 4px;
    background: #E2F7EC;
    border-radius: 4px;
}}

.blank-wrong {{
    display: inline-block;
    border-bottom: 2px solid #C94C4C;
    text-align: center;
    color: #C94C4C;
    font-weight: 700;
    margin: 0 3px;
    padding: 0 4px;
    background: #FDE8E8;
    border-radius: 4px;
}}

div.stButton > button {{
    background: #FFD6E3 !important;
    color: #7A3E52 !important;
    border: none !important;
    border-radius: 16px !important;
    font-weight: 600 !important;
    padding: 8px 6px !important;
}}

div.stButton > button:hover {{
    background: #FFC2D4 !important;
}}

div.stButton > button:disabled {{
    background: #E8ECF2 !important;
    color: #9AA5B5 !important;
    opacity: 0.75 !important;
}}

div.st-key-gen_btn button {{
    background: #B8DDFB !important;
    color: #24496B !important;
}}
div.st-key-clear_btn button {{
    background: #E9EDF3 !important;
    color: #5B6678 !important;
}}
div.st-key-undo_btn button {{
    background: #FFE3B3 !important;
    color: #7A5320 !important;
}}
div.st-key-reset_btn button {{
    background: #DDD3F2 !important;
    color: #58457A !important;
}}
div.st-key-submit_btn button {{
    background: #BFEBD5 !important;
    color: #2F6B52 !important;
}}
</style>
""", unsafe_allow_html=True)


if "blanks" not in st.session_state:
    st.session_state.blanks = []
if "article_template" not in st.session_state:
    st.session_state.article_template = ""
if "words" not in st.session_state:
    st.session_state.words = []
if "submitted" not in st.session_state:
    st.session_state.submitted = False


def parse_unique_words(text):
    raw = re.split(r"[\s,，、;；]+", text.strip())
    result = []
    for w in raw:
        w = w.strip().lower()
        if w and w not in result:
            result.append(w)
    return result


# ---------- 词性判断 ----------
VERB_WORDS = {
    "tackle", "justify", "acknowledge", "negotiate", "fluctuate", "illustrate",
    "emphasize", "enhance", "promote", "address", "overcome", "pursue",
    "evaluate", "demonstrate", "contribute", "allocate", "eliminate",
    "cultivate", "facilitate", "implement", "motivate", "perceive", "resolve",
    "sustain", "transform", "verify", "advocate", "anticipate", "assess",
    "assume", "clarify", "collaborate", "comprehend", "concentrate",
    "conclude", "conduct", "confirm", "confront", "consider", "construct",
    "consult", "consume", "contain", "contrast", "convert", "convey",
    "convince", "cooperate", "coordinate", "cope", "create", "define",
    "deliver", "depend", "derive", "describe", "determine", "develop",
    "differ", "diminish", "distinguish", "distribute", "dominate", "emerge",
    "enable", "encounter", "encourage", "ensure", "establish", "estimate",
    "exceed", "exclude", "exhibit", "expand", "exploit", "explore", "express",
    "extend", "foster", "generate", "guarantee", "identify", "imply",
    "impose", "improve", "incorporate", "increase", "influence", "initiate",
    "innovate", "inspect", "integrate", "interpret", "introduce", "invest",
    "involve", "isolate", "maintain", "manipulate", "maximize", "minimize",
    "modify", "monitor", "obtain", "occur", "operate", "participate",
    "perform", "persist", "persuade", "preserve", "prevent", "prioritize",
    "proceed", "process", "produce", "prohibit", "propose", "protect",
    "prove", "provide", "publish", "recognize", "recommend", "reduce",
    "reflect", "reform", "regulate", "reinforce", "reject", "relate",
    "release", "rely", "remain", "remind", "remove", "require", "resemble",
    "reserve", "resist", "respond", "restore", "restrict", "retain",
    "reveal", "reverse", "revise", "satisfy", "secure", "seek", "select",
    "separate", "serve", "settle", "simplify", "stimulate", "strengthen",
    "stress", "submit", "substitute", "succeed", "suffer", "supply",
    "support", "suppose", "surround", "survive", "suspect", "tend",
    "tolerate", "transfer", "transmit", "transport", "treat", "trigger",
    "undergo", "undermine", "understand", "undertake", "utilize", "vary",
    "yield"
}

INTRANSITIVE_VERBS = {
    "fluctuate", "vary", "emerge", "occur", "persist", "respond",
    "proceed", "result", "exist", "remain", "differ", "depend"
}

ADJ_WORDS = {
    "efficient", "sufficient", "essential", "potential", "remarkable",
    "subsequent", "considerable", "vital", "significant", "crucial",
    "inevitable", "diverse", "complex", "severe", "abundant", "apparent",
    "appropriate", "available", "aware", "capable", "consistent", "constant",
    "convenient", "current", "delicate", "desperate", "distinct", "dominant",
    "dramatic", "economic", "effective", "elaborate", "eligible", "enormous",
    "evident", "excessive", "exclusive", "external", "extreme", "feasible",
    "flexible", "formal", "fortunate", "frequent", "fundamental", "genuine",
    "global", "gradual", "harsh", "hostile", "identical", "immediate",
    "immense", "impossible", "impressive", "inadequate", "incredible",
    "independent", "individual", "industrial", "inferior", "initial",
    "innovative", "intense", "internal", "invisible", "joint", "legal",
    "legitimate", "logical", "magnificent", "manual", "mature", "maximum",
    "mechanical", "medical", "mental", "minimal", "minor", "mobile",
    "moderate", "modest", "moral", "mutual", "native", "necessary",
    "negative", "neutral", "normal", "notable", "noticeable", "notorious",
    "novel", "numerous", "objective", "obvious", "occasional", "official",
    "ongoing", "optimistic", "optional", "ordinary", "organic", "original",
    "overall", "overwhelming", "parallel", "partial", "passive", "peculiar",
    "permanent", "persistent", "personal", "physical", "political",
    "portable", "positive", "possible", "practical", "precious", "precise",
    "predictable", "preferable", "preliminary", "present", "previous",
    "primary", "prime", "primitive", "principal", "prior", "private",
    "probable", "productive", "professional", "profitable", "profound",
    "progressive", "prominent", "prompt", "proper", "prospective",
    "protective", "psychological", "pure", "radical", "random", "rapid",
    "rare", "rational", "realistic", "reasonable", "recent", "regional",
    "regular", "relevant", "reliable", "religious", "reluctant", "remote",
    "representative", "resistant", "respective", "responsible", "rigid",
    "rigorous", "romantic", "rough", "rural", "sacred", "scarce",
    "scientific", "secondary", "secret", "secure", "selective", "senior",
    "sensitive", "serious", "shallow", "sharp", "sheer", "significant",
    "silent", "similar", "simple", "simultaneous", "sincere", "single",
    "skilled", "slight", "smooth", "social", "solar", "sole", "solid",
    "sophisticated", "spatial", "special", "specific", "spiritual",
    "splendid", "spontaneous", "stable", "standard", "static", "steady",
    "steep", "straightforward", "strategic", "strict", "striking",
    "structural", "stubborn", "subjective", "substantial", "subtle",
    "successful", "successive", "sudden", "suitable", "superior", "supreme",
    "sustainable", "symbolic", "sympathetic", "systematic", "technical",
    "temporary", "tender", "tense", "terminal", "terrible", "theoretical",
    "thorough", "thoughtful", "tight", "tiny", "tolerant", "total", "tough",
    "toxic", "traditional", "tragic", "tremendous", "tropical", "typical",
    "ultimate", "unable", "uncertain", "unclear", "unconscious", "unexpected",
    "unfair", "unfortunate", "uniform", "unique", "universal", "unknown",
    "unlikely", "unnecessary", "unusual", "upper", "upright", "urban",
    "urgent", "useful", "usual", "vague", "valid", "valuable", "variable",
    "various", "vast", "verbal", "vertical", "viable", "vibrant", "virtual",
    "visible", "visual", "vivid", "vocal", "voluntary", "vulnerable",
    "widespread", "willing", "wise", "wonderful", "worthy"
}

NOUN_WORDS = {
    "implication", "consequence", "potential", "phenomenon", "approach",
    "strategy", "opportunity", "challenge", "community", "development",
    "environment", "education", "technology", "information", "knowledge",
    "experience", "influence", "impact", "benefit", "advantage", "problem",
    "issue", "solution", "measure", "method", "process", "result", "effect",
    "cause", "reason", "factor", "aspect", "feature", "quality", "ability",
    "capacity", "skill", "competence", "attitude", "behavior", "response",
    "decision", "choice", "option", "alternative", "significance",
    "importance", "value", "meaning", "purpose", "goal", "objective",
    "target", "plan", "project", "program", "policy", "system", "structure",
    "organization", "institution", "government", "society", "individual",
    "student", "learner", "teacher", "researcher", "expert", "scientist",
    "citizen", "family", "generation", "future", "history", "culture",
    "tradition", "custom", "habit", "lifestyle", "health", "safety",
    "security", "economy", "industry", "business", "company", "market",
    "competition", "cooperation", "collaboration", "communication",
    "interaction", "relationship", "connection", "network", "resource",
    "energy", "material", "equipment", "facility", "infrastructure",
    "transportation", "nature", "climate", "pollution", "waste",
    "protection", "conservation", "sustainability", "growth", "progress",
    "improvement", "innovation", "invention", "discovery", "research",
    "study", "experiment", "survey", "analysis", "evaluation", "assessment",
    "evidence", "data", "example", "case", "situation", "condition",
    "circumstance", "context", "background", "introduction", "conclusion",
    "summary", "passage", "article", "essay", "report", "discussion",
    "debate", "argument", "opinion", "perspective", "principle", "rule",
    "regulation", "responsibility", "duty", "obligation", "role", "function",
    "position", "status", "level", "degree", "extent", "range", "scale",
    "amount", "quantity", "rate", "speed", "period", "stage", "phase",
    "step", "procedure", "technique", "means", "tool", "device", "machine",
    "computer", "internet", "media", "entertainment", "interest", "passion",
    "dream", "hope", "desire", "need", "demand", "requirement", "necessity",
    "convenience", "efficiency", "effectiveness", "productivity",
    "performance", "achievement", "success", "failure", "mistake", "error",
    "weakness", "strength", "threat", "risk", "danger", "crisis", "event",
    "activity", "action", "conduct", "manner", "style", "trend", "tendency",
    "preference", "intelligence", "wisdom", "fact", "truth", "reality",
    "imagination", "creativity", "inspiration", "motivation", "enthusiasm",
    "confidence", "courage", "patience", "persistence", "determination",
    "dedication", "commitment", "loyalty", "honesty", "integrity",
    "sincerity", "kindness", "generosity", "sympathy", "empathy",
    "compassion", "tolerance", "respect", "dignity", "honor", "pride",
    "satisfaction", "contentment", "anxiety", "pressure", "tension",
    "reason", "logic", "emotion", "feeling", "mood", "character",
    "personality", "nature", "mindset", "outlook", "belief", "faith",
    "philosophy", "ideology", "theory", "hypothesis", "assumption",
    "premise", "inference", "concept", "notion", "idea", "thought",
    "reasoning", "judgment", "criticism", "praise", "reward", "incentive",
    "encouragement", "support", "assistance", "service", "charity",
    "donation", "contribution", "sacrifice", "effort", "attempt", "trial",
    "test", "exam", "assignment", "task", "job", "work", "employment",
    "occupation", "profession", "career", "trade", "commerce",
    "manufacturing", "production", "construction", "agriculture", "tourism",
    "marketing", "advertising", "sales", "purchase", "exchange",
    "transaction", "price", "cost", "expense", "budget", "finance",
    "investment", "profit", "loss", "income", "revenue", "salary", "wage",
    "tax", "fee", "account", "bank", "credit", "loan", "debt", "interest",
    "payment", "currency", "money", "cash", "card", "wallet", "container",
    "package", "envelope", "letter", "mail", "email", "message", "phone",
    "smartphone", "tablet", "laptop", "screen", "camera", "video", "audio",
    "music", "film", "movie", "play", "drama", "theater", "concert",
    "exhibition", "museum", "gallery", "library", "bookstore", "shop",
    "store", "supermarket", "mall", "street", "road", "avenue", "lane",
    "path", "route", "direction", "map", "guide", "sign", "signal",
    "symbol", "mark", "label", "tag", "ticket", "passport", "document",
    "file", "folder", "paper", "notebook", "book", "magazine", "newspaper",
    "journal", "thesis", "dissertation", "interview", "questionnaire",
    "observation", "measurement", "calculation", "algorithm", "code",
    "software", "application", "platform", "database", "server", "user",
    "interface", "design", "layout", "framework", "model", "pattern",
    "template", "format", "theme", "color", "font", "size", "shape",
    "border", "margin", "spacing", "alignment", "location", "place",
    "site", "spot", "point", "area", "region", "zone", "district", "city",
    "town", "village", "country", "nation", "state", "province", "world",
    "globe", "earth", "planet", "universe", "space", "sky", "sun", "moon",
    "star", "cloud", "rain", "snow", "wind", "storm", "weather", "season",
    "spring", "summer", "autumn", "winter", "temperature", "heat", "cold",
    "moisture", "humidity", "drought", "flood", "earthquake", "hurricane",
    "mountain", "hill", "valley", "plain", "desert", "forest", "lake",
    "river", "stream", "sea", "ocean", "wave", "tide", "current", "beach",
    "coast", "shore", "island", "bay", "channel", "canal", "port", "harbor",
    "bridge", "tunnel", "dam", "well", "fountain", "waterfall", "glacier",
    "pole", "equator", "latitude", "longitude", "altitude", "depth",
    "distance", "velocity", "acceleration", "force", "gravity", "pressure",
    "density", "mass", "volume", "length", "width", "height", "thickness",
    "weight", "power", "electricity", "magnetism", "light", "sound",
    "radiation", "chemistry", "physics", "biology", "geology", "astronomy",
    "geography", "politics", "economics", "sociology", "psychology",
    "anthropology", "linguistics", "literature", "art", "architecture",
    "engineering", "medicine", "nursing", "law", "management", "accounting",
    "banking", "insurance", "logistics", "supply"
}


def guess_pos(w):
    wl = w.lower()
    if wl in VERB_WORDS or wl in INTRANSITIVE_VERBS:
        return "verb"
    if wl in ADJ_WORDS:
        return "adj"
    if wl in NOUN_WORDS:
        return "noun"
    if wl.endswith("ly") and len(wl) > 4:
        return "adv"
    if wl.endswith(("tion", "sion", "ment", "ness", "ity", "ance", "ence", "ship", "hood", "dom", "ism")):
        return "noun"
    if wl.endswith(("ous", "ful", "less", "able", "ible", "al", "ic", "ive", "ary", "ant", "ent")):
        return "adj"
    if wl.endswith(("ize", "ise", "ify", "ate", "en")):
        return "verb"
    return "other"


# ---------- 四六级自然搭配句库 ----------
CUSTOM_SLOTS = {
    # 动词
    "tackle": "when confronted with unexpected difficulties, individuals need to {w} the problem calmly rather than avoid it.",
    "justify": "it is essential to {w} the decision with solid evidence and logical reasoning.",
    "acknowledge": "learners should {w} the importance of continuous reflection and timely adjustment.",
    "negotiate": "when conflicts arise, people need to {w} with others to reach a balanced agreement.",
    "fluctuate": "external conditions tend to {w} over time, which requires flexible strategies.",
    "illustrate": "the example serves to {w} the main point of the passage clearly.",
    "emphasize": "experts repeatedly {w} the need for a balanced approach in practice.",
    "enhance": "continuous practice can {w} overall efficiency and confidence.",
    "promote": "such initiatives help {w} sustainable development in the long run.",
    "address": "effective measures should be taken to {w} the core issue before it worsens.",
    "overcome": "with determination and support, individuals can {w} various obstacles.",
    "pursue": "young people are encouraged to {w} their goals with persistence.",
    "evaluate": "decision-makers should carefully {w} the potential risks before taking action.",
    "demonstrate": "the findings clearly {w} the value of practical training.",
    "contribute": "every small effort can {w} to the improvement of the community.",
    "cultivate": "education aims to {w} critical thinking and independent judgment.",
    "facilitate": "digital tools can {w} communication and collaboration across regions.",
    "allocate": "organizations should {w} resources wisely to maximize efficiency.",
    "eliminate": "long-term efforts are needed to {w} unnecessary barriers.",
    "implement": "the school decided to {w} the new plan at the beginning of the term.",

    # 形容词
    "essential": "continuous learning plays an {w} role in personal and professional growth.",
    "sufficient": "without {w} preparation, even talented individuals may struggle under pressure.",
    "efficient": "an {w} approach can significantly improve productivity and reduce waste.",
    "remarkable": "the team achieved {w} progress through sustained effort and close cooperation.",
    "subsequent": "{w} development proved that the initial decision was both wise and timely.",
    "considerable": "the issue has attracted {w} attention from educators and policymakers alike.",
    "vital": "timely communication plays a {w} role in building trust.",
    "crucial": "a clear sense of direction is {w} for long-term success.",
    "significant": "recent surveys reveal a {w} change in public attitudes.",
    "inevitable": "change is an {w} part of modern life and personal growth.",
    "diverse": "a {w} range of perspectives enriches the discussion.",
    "complex": "modern challenges are often {w} and closely interconnected.",
    "severe": "the region faces {w} environmental pressure.",
    "abundant": "the area is blessed with {w} natural resources.",

    # 名词
    "implication": "the far-reaching {w} of the policy deserves careful consideration.",
    "consequence": "every decision may bring an unexpected {w} that affects the whole community.",
    "phenomenon": "this {w} has aroused widespread concern in contemporary society.",
    "potential": "recognizing the {w} of new opportunities is vital for long-term success.",
    "approach": "a practical {w} is needed to solve the problem effectively.",
    "strategy": "a well-designed {w} can help learners make steady progress.",
    "opportunity": "seizing every {w} to practice is essential for personal development.",
    "challenge": "meeting the {w} requires both courage and wisdom.",
    "community": "the {w} should work together to create a supportive environment.",
    "development": "sustainable {w} depends on the joint efforts of all sectors.",
}

GENERIC_SLOTS = {
    "adj": [
        "it is widely believed that {w} planning plays a decisive role in achieving long-term goals.",
        "researchers have found {w} evidence to support this view in recent surveys.",
        "such a {w} phenomenon deserves more attention from both educators and policymakers.",
        "the study reveals that {w} progress cannot be made without sustained effort.",
        "in practice, a {w} approach often proves more effective than a rigid one.",
        "the {w} outcome reflects the combined effect of careful planning and timely adjustment.",
        "many participants described the experience as {w} and rewarding.",
        "it is this {w} quality that distinguishes outstanding performers from ordinary ones.",
        "a {w} tendency has emerged in recent years across various fields.",
        "the {w} nature of the problem calls for a comprehensive solution.",
    ],
    "noun": [
        "a clear understanding of the {w} of the issue can improve decision-making.",
        "the passage highlights the far-reaching {w} for individuals and society.",
        "experts emphasize that the {w} behind the change should not be overlooked.",
        "such a {w} deserves careful consideration before any action is taken.",
        "the discussion focuses on the {w} of balancing efficiency and quality.",
        "it brings a new {w} to the way people perceive daily challenges.",
        "the {w} of new opportunities often requires both courage and wisdom.",
        "without proper guidance, the {w} may lead to unexpected consequences.",
    ],
    "verb": [
        "when faced with difficulties, individuals need to {w} the problem calmly.",
        "effective measures should be taken to {w} the situation before it worsens.",
        "students are encouraged to {w} the core idea through practical exercises.",
        "it is essential to {w} the decision with solid evidence and logical reasoning.",
        "people tend to {w} their priorities when circumstances change.",
        "only by working together can the community {w} the challenges ahead.",
        "learners should {w} the importance of continuous reflection.",
        "the organization decided to {w} the new policy after careful discussion.",
    ],
    "adv": [
        "individuals who plan {w} are more likely to achieve their objectives.",
        "the system responds {w} to sudden changes in demand.",
        "researchers {w} analyzed the data before drawing conclusions.",
        "participants were asked to complete the task {w} under time pressure.",
        "if handled {w}, the problem can be turned into a valuable opportunity.",
    ],
    "other": [
        "the concept of {w} is frequently mentioned in related discussions.",
        "such {w} factors should be taken into account during the process.",
    ],
}


def make_sentence_for_word(word, pos, used_idx, rng):
    if word in CUSTOM_SLOTS:
        return CUSTOM_SLOTS[word].format(w=f"__BLANK_{used_idx}__")
    pool = GENERIC_SLOTS.get(pos, GENERIC_SLOTS["other"])
    tpl = pool[rng.randrange(len(pool))]
    return tpl.format(w=f"__BLANK_{used_idx}__")


def build_article(words, genre):
    rng = random.Random(len(words) * 97 + sum(len(w) for w in words))
    blanks = []
    slot_sentences = []

    for w in words:
        idx = len(blanks)
        pos = guess_pos(w)
        sentence = make_sentence_for_word(w, pos, idx, rng)
        blanks.append({"answer": w, "filled": None})
        slot_sentences.append(sentence)

    connectors = [
        "First and foremost, ",
        "In addition, ",
        "Moreover, ",
        "Furthermore, ",
        "Meanwhile, ",
        "However, ",
        "Consequently, ",
        "As a result, ",
        "In particular, ",
        ""
    ]

    # 把句子分到 4 个段落，加入四六级过渡句
    n = len(slot_sentences)
    p1_n = max(1, round(n * 0.15))
    p2_n = max(1, round(n * 0.35))
    p3_n = max(1, round(n * 0.35))
    p4_n = max(1, n - p1_n - p2_n - p3_n)
    while p1_n + p2_n + p3_n + p4_n > n:
        if p3_n > 1:
            p3_n -= 1
        elif p2_n > 1:
            p2_n -= 1
        else:
            p4_n -= 1

    idx = 0
    s1 = slot_sentences[idx:idx + p1_n]; idx += p1_n
    s2 = slot_sentences[idx:idx + p2_n]; idx += p2_n
    s3 = slot_sentences[idx:idx + p3_n]; idx += p3_n
    s4 = slot_sentences[idx:]

    def decorate(sent_list, start_connector=0):
        out = []
        for i, s in enumerate(sent_list):
            s = s.strip()
            if i % 2 == 0:
                conn = connectors[(i // 2 + start_connector) % (len(connectors) - 1)]
            else:
                conn = ""
            out.append(conn + s[0].lower() + s[1:] if s else s)
        return " ".join(out)

    if genre == "小故事":
        intro = (
            "In a small town nestled between rolling hills, a young learner named Tom faced a turning point "
            "that would reshape his understanding of effort and growth. "
            "Although the road ahead seemed uncertain, he believed that every challenge carried a hidden lesson.\n\n"
        )
        mid1 = "\n\nAs time went on, Tom gradually realized that success rarely comes overnight. "
        mid2 = "\n\nWhat impressed those around him most was not merely the final result, but the steady mindset he developed along the way. "
        ending = (
            "\n\nIn the end, Tom's journey taught him that genuine progress lies in remaining patient, "
            "staying open-minded, and turning every setback into a stepping stone toward a brighter future."
        )
        body = (
            intro + decorate(s1) + mid1 + decorate(s2, 2) + " " + decorate(s3, 4) +
            mid2 + decorate(s4, 6) + ending
        )
        return body, blanks

    elif genre == "对话":
        intro = (
            "A: Have you thought about how to prepare effectively for the CET-4/6 examination?\n"
            "B: Definitely. I believe that mastering vocabulary in context is far more useful than memorizing word lists mechanically.\n\n"
        )
        mid1 = "\n\nA: That makes sense. Many students also find it helpful to connect new words with real-life situations. "
        mid2 = "\n\nB: Exactly. Besides, reviewing regularly and reflecting on mistakes can make a lasting difference. "
        ending = (
            "\n\nA: I couldn't agree more. With consistent practice and a clear plan, we can gradually build both confidence and competence."
        )
        body = (
            intro + "B: " + decorate(s1) + mid1 + "B: " + decorate(s2, 2) +
            mid2 + "B: " + decorate(s3, 4) + "\n\nB: " + decorate(s4, 6) + ending
        )
        return body, blanks

    elif genre == "说明/学术":
        intro = (
            "In an era marked by rapid technological advancement and fierce competition, individuals are increasingly "
            "expected to adapt to changing circumstances. It is widely acknowledged that continuous learning serves "
            "as a cornerstone of personal and professional growth.\n\n"
        )
        mid1 = (
            "On the one hand, the complexity of modern tasks requires individuals to possess both practical competence "
            "and a clear understanding of surrounding conditions. "
        )
        mid2 = (
            "\n\nOn the other hand, effective solutions depend on both individual initiative and social support. "
        )
        ending = (
            "\n\nIn conclusion, the journey toward success is neither straightforward nor effortless. "
            "However, by remaining open-minded, embracing change, and learning from every experience, individuals can "
            "turn obstacles into stepping stones and achieve sustainable growth in the long run."
        )
        body = (
            intro + decorate(s1) + " " + mid1 + decorate(s2, 2) + mid2 + decorate(s3, 4) +
            "\n\n" + decorate(s4, 6) + ending
        )
        return body, blanks

    else:  # 四六级真题风
        intro = (
            "The following passage examines a topic frequently discussed in CET-4/6 reading materials: "
            "how individuals and organizations respond to change in a competitive environment. "
            "Recent surveys indicate that those who plan carefully and adjust promptly tend to perform better over time.\n\n"
        )
        mid1 = (
            "To begin with, modern society places high demands on both efficiency and adaptability. "
        )
        mid2 = (
            "\n\nFurthermore, the interaction between individual effort and external conditions should not be ignored. "
        )
        ending = (
            "\n\nTo sum up, no single factor can guarantee success, yet a combination of clear goals, "
            "flexible strategies, and sustained reflection often leads to more favorable outcomes. "
            "Therefore, cultivating these habits deserves long-term attention from both learners and educators."
        )
        body = (
            intro + decorate(s1) + " " + mid1 + decorate(s2, 2) + mid2 + decorate(s3, 4) +
            "\n\n" + decorate(s4, 6) + ending
        )
        return body, blanks


def render_article():
    template = st.session_state.article_template
    blanks = st.session_state.blanks
    submitted = st.session_state.submitted

    tokens = re.split(r"(__BLANK_\d+__)", template)
    html_parts = []

    for tok in tokens:
        m = re.fullmatch(r"__BLANK_(\d+)__", tok)
        if m:
            idx = int(m.group(1))
            ans = blanks[idx]["answer"]
            filled = blanks[idx]["filled"]

            if submitted:
                if not filled:
                    html_parts.append(
                        f'<span class="blank-wrong">未填，正确答案：{ans}</span>'
                    )
                elif filled == ans:
                    html_parts.append(
                        f'<span class="blank-correct">{filled}</span>'
                    )
                else:
                    html_parts.append(
                        f'<span class="blank-wrong">{filled}（应填：{ans}）</span>'
                    )
            else:
                if filled:
                    html_parts.append(
                        f'<span class="blank-filled">{filled}</span>'
                    )
                else:
                    html_parts.append('<span class="blank-empty">＿＿＿</span>')
        else:
            html_parts.append(tok.replace("\n", "<br>"))

    st.markdown(
        f'<div class="article-box">{"".join(html_parts)}</div>',
        unsafe_allow_html=True
    )


st.markdown(
    "<h1 style='text-align:center; color:#2C3E55;'>每日单词填空生成器 · 四六级</h1>",
    unsafe_allow_html=True
)

st.subheader("1. 输入今天的 10–20 个单词（空格或逗号隔开）")

word_text = st.text_area(
    "单词输入",
    key="word_input",
    placeholder="例如：efficient negotiate sufficient essential...",
    label_visibility="collapsed"
)

col1, col2, col3 = st.columns([2, 1, 1])
with col1:
    genre = st.selectbox("体裁", ["小故事", "对话", "说明/学术", "四六级真题风"])
with col2:
    generate_btn = st.button("✨ 生成填空文章", key="gen_btn", use_container_width=True)
with col3:
    def clear_all():
        st.session_state.word_input = ""
        st.session_state.blanks = []
        st.session_state.article_template = ""
        st.session_state.words = []
        st.session_state.submitted = False

    st.button("清空", key="clear_btn", on_click=clear_all, use_container_width=True)

if generate_btn:
    unique_words = parse_unique_words(word_text)
    if len(unique_words) < 1:
        st.warning("请先输入单词（建议 10–20 个）")
    else:
        article_template, blanks = build_article(unique_words, genre)
        st.session_state.article_template = article_template
        st.session_state.blanks = blanks
        st.session_state.words = unique_words
        st.session_state.submitted = False
        st.rerun()

st.subheader("2. 阅读文章（点击下方单词填入横线）")

if st.session_state.blanks:
    render_article()
else:
    st.info("点击上方“生成填空文章”后，这里会显示文章～")

st.subheader("3. 点击单词按钮，按顺序填入空位（每行4个）")

if st.session_state.words and st.session_state.blanks:
    blanks = st.session_state.blanks
    needed_count = Counter(b["answer"] for b in blanks)
    used_count = Counter(b["filled"] for b in blanks if b["filled"])

    cols = st.columns(4)
    for i, w in enumerate(st.session_state.words):
        remain = needed_count[w] - used_count[w]
        disabled = (remain <= 0) or st.session_state.submitted

        with cols[i % 4]:
            if st.button(
                w,
                key=f"word_btn_{i}_{w}",
                disabled=disabled,
                use_container_width=True
            ):
                next_idx = next(
                    (j for j, b in enumerate(blanks) if not b["filled"]),
                    None
                )
                if next_idx is not None:
                    blanks[next_idx]["filled"] = w
                    st.rerun()

    st.write("")
    c1, c2, c3 = st.columns(3)

    with c1:
        if st.button("撤销上一空", key="undo_btn", use_container_width=True):
            for j in range(len(st.session_state.blanks) - 1, -1, -1):
                if st.session_state.blanks[j]["filled"]:
                    st.session_state.blanks[j]["filled"] = None
                    break
            st.session_state.submitted = False
            st.rerun()

    with c2:
        if st.button("重置填空", key="reset_btn", use_container_width=True):
            for b in st.session_state.blanks:
                b["filled"] = None
            st.session_state.submitted = False
            st.rerun()

    with c3:
        if st.button("提交检查", key="submit_btn", use_container_width=True):
            st.session_state.submitted = True
            st.rerun()

    if st.session_state.submitted:
        blanks = st.session_state.blanks
        correct = sum(1 for b in blanks if b["filled"] == b["answer"])
        empty = sum(1 for b in blanks if not b["filled"])
        st.success(
            f"检查完成：答对 {correct} / {len(blanks)} 个，未填 {empty} 个（未填空和错题已显示正确答案）"
        )