#!/usr/bin/env python3
"""Check novel manuscript metrics, AI meta-artifact leaks, and script purity.

Pure Python 3 standard library. Designed for the「給讀者使用的小說產生器」skill.
Exit code 0 = PASS (no purity issues, no meta-leaks, and within target tolerance if given).
Exit code 1 = FAIL.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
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
    current_title = "(Front Matter / Untitled)"
    current_lines: List[str] = []
    all_prose_lines: List[str] = []
    purity_issues: List[Dict[str, object]] = []
    meta_leaks: List[Dict[str, object]] = []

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
            continue

        clean_line = strip_markdown_line(raw)
        if not clean_line:
            continue

        current_lines.append(clean_line)
        all_prose_lines.append(clean_line)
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
    }


def print_report(result: Dict[str, object]) -> None:
    """Print a concise human-readable report."""
    metrics = result["metrics"]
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
