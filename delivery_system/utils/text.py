ENGLISH_DIGITS = '0123456789'
PERSIAN_DIGITS = '۰۱۲۳۴۵۶۷۸۹'
ARABIC_DIGITS = '٠١٢٣٤٥٦٧٨٩'

_DIGITS_TO_ENGLISH = str.maketrans(
    PERSIAN_DIGITS + ARABIC_DIGITS,
    ENGLISH_DIGITS + ENGLISH_DIGITS,
)
_ENGLISH_TO_PERSIAN = str.maketrans(ENGLISH_DIGITS, PERSIAN_DIGITS)
_ENGLISH_TO_ARABIC = str.maketrans(ENGLISH_DIGITS, ARABIC_DIGITS)


def normalize_digits(value: str) -> str:
    """Convert Persian and Arabic-Indic digits to their English equivalents."""
    return value.translate(_DIGITS_TO_ENGLISH)


def digit_search_variants(value: str) -> tuple[str, ...]:
    """Return equivalent digit forms so searches work regardless of keyboard locale."""
    normalized = normalize_digits(value)
    variants = (
        value,
        normalized,
        normalized.translate(_ENGLISH_TO_PERSIAN),
        normalized.translate(_ENGLISH_TO_ARABIC),
    )
    return tuple(dict.fromkeys(variant for variant in variants if variant))
