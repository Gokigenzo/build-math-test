"""Revised Bloom's Taxonomy constants and bidirectional VN 4-level mapping."""

BLOOM_LEVELS = (
    "remember",
    "understand",
    "apply",
    "analyze",
    "evaluate",
    "create",
)

VN_LEVELS = ("NB", "TH", "VD", "VDC")

BLOOM_LABEL_STYLES = ("vn4", "bloom6", "both")

BLOOM_TO_VN = {
    "remember": "NB",
    "understand": "TH",
    "apply": "VD",
    "analyze": "VD",
    "evaluate": "VDC",
    "create": "VDC",
}

VN_TO_BLOOM = {
    "NB": ("remember",),
    "TH": ("understand",),
    "VD": ("apply", "analyze"),
    "VDC": ("evaluate", "create"),
}

BLOOM_VI_NAMES = {
    "remember": "Nhớ",
    "understand": "Hiểu",
    "apply": "Vận dụng",
    "analyze": "Phân tích",
    "evaluate": "Đánh giá",
    "create": "Sáng tạo",
}

VN_VI_NAMES = {
    "NB": "Nhận biết",
    "TH": "Thông hiểu",
    "VD": "Vận dụng",
    "VDC": "Vận dụng cao",
}

BLOOM_RANK = {level: idx for idx, level in enumerate(BLOOM_LEVELS, 1)}


def validate_bloom_level(value, location):
    if not isinstance(value, str) or value not in BLOOM_TO_VN:
        valid = ", ".join(BLOOM_LEVELS)
        raise ValueError(f"{location}: bậc Bloom không hợp lệ ({value!r}). Hợp lệ: {valid}.")
    return value


def validate_vn_level(value, location):
    if not isinstance(value, str) or value not in VN_TO_BLOOM:
        valid = ", ".join(VN_LEVELS)
        raise ValueError(f"{location}: mức VN không hợp lệ ({value!r}). Hợp lệ: {valid}.")
    return value


def validate_bloom_style(value, location="Trường 'bloom_label_style'"):
    if not isinstance(value, str) or value not in BLOOM_LABEL_STYLES:
        valid = ", ".join(BLOOM_LABEL_STYLES)
        raise ValueError(f"{location} không hợp lệ ({value!r}). Hợp lệ: {valid}.")
    return value


def validate_sub_blooms(value, location):
    if not isinstance(value, list) or len(value) != 4:
        raise ValueError(f"{location}: 'sub_blooms' phải là mảng đúng 4 bậc Bloom cho các ý a)–d).")
    return [
        validate_bloom_level(item, f"{location}, ý {label}")
        for label, item in zip(("a)", "b)", "c)", "d)"), value)
    ]


def is_non_decreasing_blooms(levels):
    ranks = [BLOOM_RANK[lvl] for lvl in levels]
    return all(left <= right for left, right in zip(ranks, ranks[1:]))


def format_bloom_tag(bloom, style="vn4"):
    validate_bloom_level(bloom, "format_bloom_tag")
    validate_bloom_style(style)
    vn = BLOOM_TO_VN[bloom]
    vi = BLOOM_VI_NAMES[bloom]
    if style == "vn4":
        return f"[{vn}]"
    if style == "bloom6":
        return f"[{vi}]"
    return f"[{vn} · {vi}]"
