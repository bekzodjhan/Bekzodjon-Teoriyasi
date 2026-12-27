"""Bekzodjon kodegi uchun testlar.

Asosiy talab: har bir amal yo'qotishsiz (lossless) bo'lishi shart.
"""
import math
import random

import pytest

from bcodec import (
    MAX_U64,
    bits_needed,
    decode,
    decode_bits,
    decode_bits_fixed,
    decode_delta,
    decode_dict,
    encode,
    encode_bits,
    encode_bits_fixed,
    encode_delta,
    encode_dict,
    entropy_bits,
    floor_bits,
    from_cell,
    from_symbol,
    window_bits,
    window_cell,
    window_from_cell,
    window_pack,
    windows_per_cell,
    pack,
    to_cell,
    to_symbol,
    unpack,
    varint,
    read_varint,
)

LIMIT = 10**13  # 13 xonaning yuqori chegarasi: 0 .. 9 999 999 999 999


def test_pack_unpack_simple():
    values = [1, 2, 3, 4, 5]
    x = pack(values, 10)
    assert x == 12345
    assert unpack(x, 5, 10) == values


def test_pack_rejects_out_of_range():
    with pytest.raises(ValueError):
        pack([1, 10], 10)
    with pytest.raises(ValueError):
        pack([-1], 10)


def test_pack_empty():
    assert pack([], 10) == 0
    assert unpack(0, 0, 10) == []


@pytest.mark.parametrize("seed", range(20))
def test_encode_decode_random_13_digits(seed):
    rnd = random.Random(seed)
    values = [rnd.randrange(LIMIT + 1) for _ in range(50)]
    assert decode(encode(values)) == values


def test_encode_decode_boundaries():
    for values in ([0], [LIMIT], [0, LIMIT, 0, LIMIT], [LIMIT] * 10):
        assert decode(encode(values)) == values


def test_encode_base_is_max_plus_one():
    blob = encode([5, 7])
    count, pos = read_varint(blob, 0)
    base, _ = read_varint(blob, pos)
    assert (count, base) == (2, 8)


def test_varint_roundtrip():
    for n in (0, 1, 127, 128, 255, 300, 10**6, 10**13, 2**63):
        blob = varint(n)
        value, pos = read_varint(blob, 0)
        assert value == n and pos == len(blob)


def test_cell_holds_13_digits():
    for n in (0, 1, LIMIT, LIMIT + 1, MAX_U64):
        cell = to_cell(n)
        assert len(cell) == 8
        assert from_cell(cell) == n


def test_cell_rejects_overflow():
    with pytest.raises(ValueError):
        to_cell(MAX_U64 + 1)
    with pytest.raises(ValueError):
        to_cell(-1)


def test_symbol_is_shortest_for_13_digits():
    token = to_symbol(LIMIT)
    assert len(token) == 8  # 62^7 = 3.5e12 < 1e13
    assert from_symbol(token) == LIMIT


def test_symbol_base94_is_seven_chars():
    alphabet = "".join(chr(c) for c in range(33, 127))  # 94 ta bosma belgi
    token = to_symbol(LIMIT, alphabet)
    assert len(token) == 7  # 94^7 = 6.4e13 >= 1e13 -> 13 xona o'rniga 7
    assert from_symbol(token, alphabet) == LIMIT


def test_symbol_roundtrip():
    rnd = random.Random(1)
    for _ in range(200):
        n = rnd.randrange(10**18)
        assert from_symbol(to_symbol(n)) == n


def test_delta_roundtrip_sorted():
    values = list(range(1_000_000, 1_000_000 + 1000))
    assert decode_delta(encode_delta(values)) == values


def test_delta_roundtrip_unsorted():
    rnd = random.Random(2)
    values = [rnd.randrange(10**13) for _ in range(300)]
    assert decode_delta(encode_delta(values)) == values


def test_delta_is_small_for_sequential():
    values = list(range(10**6, 10**6 + 1000))
    assert len(encode_delta(values)) <= 2 * len(values)


def test_dict_roundtrip():
    values = [7, 7, 9, 7, 11, 9, 7] * 10
    assert decode_dict(encode_dict(values)) == values


def test_dict_beats_text_for_repeats():
    values = [123456789012] * 1000 + [987654321098] * 1000
    text = sum(len(str(v)) + 1 for v in values)
    assert len(encode_dict(values)) < text / 10


def test_big_numbers_beyond_64_bits():
    values = [10**30 + 7, 10**30 + 9, 10**40]
    assert decode(encode(values)) == values


def test_bits_needed_matches_cell():
    assert bits_needed(1, LIMIT + 1) == 44
    assert math.ceil(bits_needed(1, LIMIT + 1) / 8) == 6


