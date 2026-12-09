"""Shannon-entropy fallback for key formats we don't have a pattern for yet."""

import math
import re
from collections import Counter

# Matches the keyword anywhere inside the identifier (e.g. "my_secret_key",
# "randomSecretValue"), not just when it's the whole identifier.
CANDIDATE_RE = re.compile(
    r"(?i)\w*(?:key|secret|token|password)\w*\s*[=:]\s*"
    r"['\"]([A-Za-z0-9_\-/+=]{16,})['\"]"
)

ENTROPY_THRESHOLD = 4.0  # bits/char; random base64/hex strings land well above this


def shannon_entropy(value: str) -> float:
    if not value:
        return 0.0
    counts = Counter(value)
    length = len(value)
    return -sum(
        (count / length) * math.log2(count / length) for count in counts.values()
    )


def find_high_entropy_candidates(text: str):
    """Yield (matched_name_context, value, entropy) for name-flagged assignments
    (api_key=, secret=, token=, ...) whose value is high-entropy enough to be a
    plausible random secret rather than a long placeholder/descriptive string."""
    for match in CANDIDATE_RE.finditer(text):
        value = match.group(1)
        entropy = shannon_entropy(value)
        if entropy >= ENTROPY_THRESHOLD:
            yield match.group(0), value, entropy
