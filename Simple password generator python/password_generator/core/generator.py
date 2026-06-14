"""
core/generator.py
-----------------
Core password generation and strength evaluation logic.
All cryptographically secure randomness uses the `secrets` module
(PEP 506) instead of `random`, ensuring passwords are suitable
for security-sensitive contexts.
"""

import secrets
import string
import math
from dataclasses import dataclass, field
from typing import Optional


# ---------------------------------------------------------------------------
# Character pool constants
# ---------------------------------------------------------------------------
UPPERCASE   = string.ascii_uppercase          # A-Z
LOWERCASE   = string.ascii_lowercase          # a-z
DIGITS      = string.digits                   # 0-9
SPECIAL     = "!@#$%^&*()-_=+[]{}|;:,.<>?"   # curated special chars


@dataclass
class PasswordOptions:
    """
    Encapsulates all user-selected options for password generation.

    Attributes:
        length      : Desired password length (8–128 characters).
        use_upper   : Include uppercase letters (A-Z).
        use_lower   : Include lowercase letters (a-z).
        use_digits  : Include numeric digits (0-9).
        use_special : Include special characters.
        exclude_ambiguous : Exclude visually similar chars (0, O, l, 1, I).
    """
    length:            int  = 16
    use_upper:         bool = True
    use_lower:         bool = True
    use_digits:        bool = True
    use_special:       bool = True
    exclude_ambiguous: bool = False


@dataclass
class PasswordResult:
    """
    Holds the generated password along with its strength metrics.

    Attributes:
        password       : The generated password string.
        entropy_bits   : Shannon entropy in bits.
        strength_label : Human-readable label (Weak / Fair / Strong / Very Strong).
        strength_score : Normalised score 0-100 for the progress bar.
        pool_size      : Size of the character pool used.
    """
    password:       str
    entropy_bits:   float
    strength_label: str
    strength_score: int
    pool_size:      int


# Visually ambiguous characters to optionally exclude
_AMBIGUOUS = frozenset("0Ol1I")


def build_pool(options: PasswordOptions) -> str:
    """
    Build the character pool based on user options.

    Args:
        options: A :class:`PasswordOptions` instance.

    Returns:
        A deduplicated string of allowed characters.

    Raises:
        ValueError: If no character categories are selected.
    """
    pool: list[str] = []

    if options.use_upper:
        pool.append(UPPERCASE)
    if options.use_lower:
        pool.append(LOWERCASE)
    if options.use_digits:
        pool.append(DIGITS)
    if options.use_special:
        pool.append(SPECIAL)

    if not pool:
        raise ValueError(
            "At least one character category must be selected."
        )

    combined = "".join(pool)

    # Remove ambiguous characters if requested
    if options.exclude_ambiguous:
        combined = "".join(ch for ch in combined if ch not in _AMBIGUOUS)

    # Deduplicate while preserving a meaningful order
    seen: set[str] = set()
    result: list[str] = []
    for ch in combined:
        if ch not in seen:
            seen.add(ch)
            result.append(ch)

    return "".join(result)


def calculate_entropy(pool_size: int, length: int) -> float:
    """
    Calculate Shannon entropy: H = L * log2(N)
    where L = password length, N = pool size.

    Args:
        pool_size : Number of unique characters in the pool.
        length    : Password length.

    Returns:
        Entropy in bits (float).
    """
    if pool_size <= 1 or length <= 0:
        return 0.0
    return length * math.log2(pool_size)


def _entropy_to_strength(entropy: float) -> tuple[str, int]:
    """
    Map entropy (bits) to a human-readable label and a 0-100 score.

    Thresholds (industry-standard):
        < 40  bits  → Weak
        40-59 bits  → Fair
        60-79 bits  → Strong
        ≥ 80  bits  → Very Strong

    Args:
        entropy: Entropy value in bits.

    Returns:
        Tuple of (label: str, score: int).
    """
    if entropy < 40:
        score = max(5, int((entropy / 40) * 30))
        return "Weak", score
    elif entropy < 60:
        score = 30 + int(((entropy - 40) / 20) * 20)
        return "Fair", score
    elif entropy < 80:
        score = 50 + int(((entropy - 60) / 20) * 25)
        return "Strong", score
    else:
        # Cap at 100; very long/complex passwords stay at max
        score = min(100, 75 + int(((entropy - 80) / 40) * 25))
        return "Very Strong", score


def generate_password(options: PasswordOptions) -> PasswordResult:
    """
    Generate a cryptographically secure password.

    Guarantees at least one character from each selected category
    to ensure policy compliance, then fills the remainder randomly
    and shuffles with Fisher-Yates via `secrets.SystemRandom`.

    Args:
        options: A :class:`PasswordOptions` instance describing constraints.

    Returns:
        A :class:`PasswordResult` with the password and strength metrics.

    Raises:
        ValueError: If no character category is selected or length < 4.
    """
    if options.length < 4:
        raise ValueError("Password length must be at least 4 characters.")

    pool = build_pool(options)

    # Guarantee one character from each chosen category
    mandatory: list[str] = []
    if options.use_upper:
        chars = [c for c in UPPERCASE if c not in _AMBIGUOUS or not options.exclude_ambiguous]
        if chars:
            mandatory.append(secrets.choice(chars))
    if options.use_lower:
        chars = [c for c in LOWERCASE if c not in _AMBIGUOUS or not options.exclude_ambiguous]
        if chars:
            mandatory.append(secrets.choice(chars))
    if options.use_digits:
        chars = [c for c in DIGITS if c not in _AMBIGUOUS or not options.exclude_ambiguous]
        if chars:
            mandatory.append(secrets.choice(chars))
    if options.use_special:
        mandatory.append(secrets.choice(SPECIAL))

    # Trim mandatory list if it exceeds requested length
    mandatory = mandatory[: options.length]

    # Fill remaining slots from the full pool
    remaining_length = options.length - len(mandatory)
    pool_list = list(pool)
    remaining = [secrets.choice(pool_list) for _ in range(remaining_length)]

    # Combine and shuffle using secrets-backed SystemRandom
    password_chars = mandatory + remaining
    rng = secrets.SystemRandom()
    rng.shuffle(password_chars)

    password = "".join(password_chars)

    # Compute strength metrics
    entropy     = calculate_entropy(len(pool), options.length)
    label, score = _entropy_to_strength(entropy)

    return PasswordResult(
        password       = password,
        entropy_bits   = round(entropy, 2),
        strength_label = label,
        strength_score = score,
        pool_size      = len(pool),
    )
