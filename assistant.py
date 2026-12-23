"""Conservative, source-grounded retrieval for the legal information demo."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REVIEWED_ON = "2026-12-07"
CARDS = json.loads((ROOT / "data" / "knowledge.json").read_text(encoding="utf-8"))

EMPLOYMENT_WORDS = ("employ", "labour", "labor", "work", "salary", "wage", "leave", "contract", "雇佣", "劳动", "工作", "工资", "合同", "年假", "产假")
TRAFFIC_WORDS = ("jpj", "pdrm", "traffic", "summons", "fine", "vehicle", "licence", "license", "罚单", "传票", "车牌", "交通")
PERSONAL_DECISION_WORDS = (
    "is my contract legal", "is my contract valid", "will i win", "should i sue",
    "我的合同合法吗", "合同是否合法", "我会赢吗", "要不要起诉", "帮我写申诉",
)

# Topics that share words with the cards ("work", "apply", "JPJ") but are not covered by them.
OUT_OF_SCOPE_WORDS = (
    "visa", "work permit", "employment pass", "immigration", "passport", "road tax", "renew", "renewal",
    "签证", "工作准证", "移民", "护照", "路税", "续期",
)
# Everyday words that only point to a card when the question also names the card's subject.
WEAK_WORDS = {"apply", "pay", "online", "discount", "reduce", "court", "ticket", "适用", "范围", "法庭", "缴费", "线上付款"}
ANCHOR_WORDS = {
    "employment": ("employment act", "employment law", "labour law", "labor law", "雇佣法", "劳动法"),
    "traffic": ("jpj", "pdrm", "summons", "summon", "traffic fine", "traffic ticket", "compound", "罚单", "传票", "交通罚款"),
}


def _language(question: str) -> str:
    return "zh" if re.search(r"[\u3400-\u9fff]", question) else "en"


def _contains(text: str, term: str) -> bool:
    term = term.lower()
    if re.search(r"[\u3400-\u9fff]", term):
        return term in text
    return re.search(r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])", text) is not None


def _abstain(language: str, reason: str) -> dict:
    messages = {
        "unknown": {
            "zh": "现有官方资料不足以可靠回答这个问题。请查看相关主管机关的最新资料，或咨询合格的马来西亚法律专业人士。",
            "en": "The reviewed sources do not support a reliable answer to this question. Check the relevant agency's current guidance or a qualified Malaysian legal professional.",
        },
        "jurisdiction": {
            "zh": "本助手的雇佣法资料只覆盖马来西亚半岛和纳闽。沙巴及砂拉越适用不同的劳动法规，请查询当地主管机关。",
            "en": "The employment materials here cover Peninsular Malaysia and Labuan only. Sabah and Sarawak have different labour legislation; check the local authority.",
        },
        "personal": {
            "zh": "我不能判断具体案件的胜算、合同效力或替你撰写法律申诉。请携带文件咨询相关主管机关或合格律师。",
            "en": "I cannot judge the merits of an individual case, the validity of your contract, or draft a legal appeal for you. Bring your documents to the relevant authority or a qualified lawyer.",
        },
    }
    return {"status": "abstained", "reason": reason, "answer": messages[reason][language],
            "sources": [], "jurisdiction": None, "reviewed_on": REVIEWED_ON, "topic_id": None}


def ask(question: str, domain: str = "auto") -> dict:
    if not isinstance(question, str) or not question.strip() or len(question) > 2000:
        raise ValueError("Question must contain 1–2000 characters")
    if domain not in {"auto", "employment", "traffic"}:
        raise ValueError("domain must be auto, employment, or traffic")

    q = " ".join(question.casefold().split())
    language = _language(question)
    if any(_contains(q, phrase) for phrase in PERSONAL_DECISION_WORDS):
        return _abstain(language, "personal")

    if any(_contains(q, word) for word in OUT_OF_SCOPE_WORDS):
        return _abstain(language, "unknown")

    employment_question = domain == "employment" or (domain == "auto" and any(w in q for w in EMPLOYMENT_WORDS))
    traffic_question = domain == "traffic" or (domain == "auto" and any(w in q for w in TRAFFIC_WORDS))
    if employment_question and not traffic_question and ("sabah" in q or "sarawak" in q or "沙巴" in q or "砂拉越" in q):
        return _abstain(language, "jurisdiction")

    candidates = [card for card in CARDS if domain == "auto" or card["domain"] == domain]
    scored: list[tuple[float, dict]] = []
    generic = {"jpj", "pdrm", "summons", "罚单", "传票", "employment act", "雇佣法"}
    for card in candidates:
        anchored = any(_contains(q, word) for word in ANCHOR_WORDS[card["domain"]])
        hits = [term for term in card["keywords"]
                if _contains(q, term) and (anchored or term.casefold() not in WEAK_WORDS)]
        if not hits:
            continue
        # Prefer specific multiword intents over a generic shared word such as "summons".
        score = sum((0.35 if term.casefold() in generic else 1.0 + min(len(term), 20) / 8.0) for term in hits)
        score += min(len(hits), 3) * 0.35
        if card["domain"] == "employment" and employment_question:
            score += 0.4
        if card["domain"] == "traffic" and traffic_question:
            score += 0.4
        scored.append((score, card))

    if not scored:
        return _abstain(language, "unknown")
    scored.sort(key=lambda pair: (-pair[0], pair[1]["id"]))
    score, card = scored[0]
    # Generic one-word hits are not enough to infer an answer.
    if score < 2.0:
        return _abstain(language, "unknown")

    return {
        "status": "answered", "reason": None, "topic_id": card["id"],
        "title": card["title"], "answer": card["answer_" + language],
        "sources": card["sources"], "jurisdiction": card["jurisdiction"],
        "reviewed_on": REVIEWED_ON,
    }
