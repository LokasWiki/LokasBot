from tasks.statistics.range_blocks import IPRangeCalculator, parse_range_bound


def test_ipv4_bounds():
    calc = IPRangeCalculator("1.2.3.0/24", "01020300", "010203FF")
    assert calc.get_ip_range() == 256


def test_ipv6_bounds_with_prefix_do_not_raise():
    calc = IPRangeCalculator(
        "v6-2001:0DB8::/32",
        "v6-20010DB8000000000000000000000000",
        "v6-20010DB8FFFFFFFFFFFFFFFFFFFFFFFF",
    )
    assert calc.get_ip_range() == 2 ** 96


def test_parse_range_bound_accepts_bytes_and_str():
    assert parse_range_bound("v6-00000000000000000000000000000010") == 16
    assert parse_range_bound(b"v6-00000000000000000000000000000010") == 16
    assert parse_range_bound("10") == 16