def test_entropy_and_floor():
    values = [1, 1, 2, 2]
    assert entropy_bits(values) == pytest.approx(4.0)
    assert floor_bits(4, 2) == pytest.approx(4.0)


def test_bits_roundtrip_13_digits():
    rnd = random.Random(3)
    values = [rnd.randrange(LIMIT + 1) for _ in range(500)]
    assert decode_bits(encode_bits(values)) == values


def test_bits_is_close_to_floor_for_14_digits():
    rnd = random.Random(4)
    values = [rnd.randrange(LIMIT + 1) for _ in range(2000)]
    blob = encode_bits(values)
    per_value = len(blob) / len(values)
    assert 5.5 <= per_value <= 6.0  # 44 bit = 5.5 bayt, matnda 14 bayt


def test_bits_fixed_no_header():
    values = [1234567890123, 1, 0, 10**13 - 1]
    blob = encode_bits_fixed(values, 44)
    assert len(blob) == 22  # 4 * 44 bit = 22 bayt, sarlavhasiz
    assert decode_bits_fixed(blob, len(values), 44) == values


def test_bits_fixed_rejects_overflow():
    with pytest.raises(ValueError):
        encode_bits_fixed([1 << 44], 44)


def test_bits_small_alphabet():
    values = [0, 1, 1, 0, 1, 1, 1, 0] * 10
    assert decode_bits(encode_bits(values)) == values


def test_window_13_digits_in_one_cell():
    lo, hi = 100_000_000_000, 1_999_999_999_999
    assert window_bits(lo, hi) == 41
    for n in (lo, 1_000_000_000_000, hi):
        cell = window_cell(n, lo, hi)
        assert len(cell) == 8
        assert window_from_cell(cell, lo) == n


def test_window_rejects_outside():
    with pytest.raises(ValueError):
        window_pack(99_999_999_999, 100_000_000_000, 1_999_999_999_999)


def test_windows_per_cell_is_positive():
    assert windows_per_cell(100_000_000_000, 1_999_999_999_999) > 1_000_000


def test_model_roundtrip_random():
    import random as _r
    import model
    rnd = _r.Random(7)
    symbols = [rnd.randrange(256) for _ in range(2000)]
    blob = model.encode(symbols, model.AdaptiveModel())
    back = model.decode(blob, model.AdaptiveModel(), len(symbols))
    assert back == symbols


def test_model_close_to_entropy_on_skewed():
    import model
    symbols = [0] * 45_000 + [1] * 5_000
    blob = model.encode(symbols, model.AdaptiveModel(size=2))
    entropy_bytes = model.entropy(symbols)
    assert len(blob) <= entropy_bytes * 1.05 + 8


def test_symbolic_roundtrip():
    import symbolic
    values = [10**15 + i for i in range(1000)]
    table = symbolic.AnchorTable.learn(values, k=8)
    blob = table.encode(values)
    assert table.decode(blob) == values


def test_symbolic_render():
    import symbolic
    table = symbolic.AnchorTable([10**15])
    assert table.render(10**15) == "A"
    assert table.render(10**15 + 5) == "A+5"
    assert table.render(10**15 - 5) == "A-5"


def test_symbolic_beats_text_on_clusters():
    import symbolic
    values = [10**15 + (i % 100) for i in range(5000)]
    table = symbolic.AnchorTable.learn(values, k=16)
    blob = table.encode(values)
    text = sum(len(str(v)) for v in values)
    assert len(blob) < text / 5


def test_notation_write_parse():
    import notation
    nt = notation.Notation([10**15, 10**15 + 500])
    for n in (10**15, 10**15 + 1, 10**15 + 500, 10**15 + 497):
        expr = nt.write(n)
        assert nt.parse(expr) == n


def test_notation_roundtrip():
    import notation
    values = [10**15 + i for i in range(2000)]
    nt = notation.Notation.learn(values, k=8)
    assert nt.decode(nt.encode(values)) == values


def test_notation_composite_form():
    import notation
    nt = notation.Notation([10**18])
    assert nt.parse("A*1000+7") == 10**21 + 7


def test_cp_ids_roundtrip():
    import cp_ids
    for body in ("FAFEGSXN", "00000000", "ZZZZZZZZ", "7Z3K9M2Q"):
        order_id = f"ORD_{body}"
        assert cp_ids.unpack_id(cp_ids.pack_id(order_id)) == order_id


def test_fastbits_matches_python():
    import fastbits
    values = [1234567890123, 0, 10**13 - 1] * 100
    blob = fastbits.encode(values, 44)
    assert blob == encode_bits_fixed(values, 44)
    assert fastbits.decode(blob, len(values), 44) == values


def test_empty_inputs():
    assert decode(encode([])) == []
    assert decode_delta(encode_delta([])) == []
    assert decode_dict(encode_dict([])) == []
