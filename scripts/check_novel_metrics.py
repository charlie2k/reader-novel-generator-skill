#!/usr/bin/env python3
"""Check novel manuscript metrics, AI meta-artifact leaks, and script purity.

Pure Python 3 standard library. Designed for the「給讀者使用的小說產生器」skill.
Exit code 0 = PASS (no purity issues, no meta-leaks, and within target tolerance if given).
Exit code 1 = FAIL. Non-blocking rhythm & repetition findings are emitted as WARNING only.
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import statistics
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, List, Pattern, Tuple

# Carefully audited 1-to-1 strictly Simplified <-> Traditional pairs.
# Intentionally excludes ambiguous/shared/variant characters such as:
# 后, 里, 面, 干, 台, 才, 只, 云, 黑, 回, 表, 谷, 松, 冲, 斗, 制, 征, 系,
# 余, 范, 郁, 姜, 然, 却, 伙, 准, 叶, 宁, 温, 烟, 钟, 着, 著, 乾, 於, 才,
# 唱, 疑, 益, 算, 耀, 别/別 (excluded where regional font variants collide).
STRICT_SC_TC_PAIRS: List[Tuple[str, str]] = [
    ("发", "發"), ("么", "麼"), ("为", "為"), ("这", "這"), ("说", "說"),
    ("时", "時"), ("会", "會"), ("国", "國"), ("来", "來"), ("对", "對"),
    ("经", "經"), ("过", "過"), ("实", "實"), ("体", "體"), ("关", "關"),
    ("头", "頭"), ("问", "問"), ("题", "題"), ("书", "書"), ("听", "聽"),
    ("见", "見"), ("觉", "覺"), ("让", "讓"), ("给", "給"), ("从", "從"),
    ("还", "還"), ("没", "沒"), ("进", "進"), ("电", "電"), ("车", "車"),
    ("门", "門"), ("开", "開"), ("长", "長"), ("东", "東"), ("风", "風"),
    ("飞", "飛"), ("马", "馬"), ("鸟", "鳥"), ("鱼", "魚"), ("龙", "龍"),
    ("凤", "鳳"), ("红", "紅"), ("绿", "綠"), ("蓝", "藍"), ("们", "們"),
    ("个", "個"), ("样", "樣"), ("现", "現"), ("点", "點"), ("当", "當"),
    ("动", "動"), ("机", "機"), ("爱", "愛"), ("学", "學"), ("写", "寫"),
    ("读", "讀"), ("话", "話"), ("语", "語"), ("认", "認"), ("识", "識"),
    ("欢", "歡"), ("乐", "樂"), ("难", "難"), ("离", "離"), ("总", "總"),
    ("结", "結"), ("终", "終"), ("将", "將"), ("应", "應"), ("该", "該"),
    ("虽", "雖"), ("与", "與"), ("专", "專"), ("业", "業"), ("严", "嚴"),
    ("两", "兩"), ("临", "臨"), ("举", "舉"), ("义", "義"), ("习", "習"),
    ("买", "買"), ("乱", "亂"), ("争", "爭"), ("亏", "虧"), ("亚", "亞"),
    ("产", "產"), ("亲", "親"), ("亿", "億"), ("仅", "僅"), ("仓", "倉"),
    ("仪", "儀"), ("众", "眾"), ("优", "優"), ("伟", "偉"), ("传", "傳"),
    ("伤", "傷"), ("伦", "倫"), ("伪", "偽"), ("侠", "俠"), ("侦", "偵"),
    ("侧", "側"), ("侨", "僑"), ("俩", "倆"), ("俭", "儉"), ("倾", "傾"),
    ("偿", "償"), ("储", "儲"), ("儿", "兒"), ("党", "黨"), ("兰", "蘭"),
    ("兴", "興"), ("养", "養"), ("兽", "獸"), ("军", "軍"), ("农", "農"),
    ("决", "決"), ("况", "況"), ("净", "淨"), ("减", "減"), ("击", "擊"),
    ("创", "創"), ("刚", "剛"), ("剂", "劑"), ("剧", "劇"), ("劝", "勸"),
    ("务", "務"), ("势", "勢"), ("勋", "勳"), ("区", "區"), ("医", "醫"),
    ("华", "華"), ("协", "協"), ("单", "單"), ("卖", "賣"), ("卫", "衛"),
    ("厂", "廠"), ("厅", "廳"), ("历", "歷"), ("压", "壓"), ("双", "雙"),
    ("变", "變"), ("号", "號"), ("吓", "嚇"), ("吕", "呂"), ("吗", "嗎"),
    ("员", "員"), ("响", "響"), ("哑", "啞"), ("图", "圖"), ("团", "團"),
    ("园", "園"), ("围", "圍"), ("场", "場"), ("坏", "壞"), ("块", "塊"),
    ("坚", "堅"), ("坛", "壇"), ("坝", "壩"), ("声", "聲"), ("处", "處"),
    ("备", "備"), ("复", "復"), ("夺", "奪"), ("奖", "獎"), ("妇", "婦"),
    ("妈", "媽"), ("孙", "孫"), ("宝", "寶"), ("审", "審"), ("宪", "憲"),
    ("宽", "寬"), ("宾", "賓"), ("导", "導"), ("尔", "爾"), ("尘", "塵"),
    ("尽", "盡"), ("层", "層"), ("届", "屆"), ("属", "屬"), ("岁", "歲"),
    ("岛", "島"), ("岂", "豈"), ("带", "帶"), ("帮", "幫"), ("广", "廣"),
    ("庄", "莊"), ("庆", "慶"), ("废", "廢"), ("张", "張"), ("弯", "彎"),
    ("弹", "彈"), ("归", "歸"), ("录", "錄"), ("彻", "徹"), ("忆", "憶"),
    ("忧", "憂"), ("态", "態"), ("怀", "懷"), ("怜", "憐"), ("战", "戰"),
    ("戏", "戲"), ("扩", "擴"), ("扫", "掃"), ("扰", "擾"), ("担", "擔"),
    ("护", "護"), ("报", "報"), ("拟", "擬"), ("拥", "擁"), ("择", "擇"),
    ("挂", "掛"), ("换", "換"), ("损", "損"), ("据", "據"), ("数", "數"),
    ("无", "無"), ("旧", "舊"), ("显", "顯"), ("晓", "曉"), ("术", "術"),
    ("条", "條"), ("极", "極"), ("构", "構"), ("标", "標"), ("桥", "橋"),
    ("检", "檢"), ("楼", "樓"), ("树", "樹"), ("气", "氣"), ("泪", "淚"),
    ("浅", "淺"), ("湿", "濕"), ("灭", "滅"), ("灯", "燈"), ("灵", "靈"),
    ("烂", "爛"), ("烧", "燒"), ("热", "熱"), ("营", "營"), ("环", "環"),
    ("画", "畫"), ("异", "異"), ("疗", "療"), ("盘", "盤"), ("监", "監"),
    ("睁", "睜"), ("确", "確"), ("积", "積"), ("称", "稱"), ("稳", "穩"),
    ("竞", "競"), ("笔", "筆"), ("签", "簽"), ("简", "簡"), ("线", "線"),
    ("练", "練"), ("组", "組"), ("织", "織"), ("细", "細"), ("绕", "繞"),
    ("绘", "繪"), ("网", "網"), ("罗", "羅"), ("罚", "罰"), ("联", "聯"),
    ("脸", "臉"), ("脚", "腳"), ("脱", "脫"), ("脑", "腦"), ("脏", "臟"),
    ("节", "節"), ("药", "藥"), ("获", "獲"), ("萨", "薩"), ("虚", "虛"),
    ("虫", "蟲"), ("补", "補"), ("装", "裝"), ("裤", "褲"), ("观", "觀"),
    ("规", "規"), ("视", "視"), ("证", "證"), ("诉", "訴"), ("评", "評"),
    ("词", "詞"), ("试", "試"), ("诚", "誠"), ("详", "詳"), ("请", "請"),
    ("谈", "談"), ("谢", "謝"), ("谨", "謹"), ("负", "負"), ("财", "財"),
    ("责", "責"), ("账", "賬"), ("货", "貨"), ("质", "質"), ("购", "購"),
    ("贵", "貴"), ("费", "費"), ("资", "資"), ("赢", "贏"), ("赵", "趙"),
    ("赶", "趕"), ("轻", "輕"), ("较", "較"), ("载", "載"), ("输", "輸"),
    ("辞", "辭"), ("边", "邊"), ("达", "達"), ("迁", "遷"), ("违", "違"),
    ("连", "連"), ("迟", "遲"), ("选", "選"), ("遗", "遺"), ("遥", "遙"),
    ("邻", "鄰"), ("释", "釋"), ("铁", "鐵"), ("银", "銀"), ("错", "錯"),
    ("锁", "鎖"), ("镜", "鏡"), ("闪", "閃"), ("闭", "閉"), ("闻", "聞"),
    ("队", "隊"), ("阳", "陽"), ("阴", "陰"), ("阵", "陣"), ("阶", "階"),
    ("际", "際"), ("陆", "陸"), ("险", "險"), ("随", "隨"), ("隐", "隱"),
    ("雾", "霧"), ("静", "靜"), ("页", "頁"), ("顶", "頂"), ("项", "項"),
    ("顺", "順"), ("须", "須"), ("预", "預"), ("领", "領"), ("颖", "穎"),
    ("颜", "顏"), ("额", "額"), ("验", "驗"), ("鸡", "雞"), ("鸦", "鴉"),
    ("齐", "齊"), ("齿", "齒"),
]

STRICT_SC_CHARS = {sc for sc, _ in STRICT_SC_TC_PAIRS} | {"钟"}
STRICT_TC_CHARS = {tc for _, tc in STRICT_SC_TC_PAIRS}

LANG_CHOICES = [
    "zh-TW", "zh-CN", "en", "ja", "ko",
    "fr", "de", "es", "pt", "it", "vi", "id",
    "th", "ru", "ar", "other",
]
SCRIPT_CHOICES = ["auto", "latin", "cyrillic", "thai", "arabic", "none"]
CJK_LANGS = {"zh-TW", "zh-CN", "ja", "ko"}
LATIN_LANGS = {"en", "fr", "de", "es", "pt", "it", "vi", "id"}

RE_MD_HEADING = re.compile(r"^#{1,3}\s+(.+?)\s*$")
RE_CJK_CHAPTER = re.compile(
    r"^(第[零一二三四五六七八九十百千萬万0-9]+[章節节回卷部](?:\s+.*|[：:].*|$))"
)
RE_LATIN_WORD = re.compile(r"[A-Za-z]{2,}")
RE_STANDALONE_LATIN = re.compile(r"(?<![0-9A-Za-z])[A-Za-z](?![0-9A-Za-z])")
RE_HIRAGANA = re.compile(r"[\u3040-\u309F]")
RE_KATAKANA = re.compile(r"[\u30A0-\u30FF]")
RE_HANGUL = re.compile(r"[\uAC00-\uD7AF\u1100-\u11FF]")
RE_CYRILLIC = re.compile(r"[\u0400-\u04FF]")
RE_THAI = re.compile(r"[\u0E00-\u0E7F]")
RE_ARABIC = re.compile(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]")
RE_CJK_IDEOGRAPH = re.compile(r"[\u4E00-\u9FFF]")
RE_CJK_PUNCT = re.compile(r"[\u3000-\u303F\uFF01-\uFF60]")
RE_CJK_OR_DIGIT = re.compile(r"[\u4E00-\u9FFF0-9]")
RE_THAI_OR_DIGIT = re.compile(r"[\u0E00-\u0E7F0-9]")
RE_SEMICOLON = re.compile(r"[；;]")
RE_DASH = re.compile(r"—+|―+|─{2,}|--")

# AI/production meta-artifact leakage patterns
META_LEAK_PATTERNS: List[Tuple[str, Pattern[str]]] = [
    (
        "bracketed_meta",
        re.compile(
            r"(?:【|\(|\[|（)\s*(?:本章|本節|本节|字數|字数|約|约|共|TODO|FIXME|NOTE|備註|备注|大綱|大纲|伏筆|伏笔|待補|待补|AI|字)"
            r"[^】\)\]）]{0,40}(?:】|\)|\]|）)",
            re.IGNORECASE,
        ),
    ),
    (
        "word_count_label",
        re.compile(r"\b(?:word\s*count|char\s*count)\s*[:=]", re.IGNORECASE),
    ),
    (
        "meta_divider",
        re.compile(r"^---\s*(?:END|META|PROMPT|OUTLINE|NOTES?)\b", re.IGNORECASE),
    ),
    (
        "todo_marker",
        re.compile(r"\b(?:TODO|FIXME|TBD)\b"),
    ),
    (
        "assistant_chatter",
        re.compile(r"(?:以下為正文|以下是正文|希望您喜歡這個故事|希望你喜欢这个故事|As an AI\b)", re.IGNORECASE),
    ),
]


def resolve_script_family(lang: str, script_family: str = "auto") -> str:
    """Resolve the active script-purity profile from --lang and --script."""
    if script_family != "auto":
        return script_family
    if lang in CJK_LANGS:
        return lang
    if lang in LATIN_LANGS:
        return "latin"
    if lang == "ru":
        return "cyrillic"
    if lang == "th":
        return "thai"
    if lang == "ar":
        return "arabic"
    return "auto"


def is_char_counted_lang(lang: str, script_family: str = "auto") -> bool:
    """Return True for languages measured by non-whitespace character count."""
    return lang in CJK_LANGS or lang == "th" or script_family == "thai"


def strip_markdown_line(line: str) -> str:
    """Strip common Markdown syntax markers while preserving prose text."""
    text = line.strip()
    if not text:
        return ""
    if re.fullmatch(r"[-*_]{3,}", text):
        return ""
    text = re.sub(r"^#{1,6}\s+", "", text)
    text = re.sub(r"^>\s*", "", text)
    text = text.replace("**", "").replace("__", "").replace("`", "")
    # Remove single italic wrappers around text without altering interior spaces
    text = re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"\1", text)
    return text.strip()


def count_prose_length(text: str, lang: str, script_family: str = "auto") -> Tuple[int, int]:
    """Return (primary_metric, secondary_metric).

    For CJK languages: (body_chars_no_ws, cjk_and_digits).
    For Thai: (body_chars_no_ws, thai_and_digits).
    For alphabetic languages: (word_count, non_ws_chars).
    """
    no_ws = re.sub(r"\s+", "", text)
    if lang in CJK_LANGS:
        cjk_digits = len(RE_CJK_OR_DIGIT.findall(no_ws))
        return len(no_ws), cjk_digits
    if lang == "th" or script_family == "thai":
        thai_digits = len(RE_THAI_OR_DIGIT.findall(no_ws))
        return len(no_ws), thai_digits
    words = len(re.findall(r"\b[\w'-]+\b", text))
    return words, len(no_ws)


def mask_allowed_patterns(text: str, allow_patterns: List[Pattern[str]]) -> str:
    """Replace authorized multilingual exception matches with spaces."""
    masked = text
    for pat in allow_patterns:
        masked = pat.sub(lambda m: " " * len(m.group(0)), masked)
    return masked


def scan_line_purity(
    line: str,
    line_no: int,
    lang: str,
    allow_patterns: List[Pattern[str]],
    allow_semicolon: bool = False,
    allow_emdash: bool = False,
    script_family: str = "auto",
) -> List[Dict[str, object]]:
    """Scan a single prose line for script purity and punctuation redline issues."""
    issues: List[Dict[str, object]] = []
    masked = mask_allowed_patterns(line, allow_patterns)

    def add_issue(kind: str, sample: str) -> None:
        issues.append(
            {
                "line": line_no,
                "category": kind,
                "sample": sample,
                "snippet": line[:80],
            }
        )

    def check_regex(pattern: Pattern[str], category: str, limit: int = 40) -> None:
        found = pattern.findall(masked)
        if found:
            add_issue(category, "".join(dict.fromkeys(found))[:limit])

    def check_cjk_stray(suffix: str = "") -> None:
        cjk = RE_CJK_IDEOGRAPH.findall(masked) + RE_CJK_PUNCT.findall(masked)
        if cjk:
            add_issue(f"stray_cjk{suffix}", "".join(dict.fromkeys(cjk))[:40])
        kana = RE_HIRAGANA.findall(masked) + RE_KATAKANA.findall(masked)
        if kana:
            add_issue(f"stray_japanese_kana{suffix}", "".join(dict.fromkeys(kana))[:40])
        check_regex(RE_HANGUL, f"stray_korean_hangul{suffix}")

    def check_latin_words(suffix: str, include_standalone: bool = False) -> None:
        latin_all = RE_LATIN_WORD.findall(masked)
        if include_standalone:
            latin_all = latin_all + RE_STANDALONE_LATIN.findall(masked)
        if latin_all:
            add_issue(f"stray_latin{suffix}", ", ".join(dict.fromkeys(latin_all))[:60])

    if not allow_semicolon:
        semis = RE_SEMICOLON.findall(masked)
        if semis:
            add_issue("forbidden_semicolon", "".join(dict.fromkeys(semis)))
    if not allow_emdash:
        dashes = RE_DASH.findall(masked)
        if dashes:
            add_issue("forbidden_dash", ", ".join(dict.fromkeys(dashes))[:40])

    profile = resolve_script_family(lang, script_family)
    if profile == "none":
        return issues

    lang_suffix = f"_in_{lang.replace('-', '_')}"

    if profile == "zh-TW":
        sc_found = sorted({ch for ch in masked if ch in STRICT_SC_CHARS})
        if sc_found:
            add_issue("simplified_char_in_zh_TW", "".join(sc_found))
        check_latin_words("_in_zh_TW", include_standalone=True)
        kana = RE_HIRAGANA.findall(masked) + RE_KATAKANA.findall(masked)
        if kana:
            add_issue("stray_japanese_kana", "".join(dict.fromkeys(kana))[:40])
        check_regex(RE_HANGUL, "stray_korean_hangul")
        check_regex(RE_CYRILLIC, "stray_cyrillic")
        check_regex(RE_THAI, "stray_thai")
        check_regex(RE_ARABIC, "stray_arabic")

    elif profile == "zh-CN":
        tc_found = sorted({ch for ch in masked if ch in STRICT_TC_CHARS})
        if tc_found:
            add_issue("traditional_char_in_zh_CN", "".join(tc_found))
        check_latin_words("_in_zh_CN", include_standalone=True)
        kana = RE_HIRAGANA.findall(masked) + RE_KATAKANA.findall(masked)
        if kana:
            add_issue("stray_japanese_kana", "".join(dict.fromkeys(kana))[:40])
        check_regex(RE_HANGUL, "stray_korean_hangul")
        check_regex(RE_CYRILLIC, "stray_cyrillic")
        check_regex(RE_THAI, "stray_thai")
        check_regex(RE_ARABIC, "stray_arabic")

    elif profile == "ja":
        check_latin_words("_in_ja")
        check_regex(RE_HANGUL, "stray_korean_hangul_in_ja")
        check_regex(RE_CYRILLIC, "stray_cyrillic_in_ja")
        check_regex(RE_THAI, "stray_thai_in_ja")
        check_regex(RE_ARABIC, "stray_arabic_in_ja")

    elif profile == "ko":
        check_latin_words("_in_ko")
        kana = RE_HIRAGANA.findall(masked) + RE_KATAKANA.findall(masked)
        if kana:
            add_issue("stray_japanese_kana_in_ko", "".join(dict.fromkeys(kana))[:40])
        check_regex(RE_CYRILLIC, "stray_cyrillic_in_ko")
        check_regex(RE_THAI, "stray_thai_in_ko")
        check_regex(RE_ARABIC, "stray_arabic_in_ko")

    elif profile == "latin":
        check_cjk_stray(lang_suffix)
        check_regex(RE_CYRILLIC, f"stray_cyrillic{lang_suffix}")
        check_regex(RE_THAI, f"stray_thai{lang_suffix}")
        check_regex(RE_ARABIC, f"stray_arabic{lang_suffix}")

    elif profile == "cyrillic":
        check_cjk_stray(lang_suffix)
        check_latin_words(lang_suffix)
        check_regex(RE_THAI, f"stray_thai{lang_suffix}")
        check_regex(RE_ARABIC, f"stray_arabic{lang_suffix}")

    elif profile == "thai":
        check_cjk_stray(lang_suffix)
        check_latin_words(lang_suffix)
        check_regex(RE_CYRILLIC, f"stray_cyrillic{lang_suffix}")
        check_regex(RE_ARABIC, f"stray_arabic{lang_suffix}")

    elif profile == "arabic":
        check_cjk_stray(lang_suffix)
        check_latin_words(lang_suffix)
        check_regex(RE_CYRILLIC, f"stray_cyrillic{lang_suffix}")
        check_regex(RE_THAI, f"stray_thai{lang_suffix}")

    elif profile == "auto":
        check_cjk_stray(lang_suffix)

    return issues


def scan_meta_leaks(raw_line: str, line_no: int) -> List[Dict[str, object]]:
    """Scan raw line for AI/draft/production metadata leakage."""
    leaks: List[Dict[str, object]] = []
    stripped = raw_line.strip()
    if not stripped:
        return leaks
    for kind, pat in META_LEAK_PATTERNS:
        m = pat.search(stripped)
        if m:
            leaks.append(
                {
                    "line": line_no,
                    "category": f"meta_leak:{kind}",
                    "sample": m.group(0)[:60],
                    "snippet": stripped[:80],
                }
            )
    return leaks


CLICHE_WATCHLIST: List[str] = [
    "深吸了一口氣", "深吸一口氣", "心跳漏了一拍", "眼中閃過一絲", "嘴角勾起一抹",
    "空氣彷彿凝固", "時間彷彿靜止", "命運的齒輪", "不由自主地",
    "let out a breath", "heart skipped a beat", "eyes widened",
    "time seemed to stop", "couldn't help but",
]

RE_SENTENCE_SPLIT = re.compile(r"[。！？!?]+|\n+")
RE_DIALOGUE_OUTER = re.compile(r"「[^」]*」|“[^”]*”|\"[^\"]*\"")
RE_CLAUSE_SPLIT = re.compile(r"[\s，。！？；：、（）「」『』《》〈〉【】“”‘’\"'(),.!?;:\-—―]+")


def _extract_edge_window(text: str, char_counted: bool, from_start: bool) -> str | List[str]:
    if char_counted:
        compact = re.sub(r"\s+", "", text)
        return compact[:60] if from_start else compact[-60:]
    words = [w.lower() for w in re.findall(r"\b[\w'-]+\b", text)]
    return words[:20] if from_start else words[-20:]


def _check_similar_edges(
    chapter_bodies: List[Tuple[str, str]],
    char_counted: bool,
    from_start: bool,
    label: str,
    category: str,
) -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
    warnings: List[Dict[str, object]] = []
    similar_pairs: List[Dict[str, object]] = []
    min_len = 15 if char_counted else 6
    prefix_len = 6 if char_counted else 4

    windows: List[Tuple[str, str | List[str]]] = [
        (title, _extract_edge_window(body, char_counted, from_start))
        for title, body in chapter_bodies
    ]

    for i in range(len(windows)):
        t_a, w_a = windows[i]
        if len(w_a) < min_len:
            continue
        for j in range(i + 1, len(windows)):
            t_b, w_b = windows[j]
            if len(w_b) < min_len:
                continue
            ratio = difflib.SequenceMatcher(None, w_a, w_b).ratio()
            if ratio >= 0.55:
                similar_pairs.append({"chapters": [t_a, t_b], "similarity": round(ratio, 3)})

    if similar_pairs:
        sample = ", ".join(
            f"{p['chapters'][0]}↔{p['chapters'][1]} ({p['similarity']:.2f})"
            for p in similar_pairs[:3]
        )
        warnings.append(
            {
                "category": category,
                "message": f"Detected {len(similar_pairs)} similar chapter {label} pair(s): {sample}",
            }
        )

    prefix_groups: Dict[str, List[str]] = {}
    for title, win in windows:
        if len(win) < prefix_len:
            continue
        if char_counted:
            key = win[:prefix_len] if from_start else win[-prefix_len:]
        else:
            slice_w = win[:prefix_len] if from_start else win[-prefix_len:]
            key = " ".join(slice_w)
        prefix_groups.setdefault(key, []).append(title)

    for key, titles in prefix_groups.items():
        if len(titles) >= 3:
            warnings.append(
                {
                    "category": category,
                    "message": (
                        f"{len(titles)} chapters share identical {label} "
                        f"{'prefix' if from_start else 'suffix'} '{key}'"
                    ),
                }
            )
    return similar_pairs, warnings


ENDING_CARRIER_KEYWORDS: Dict[str, Tuple[str, ...]] = {
    "phone_message": (
        "手機", "簡訊", "訊息", "來電", "電話", "響起", "震動", "鈴聲", "通知", "未接",
        "phone", "text message", "message", "call", "rang", "ringing", "vibrated", "notification",
    ),
    "door_knock": (
        "敲門", "拍門", "門鈴", "門外有人", "踹門",
        "knock", "doorbell", "at the door",
    ),
    "letter_note": (
        "信封", "紙條", "便條", "寄件", "信件", "函件",
        "envelope", "note slipped", "letter",
    ),
}

RE_AGE_MARKER = re.compile(
    r"(?:\d{1,3}|[一二三四五六七八九十兩百]{1,3})\s*歲|\b\d{1,3}(?:-year-old|\s+years?\s+old)\b",
    re.IGNORECASE,
)
RE_PROFESSION_NOUN = re.compile(
    r"(?:醫師|醫生|護士|護理師|律師|檢察官|法官|警察|刑警|警官|工程師|教授|老師|教師|記者|"
    r"主管|總監|總裁|經理|秘書|顧問|設計師|建築師|會計師|財務長|執行長|老闆|店員|司機|"
    r"船長|艦長|將軍|隊長|偵探|研究員|科學家|作家|編輯|主播|攝影師|廚師|調酒師|學生|"
    r"大學生|高中生|實習生|助理|特工|殺手|傭兵|騎士|法師|祭司|長老|掌門|護衛|侍衛|管家|"
    r"\b(?:doctor|nurse|lawyer|prosecutor|judge|detective|officer|engineer|professor|teacher|"
    r"journalist|manager|director|executive|secretary|consultant|designer|architect|accountant|"
    r"owner|clerk|driver|captain|general|researcher|scientist|writer|editor|photographer|chef|"
    r"student|intern|assistant|agent|knight|guard|butler)\b)",
    re.IGNORECASE,
)
RE_INLINE_PUNCT_STRIP = re.compile(r"[\s，。！？；：、（）「」『』《》〈〉【】“”‘’\"'(),.!?;:\-—―]+")


def _normalize_dialogue(text: str, char_counted: bool) -> str:
    inner = text.strip()
    if inner and inner[0] in "「『“\"":
        inner = inner[1:]
    if inner and inner[-1] in "」』”\"":
        inner = inner[:-1]
    cleaned = RE_INLINE_PUNCT_STRIP.sub("" if char_counted else " ", inner).strip()
    return cleaned if char_counted else re.sub(r"\s+", " ", cleaned.lower())


def _extract_dialogue_affix(norm: str, char_counted: bool, from_start: bool) -> str:
    if char_counted:
        if len(norm) < 6:
            return ""
        return norm[:5] if from_start else norm[-5:]
    words = norm.split()
    if len(words) < 4:
        return ""
    return " ".join(words[:3] if from_start else words[-3:])


def _detect_form_repetition_candidates(
    chapter_bodies: List[Tuple[str, str]],
    dialogue_records: List[Dict[str, object]],
    prose_line_records: List[Tuple[str, int, str]],
    char_counted: bool,
) -> Tuple[Dict[str, object], List[Dict[str, object]]]:
    warnings: List[Dict[str, object]] = []
    chapter_index_map = {title: idx for idx, (title, _) in enumerate(chapter_bodies)}

    # 1. Repeated dialogue opening/closing formula patterns
    pattern_groups: Dict[Tuple[str, str], List[Dict[str, object]]] = {}
    for rec in dialogue_records:
        norm = _normalize_dialogue(str(rec["text"]), char_counted)
        if not norm:
            continue
        for pos, from_start in (("opening", True), ("closing", False)):
            affix = _extract_dialogue_affix(norm, char_counted, from_start)
            if affix:
                pattern_groups.setdefault((pos, affix), []).append(rec)

    repeated_dialogue_patterns: List[Dict[str, object]] = []
    for (pos, affix), recs in sorted(
        pattern_groups.items(), key=lambda kv: (-len(kv[1]), kv[0][0], kv[0][1])
    ):
        distinct_chapters = list(dict.fromkeys(str(r["chapter"]) for r in recs))
        if (len(recs) >= 3 and len(distinct_chapters) >= 2) or len(recs) >= 4:
            entry = {
                "position": pos,
                "pattern": affix,
                "count": len(recs),
                "chapters": distinct_chapters,
                "locations": [f"{r['chapter']}:L{r['line']}" for r in recs[:6]],
                "sample": str(recs[0]["text"])[:40],
                "note": "需動機審核（非模板判決）",
            }
            repeated_dialogue_patterns.append(entry)
            if len(repeated_dialogue_patterns) >= 5:
                break

    if repeated_dialogue_patterns:
        summary = ", ".join(
            f"[{p['position']}] '{p['pattern']}'×{p['count']} ({'/'.join(p['chapters'][:3])})"
            for p in repeated_dialogue_patterns[:3]
        )
        warnings.append(
            {
                "category": "repeated_dialogue_patterns",
                "message": (
                    f"重複對話句式候選（需動機審核，非模板判決）：{summary}"
                ),
            }
        )

    # 2. Repeated or near-identical dialogue line candidates (clusters >= 3)
    eligible = []
    for rec in dialogue_records:
        norm = _normalize_dialogue(str(rec["text"]), char_counted)
        enough = (len(norm) >= 6) if char_counted else (len(norm.split()) >= 4)
        if enough:
            eligible.append((rec, norm))

    clusters: List[List[Tuple[Dict[str, object], str]]] = []
    for rec, norm in eligible:
        placed = False
        for cluster in clusters:
            rep_norm = cluster[0][1]
            if difflib.SequenceMatcher(None, norm, rep_norm).ratio() >= 0.78:
                cluster.append((rec, norm))
                placed = True
                break
        if not placed:
            clusters.append([(rec, norm)])

    repeated_dialogue_candidates: List[Dict[str, object]] = []
    for cluster in sorted(clusters, key=lambda c: -len(c)):
        if len(cluster) < 3:
            continue
        recs = [item[0] for item in cluster]
        ch_indices = [chapter_index_map.get(str(r["chapter"]), -1) for r in recs]
        intervals = [
            ch_indices[k] - ch_indices[k - 1]
            for k in range(1, len(ch_indices))
            if ch_indices[k] >= 0 and ch_indices[k - 1] >= 0
        ]
        prev_cues = [str(r["prev_context"]).strip() for r in recs if str(r["prev_context"]).strip()]
        distinct_cues = list(dict.fromkeys(prev_cues))
        cross_cue_note = (
            "相鄰敘述線索不同，請校稿員確認是否跨人物重複"
            if len(distinct_cues) >= 2
            else "請校稿員結合上下文判斷屬母題、習慣或模板"
        )
        candidate = {
            "sample": str(recs[0]["text"])[:50],
            "count": len(recs),
            "occurrences": [
                {
                    "chapter": str(r["chapter"]),
                    "line": int(r["line"]),
                    "text": str(r["text"])[:60],
                    "prev_context": str(r["prev_context"])[:30],
                    "next_context": str(r["next_context"])[:30],
                }
                for r in recs
            ],
            "chapter_intervals": intervals,
            "context_note": cross_cue_note,
        }
        repeated_dialogue_candidates.append(candidate)
        locs = ", ".join(f"{o['chapter']}:L{o['line']}" for o in candidate["occurrences"][:5])
        warnings.append(
            {
                "category": "repeated_dialogue_candidates",
                "message": (
                    f"重複台詞候選 '{candidate['sample']}' ×{candidate['count']} "
                    f"（位置：{locs}；章距：{intervals}；{cross_cue_note}，出現次數本身不代表模板）"
                ),
            }
        )
        if len(repeated_dialogue_candidates) >= 5:
            break

    # 3. Chapter ending carrier concentration candidates
    chapter_ending_carrier_candidates: List[Dict[str, object]] = []
    n_chapters = len(chapter_bodies)
    if n_chapters >= 3:
        for carrier, keywords in ENDING_CARRIER_KEYWORDS.items():
            matched_chapters: List[Tuple[int, str, str]] = []
            for idx, (title, body) in enumerate(chapter_bodies):
                lines = [ln.strip() for ln in body.splitlines() if ln.strip()]
                tail = lines[-1] if lines else ""
                if char_counted:
                    tail_check = re.sub(r"\s+", "", body)[-120:] if len(tail) < 20 else tail
                    hit = next((kw for kw in keywords if kw in tail_check), None)
                else:
                    words = body.split()
                    tail_check = " ".join(words[-40:]) if len(tail.split()) < 10 else tail
                    tail_low = tail_check.lower()
                    hit = next((kw for kw in keywords if kw in tail_low), None)
                if hit:
                    matched_chapters.append((idx, title, hit))

            if len(matched_chapters) >= 3:
                idxs = [m[0] for m in matched_chapters]
                max_run = 1
                cur_run = 1
                for k in range(1, len(idxs)):
                    if idxs[k] == idxs[k - 1] + 1:
                        cur_run += 1
                        max_run = max(max_run, cur_run)
                    else:
                        cur_run = 1
                if len(matched_chapters) * 2 >= n_chapters or max_run >= 3:
                    ch_titles = [m[1] for m in matched_chapters]
                    hit_kws = list(dict.fromkeys(m[2] for m in matched_chapters))
                    entry = {
                        "carrier": carrier,
                        "chapter_count": len(matched_chapters),
                        "total_chapters": n_chapters,
                        "max_consecutive": max_run,
                        "chapters": ch_titles,
                        "keywords": hit_kws,
                        "note": "章末載體集中候選（請審核是否有劇情升級，非直接模板判決）",
                    }
                    chapter_ending_carrier_candidates.append(entry)
                    warnings.append(
                        {
                            "category": "chapter_ending_carrier_candidates",
                            "message": (
                                f"章末載體集中候選 [{carrier}] 出現於 {len(matched_chapters)}/{n_chapters} 章"
                                f"（最長連續 {max_run} 章，章節：{'、'.join(ch_titles[:5])}；"
                                f"關鍵詞：{'/'.join(hit_kws[:4])}；請審核是否具劇情升級，非直接模板判決）"
                            ),
                        }
                    )

    # 4. Formulaic character introduction sentence candidates (age + profession in same sentence)
    character_intro_formula_candidates: List[Dict[str, object]] = []
    for ch_title, line_no, text in prose_line_records:
        for sent in re.split(r"[。！？!?]+", text):
            s = sent.strip()
            if not s:
                continue
            if RE_AGE_MARKER.search(s) and RE_PROFESSION_NOUN.search(s):
                character_intro_formula_candidates.append(
                    {"chapter": ch_title, "line": line_no, "snippet": s[:60]}
                )
    if len(character_intro_formula_candidates) >= 3:
        sample = "; ".join(
            f"{c['chapter']}:L{c['line']} '{c['snippet'][:28]}'"
            for c in character_intro_formula_candidates[:4]
        )
        warnings.append(
            {
                "category": "character_intro_formula_candidates",
                "message": (
                    f"人物介紹句式候選（共 {len(character_intro_formula_candidates)} 句同含年齡與職業詞）："
                    f"{sample}（請審核是否過度像人物卡貼入正文，非直接模板判決）"
                ),
            }
        )

    candidate_data: Dict[str, object] = {
        "repeated_dialogue_patterns": repeated_dialogue_patterns,
        "repeated_dialogue_candidates": repeated_dialogue_candidates,
        "chapter_ending_carrier_candidates": chapter_ending_carrier_candidates,
        "character_intro_formula_candidates": (
            character_intro_formula_candidates
            if len(character_intro_formula_candidates) >= 3
            else []
        ),
    }
    return candidate_data, warnings


def analyze_rhythm_and_repetition(
    chapter_bodies: List[Tuple[str, str]],
    full_body: str,
    lang: str,
    script_family: str,
    primary_total: int,
    dialogue_records: List[Dict[str, object]] | None = None,
    prose_line_records: List[Tuple[str, int, str]] | None = None,
) -> Tuple[Dict[str, object], List[Dict[str, object]]]:
    """Compute non-blocking pacing and repetition candidate diagnostics."""
    char_counted = is_char_counted_lang(lang, script_family)
    warnings: List[Dict[str, object]] = []

    # 1. Sentence length rhythm
    raw_sents = [s.strip() for s in RE_SENTENCE_SPLIT.split(full_body) if s.strip()]
    sent_lengths: List[int] = []
    for s in raw_sents:
        if char_counted:
            length = len(re.sub(r"[\s，、；：「」『』（）《》〈〉【】“”‘’\"'(),.;:]", "", s))
        else:
            length = len(re.findall(r"\b[\w'-]+\b", s))
        if length > 0:
            sent_lengths.append(length)

    sent_count = len(sent_lengths)
    sent_mean = round(statistics.mean(sent_lengths), 2) if sent_count else 0.0
    if sent_count >= 2 and sent_mean > 0:
        sent_cv = round(statistics.pstdev(sent_lengths) / sent_mean, 3)
    else:
        sent_cv = 0.0
    if sent_count >= 15 and sent_cv < 0.22:
        warnings.append(
            {
                "category": "monotonous_sentence_length",
                "message": (
                    f"Sentence length variation is low (cv={sent_cv}, mean={sent_mean}, "
                    f"n={sent_count}); consider mixing short and long sentences"
                ),
            }
        )

    # 2. Dialogue ratio (outer quotes to avoid double-counting nested 『』 inside 「」)
    dialogue_text = "".join(m.group(0) for m in RE_DIALOGUE_OUTER.finditer(full_body))
    if char_counted:
        dialogue_len = len(re.sub(r"\s+", "", dialogue_text))
    else:
        dialogue_len = len(re.findall(r"\b[\w'-]+\b", dialogue_text))
    dialogue_ratio = round(dialogue_len / primary_total, 3) if primary_total > 0 else 0.0
    substantial = primary_total >= (600 if char_counted else 250)
    if substantial and (dialogue_ratio < 0.05 or dialogue_ratio > 0.80):
        warnings.append(
            {
                "category": "dialogue_ratio_imbalance",
                "message": (
                    f"Dialogue ratio is {dialogue_ratio:.1%}; verify pacing balance "
                    "(expected roughly 5%–80%)"
                ),
            }
        )

    # 3. Uniform chapter lengths
    chapter_lengths = [
        count_prose_length(body, lang, script_family)[0] for _, body in chapter_bodies
    ]
    chapter_len_cv: float | None = None
    if len(chapter_lengths) >= 2:
        ch_mean = statistics.mean(chapter_lengths)
        if ch_mean > 0:
            chapter_len_cv = round(statistics.pstdev(chapter_lengths) / ch_mean, 3)
    if (
        len(chapter_lengths) >= 4
        and all(ln >= 200 for ln in chapter_lengths)
        and chapter_len_cv is not None
        and chapter_len_cv < 0.04
    ):
        warnings.append(
            {
                "category": "uniform_chapter_lengths",
                "message": (
                    f"Chapter lengths are unusually uniform (cv={chapter_len_cv}, "
                    f"lengths={chapter_lengths})"
                ),
            }
        )

    # 4 & 5. Similar chapter openings / endings
    similar_openings, open_warnings = _check_similar_edges(
        chapter_bodies, char_counted, True, "opening", "similar_chapter_openings"
    )
    warnings.extend(open_warnings)
    similar_endings, end_warnings = _check_similar_edges(
        chapter_bodies, char_counted, False, "ending", "similar_chapter_endings"
    )
    warnings.extend(end_warnings)

    # 6a. High-frequency cliché watchlist
    lower_body = full_body.lower()
    repeated_cliches: List[Dict[str, object]] = []
    for phrase in CLICHE_WATCHLIST:
        count = lower_body.count(phrase.lower())
        if count >= 3:
            repeated_cliches.append({"phrase": phrase, "count": count})
            warnings.append(
                {
                    "category": "repeated_cliches",
                    "message": f"High-frequency cliché '{phrase}' appears {count} times",
                }
            )

    # 6b. Repeated n-gram phrases (non-noisy top 5)
    ngram_counts: Counter[str] = Counter()
    if char_counted:
        for seg in RE_CLAUSE_SPLIT.split(full_body):
            if len(seg) >= 8:
                seen_in_seg = set()
                for idx in range(len(seg) - 7):
                    sub = seg[idx : idx + 8]
                    if sub not in seen_in_seg:
                        ngram_counts[sub] += 1
                        seen_in_seg.add(sub)
    else:
        words = [w.lower() for w in re.findall(r"\b[\w'-]+\b", full_body)]
        for idx in range(len(words) - 4):
            ngram_counts[" ".join(words[idx : idx + 5])] += 1

    repeated_phrases: List[Dict[str, object]] = []
    selected_keys: List[str] = []
    for phrase, count in ngram_counts.most_common():
        if count < 4:
            break
        if char_counted:
            if any(
                any(phrase[k : k + 5] in prev for k in range(len(phrase) - 4))
                for prev in selected_keys
            ):
                continue
        else:
            p_words = phrase.split()
            if any(
                sum(1 for w in p_words if w in prev.split()) >= 4 for prev in selected_keys
            ):
                continue
        selected_keys.append(phrase)
        repeated_phrases.append({"phrase": phrase, "count": count})
        if len(repeated_phrases) >= 5:
            break

    if repeated_phrases:
        summary = ", ".join(f"'{p['phrase']}'×{p['count']}" for p in repeated_phrases)
        warnings.append(
            {
                "category": "repeated_phrases",
                "message": f"Repeated phrase(s) candidate (review for motif vs filler): {summary}",
            }
        )

    # 7. Round-2 form repetition candidates (dialogue patterns/lines, ending carriers, intro formula)
    candidate_data, candidate_warnings = _detect_form_repetition_candidates(
        chapter_bodies,
        dialogue_records or [],
        prose_line_records or [],
        char_counted,
    )
    warnings.extend(candidate_warnings)

    rhythm_metrics: Dict[str, object] = {
        "sentence_count": sent_count,
        "sentence_len_mean": sent_mean,
        "sentence_len_cv": sent_cv,
        "dialogue_ratio": dialogue_ratio,
        "chapter_len_cv": chapter_len_cv,
        "similar_chapter_openings": similar_openings,
        "similar_chapter_endings": similar_endings,
        "repeated_cliches": repeated_cliches,
        "repeated_phrases": repeated_phrases,
        **candidate_data,
    }
    return rhythm_metrics, warnings


def analyze_manuscript(
    file_path: Path,
    lang: str,
    target: int | None,
    tolerance: float,
    allow_regexes: List[str],
    allow_semicolon: bool = False,
    allow_emdash: bool = False,
    script_family: str = "auto",
) -> Dict[str, object]:
    """Run chapter parsing, length metrics, meta-leak scan, and script purity checks."""
    allow_patterns = [re.compile(r_str) for r_str in allow_regexes]
    raw_lines = file_path.read_text(encoding="utf-8").splitlines()

    chapters: List[Dict[str, object]] = []
    chapter_bodies: List[Tuple[str, str]] = []
    dialogue_records: List[Dict[str, object]] = []
    prose_line_records: List[Tuple[str, int, str]] = []
    current_title = "(Front Matter / Untitled)"
    current_lines: List[str] = []
    all_prose_lines: List[str] = []
    purity_issues: List[Dict[str, object]] = []
    meta_leaks: List[Dict[str, object]] = []
    prev_clean_line = ""

    def flush_chapter() -> None:
        if not current_lines:
            return
        body = "\n".join(current_lines)
        primary, secondary = count_prose_length(body, lang, script_family)
        chapters.append(
            {
                "title": current_title,
                "primary_count": primary,
                "secondary_count": secondary,
            }
        )
        chapter_bodies.append((current_title, body))

    for idx, raw in enumerate(raw_lines, start=1):
        meta_leaks.extend(scan_meta_leaks(raw, idx))

        stripped = raw.strip()
        m_md = RE_MD_HEADING.match(stripped)
        m_cjk = RE_CJK_CHAPTER.match(stripped) if not m_md else None

        is_heading = False
        heading_title = ""
        if m_md:
            is_heading = True
            heading_title = m_md.group(1).strip()
        elif m_cjk:
            is_heading = True
            heading_title = m_cjk.group(1).strip()

        if is_heading:
            # Purity check headings as well (strip leading markdown hashes only)
            purity_issues.extend(
                scan_line_purity(
                    heading_title,
                    idx,
                    lang,
                    allow_patterns,
                    allow_semicolon=allow_semicolon,
                    allow_emdash=allow_emdash,
                    script_family=script_family,
                )
            )
            # Avoid pushing an empty title-only front matter chunk
            if current_lines:
                flush_chapter()
                current_lines = []
            current_title = heading_title
            prev_clean_line = ""
            continue

        clean_line = strip_markdown_line(raw)
        if not clean_line:
            continue

        current_lines.append(clean_line)
        all_prose_lines.append(clean_line)
        prose_line_records.append((current_title, idx, clean_line))
        for dm in RE_DIALOGUE_OUTER.finditer(clean_line):
            before = clean_line[max(0, dm.start() - 25) : dm.start()].strip()
            after = clean_line[dm.end() : dm.end() + 25].strip()
            if not before and prev_clean_line:
                before = prev_clean_line[-25:].strip()
            dialogue_records.append(
                {
                    "chapter": current_title,
                    "line": idx,
                    "text": dm.group(0),
                    "prev_context": before,
                    "next_context": after,
                }
            )
        prev_clean_line = clean_line
        purity_issues.extend(
            scan_line_purity(
                clean_line,
                idx,
                lang,
                allow_patterns,
                allow_semicolon=allow_semicolon,
                allow_emdash=allow_emdash,
                script_family=script_family,
            )
        )

    flush_chapter()

    full_body = "\n".join(all_prose_lines)
    total_primary, total_secondary = count_prose_length(full_body, lang, script_family)
    rhythm_metrics, warnings = analyze_rhythm_and_repetition(
        chapter_bodies,
        full_body,
        lang,
        script_family,
        total_primary,
        dialogue_records=dialogue_records,
        prose_line_records=prose_line_records,
    )

    target_check: Dict[str, object] | None = None
    target_ok = True
    if target is not None:
        low = int(round(target * (1.0 - tolerance)))
        high = int(round(target * (1.0 + tolerance)))
        target_ok = low <= total_primary <= high
        target_check = {
            "target": target,
            "tolerance": tolerance,
            "min_allowed": low,
            "max_allowed": high,
            "actual": total_primary,
            "passed": target_ok,
        }

    passed = (len(purity_issues) == 0) and (len(meta_leaks) == 0) and target_ok
    char_counted = is_char_counted_lang(lang, script_family)
    if lang in CJK_LANGS:
        secondary_label = "cjk_and_digits"
    elif lang == "th" or script_family == "thai":
        secondary_label = "thai_and_digits"
    else:
        secondary_label = "non_ws_chars"

    return {
        "file": str(file_path),
        "lang": lang,
        "script_profile": resolve_script_family(lang, script_family),
        "status": "PASS" if passed else "FAIL",
        "chapter_count": len(chapters),
        "metrics": {
            "primary_label": "body_chars_no_ws" if char_counted else "word_count",
            "primary_count": total_primary,
            "secondary_label": secondary_label,
            "secondary_count": total_secondary,
        },
        "target_check": target_check,
        "chapters": chapters,
        "purity_issue_count": len(purity_issues),
        "purity_issues": purity_issues,
        "meta_leak_count": len(meta_leaks),
        "meta_leaks": meta_leaks,
        "rhythm_metrics": rhythm_metrics,
        "warning_count": len(warnings),
        "warnings": warnings,
    }


def print_report(result: Dict[str, object]) -> None:
    """Print a concise human-readable report."""
    metrics = result["metrics"]
    rm = result["rhythm_metrics"]
    print(f"STATUS: {result['status']}")
    print(f"File: {result['file']}")
    print(f"Language: {result['lang']} (script profile: {result['script_profile']})")
    print(f"Chapters detected: {result['chapter_count']}")
    print(
        f"Length: {metrics['primary_count']} ({metrics['primary_label']}), "
        f"{metrics['secondary_count']} ({metrics['secondary_label']})"
    )

    tc = result["target_check"]
    if tc is not None:
        state = "PASS" if tc["passed"] else "FAIL"
        print(
            f"Target check [{state}]: target={tc['target']} "
            f"(±{int(round(tc['tolerance'] * 100))}%, "
            f"range {tc['min_allowed']}–{tc['max_allowed']}), actual={tc['actual']}"
        )

    if result["chapters"]:
        print("Per-chapter breakdown:")
        for ch in result["chapters"]:
            print(
                f"  - {ch['title']}: {ch['primary_count']} {metrics['primary_label']} "
                f"({ch['secondary_count']} {metrics['secondary_label']})"
            )

    print(f"Script purity issues: {result['purity_issue_count']}")
    for issue in result["purity_issues"]:
        print(
            f"  [PURITY] line {issue['line']} ({issue['category']}): "
            f"'{issue['sample']}' | {issue['snippet']}"
        )

    print(f"Meta-artifact leaks: {result['meta_leak_count']}")
    for leak in result["meta_leaks"]:
        print(
            f"  [META] line {leak['line']} ({leak['category']}): "
            f"'{leak['sample']}' | {leak['snippet']}"
        )

    ch_cv_str = f"{rm['chapter_len_cv']:.3f}" if rm["chapter_len_cv"] is not None else "n/a"
    print(
        f"Rhythm metrics: sentences={rm['sentence_count']}, "
        f"mean_len={rm['sentence_len_mean']}, sent_len_cv={rm['sentence_len_cv']:.3f}, "
        f"dialogue_ratio={rm['dialogue_ratio']:.1%}, chapter_len_cv={ch_cv_str}"
    )
    print(f"Rhythm & repetition warnings (non-blocking): {result['warning_count']}")
    for warn in result["warnings"]:
        print(f"  [WARNING] ({warn['category']}): {warn['message']}")


def parse_args(argv: List[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Check novel manuscript word/char count, meta leaks, and script purity."
    )
    parser.add_argument("file", type=Path, help="Path to manuscript (.md or .txt)")
    parser.add_argument(
        "--lang",
        choices=LANG_CHOICES,
        default="zh-TW",
        help="Target language contract code (default: zh-TW)",
    )
    parser.add_argument(
        "--script",
        choices=SCRIPT_CHOICES,
        default="auto",
        help="Override script-family purity check profile (default: auto)",
    )
    parser.add_argument(
        "--target",
        type=int,
        default=None,
        help="Optional target length (chars for CJK/Thai, words for alphabetic)",
    )
    parser.add_argument(
        "--tolerance",
        type=float,
        default=0.15,
        help="Relative tolerance around --target (default: 0.15)",
    )
    parser.add_argument(
        "--allow-regex",
        action="append",
        default=[],
        help="Repeatable regex for authorized plot-justified multilingual exceptions",
    )
    parser.add_argument(
        "--allow-semicolon",
        action="store_true",
        help="Allow semicolons (；/;) when explicitly requested by the user",
    )
    parser.add_argument(
        "--allow-emdash",
        action="store_true",
        help="Allow dashes (——/—/―/──/--) when explicitly requested by the user",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output machine-readable JSON instead of text summary",
    )
    return parser.parse_args(argv)


def main(argv: List[str] | None = None) -> int:
    args = parse_args(argv)
    if not args.file.is_file():
        print(f"ERROR: File not found: {args.file}", file=sys.stderr)
        return 2
    if args.tolerance < 0:
        print("ERROR: --tolerance must be >= 0", file=sys.stderr)
        return 2

    result = analyze_manuscript(
        file_path=args.file,
        lang=args.lang,
        target=args.target,
        tolerance=args.tolerance,
        allow_regexes=args.allow_regex,
        allow_semicolon=args.allow_semicolon,
        allow_emdash=args.allow_emdash,
        script_family=args.script,
    )
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_report(result)
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
