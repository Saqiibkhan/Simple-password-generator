"""
tests/test_generator.py
-----------------------
Unit tests for the password generation and strength evaluation logic.
Run with:   pytest tests/
"""

import pytest
from core.generator import (
    PasswordOptions,
    build_pool,
    calculate_entropy,
    generate_password,
    UPPERCASE, LOWERCASE, DIGITS, SPECIAL,
)


# ============================================================
# build_pool
# ============================================================

class TestBuildPool:
    def test_all_categories_included(self):
        opts = PasswordOptions(use_upper=True, use_lower=True, use_digits=True, use_special=True)
        pool = build_pool(opts)
        assert any(c in UPPERCASE for c in pool)
        assert any(c in LOWERCASE for c in pool)
        assert any(c in DIGITS    for c in pool)
        assert any(c in SPECIAL   for c in pool)

    def test_only_digits(self):
        opts = PasswordOptions(use_upper=False, use_lower=False, use_digits=True, use_special=False)
        pool = build_pool(opts)
        assert all(c in DIGITS for c in pool)

    def test_no_category_raises(self):
        opts = PasswordOptions(use_upper=False, use_lower=False, use_digits=False, use_special=False)
        with pytest.raises(ValueError, match="At least one"):
            build_pool(opts)

    def test_exclude_ambiguous(self):
        opts = PasswordOptions(exclude_ambiguous=True)
        pool = build_pool(opts)
        for ambig in "0Ol1I":
            assert ambig not in pool

    def test_no_duplicate_chars(self):
        opts = PasswordOptions()
        pool = build_pool(opts)
        assert len(pool) == len(set(pool))


# ============================================================
# calculate_entropy
# ============================================================

class TestCalculateEntropy:
    def test_basic_entropy(self):
        # H = L * log2(N)  →  10 * log2(26) ≈ 47.0
        import math
        result = calculate_entropy(26, 10)
        assert abs(result - (10 * math.log2(26))) < 1e-9

    def test_zero_length(self):
        assert calculate_entropy(26, 0) == 0.0

    def test_pool_size_one(self):
        assert calculate_entropy(1, 20) == 0.0


# ============================================================
# generate_password
# ============================================================

class TestGeneratePassword:
    def test_correct_length(self):
        for length in (4, 8, 12, 16, 32, 64, 128):
            opts = PasswordOptions(length=length)
            result = generate_password(opts)
            assert len(result.password) == length

    def test_contains_mandatory_chars(self):
        """Every generated password must contain ≥1 char from each enabled category."""
        opts = PasswordOptions(
            length=20,
            use_upper=True, use_lower=True,
            use_digits=True, use_special=True,
        )
        for _ in range(20):   # run multiple times to reduce flakiness
            result = generate_password(opts)
            pwd = result.password
            assert any(c in UPPERCASE for c in pwd), "Missing uppercase"
            assert any(c in LOWERCASE for c in pwd), "Missing lowercase"
            assert any(c in DIGITS    for c in pwd), "Missing digit"
            assert any(c in SPECIAL   for c in pwd), "Missing special"

    def test_unique_passwords(self):
        """Two successive calls should (almost certainly) produce different passwords."""
        opts = PasswordOptions(length=24)
        r1 = generate_password(opts)
        r2 = generate_password(opts)
        assert r1.password != r2.password

    def test_length_too_short_raises(self):
        opts = PasswordOptions(length=3)
        with pytest.raises(ValueError, match="at least 4"):
            generate_password(opts)

    def test_no_category_raises(self):
        opts = PasswordOptions(
            use_upper=False, use_lower=False,
            use_digits=False, use_special=False,
        )
        with pytest.raises(ValueError):
            generate_password(opts)

    def test_only_digits_password(self):
        opts = PasswordOptions(
            length=12,
            use_upper=False, use_lower=False,
            use_digits=True, use_special=False,
        )
        result = generate_password(opts)
        assert all(c in DIGITS for c in result.password)

    def test_strength_labels_ordered(self):
        """Longer, more complex passwords should produce higher-strength scores."""
        weak_opts   = PasswordOptions(length=4,  use_upper=False, use_lower=True,  use_digits=False, use_special=False)
        strong_opts = PasswordOptions(length=32, use_upper=True,  use_lower=True,  use_digits=True,  use_special=True)

        weak   = generate_password(weak_opts)
        strong = generate_password(strong_opts)

        assert weak.strength_score < strong.strength_score
        assert weak.entropy_bits   < strong.entropy_bits

    def test_result_fields(self):
        opts   = PasswordOptions(length=16)
        result = generate_password(opts)

        assert isinstance(result.password,       str)
        assert isinstance(result.entropy_bits,   float)
        assert isinstance(result.strength_label, str)
        assert isinstance(result.strength_score, int)
        assert isinstance(result.pool_size,      int)
        assert result.strength_label in ("Weak", "Fair", "Strong", "Very Strong")
        assert 0 <= result.strength_score <= 100
