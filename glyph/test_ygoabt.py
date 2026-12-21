import os
import random
import tempfile

import pytest

import ygoabt as y


def test_digits_of():
    assert y.digits_of(0) == [0]
    assert y.digits_of(7) == [7]
    assert y.digits_of(2026) == [6, 2, 0, 2]
    assert y.digits_of(10_123_456_789) == [9, 8, 7, 6, 5, 4, 3, 2, 1, 0, 1]
    with pytest.raises(ValueError):
        y.digits_of(-1)


def test_angle_is_36_degrees_per_digit():
    assert y.angle_of(0) == -90.0
    assert y.angle_of(1) == -54.0
    assert y.angle_of(9) == 234.0
    for d in range(10):
        assert (y.angle_of(d) + 90) % 360 == 36 * d


def test_ten_rings_always_present():
    sp = y.spec(0)
    assert len(sp.rings()) == 10
    assert all(m.digit == 0 for m in sp.rings())
    assert sp.rays() == []


def test_ring_order_matches_radius():
    sp = y.spec(123)
    radii = [m.outer for m in sp.rings()]
    assert radii == sorted(radii)
    assert [m.order for m in sp.rings()] == list(range(10))


def test_rays_start_after_100_cells():
    sp = y.spec(10**10)
    assert [m.order for m in sp.rays()] == [10]
    assert sp.rays()[0].digit == 1
    sp = y.spec(10**15 + 1)
    assert [m.order for m in sp.rays()] == [10, 11, 12, 13, 14, 15]
    assert sp.rays()[-1].digit == 1
    lengths = [m.outer - m.inner for m in sp.rays()]
    assert lengths == sorted(lengths)


@pytest.mark.parametrize("n", [0, 1, 9, 10, 42, 99, 100, 2026,
                               10**10 - 1, 10**10, 10**15 + 1, 10**30 + 7])
def test_roundtrip(n):
    sp = y.spec(n)
    assert y.to_number(sp) == n
    assert y.parse_text(y.spec_text(sp)).number == n
    assert y.to_number(y.parse_text(y.spec_text(sp))) == n


def test_random_roundtrip():
    rnd = random.Random(7)
    for _ in range(300):
        n = rnd.randrange(0, 10**24)
        assert y.to_number(y.spec(n)) == n


def test_injective_on_samples():
    nums = sorted(set(range(1000)) | {10**k for k in range(20)})
    seen = {}
    for n in nums:
        key = tuple((m.order, m.digit) for m in y.spec(n).marks)
        assert key not in seen, f"{n} collides with {seen.get(key)}"
        seen[key] = n


def test_style_changes_per_level():
    sp = y.spec(10**9)
    rings = sp.rings()
    assert len({m.color for m in rings}) == 10
    assert len({m.dash for m in rings}) == 10
    assert [m.ticks for m in rings] == list(range(1, 11))


def test_poster_renders():
    import poster
    img = poster.build()
    assert img.size == (poster.W, poster.H)
    assert len(img.getcolors(maxcolors=200000)) > 1000


def test_render_files():
    sp = y.spec(2026)
    with tempfile.TemporaryDirectory() as tmp:
        svg = y.render_svg(sp, os.path.join(tmp, "a.svg"))
        png = y.render_png(sp, os.path.join(tmp, "a.png"))
        assert os.path.getsize(svg) > 1000
        assert os.path.getsize(png) > 5000
        with open(svg) as f:
            assert "<svg" in f.read()
        y.render_legend(tmp)
        y.render_scheme(tmp)
        for name in ("ygoabt_legend.svg", "ygoabt_legend.png",
                     "ygoabt_scheme.svg", "ygoabt_scheme.png"):
            assert os.path.getsize(os.path.join(tmp, name)) > 1000
