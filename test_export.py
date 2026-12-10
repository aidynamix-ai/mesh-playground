import export

assert callable(export.export_csv)


def test_header_key_order_and_bare_values():
    assert export.export_csv([{"a": "1", "b": "x"}]) == "a,b\n1,x"


def test_header_row_equals_first_row_keys_insertion_order():
    row = {"z": 1, "m": 2, "a": 3}
    out = export.export_csv([row])
    header = out.split("\n", 1)[0]
    assert header == ",".join(row.keys())
    assert out == "z,m,a\n1,2,3"


def test_empty_input():
    assert export.export_csv([]) == ""


def test_value_with_comma_is_quoted():
    assert export.export_csv([{"a": "1", "b": "x,y"}]) == 'a,b\n1,"x,y"'


def test_value_with_double_quotes_is_doubled():
    assert export.export_csv([{"a": 'he said "hi"', "b": "plain"}]) == 'a,b\n"he said ""hi""",plain'


def test_value_with_newline_is_quoted():
    assert export.export_csv([{"a": "line1\nline2", "b": 2}]) == 'a,b\n"line1\nline2",2'


def test_value_with_crlf_is_quoted():
    assert export.export_csv([{"a": "top\r\nbottom", "b": "c"}]) == 'a,b\n"top\r\nbottom",c'


def test_value_with_carriage_return_is_quoted():
    assert export.export_csv([{"a": "a\rb", "b": "c"}]) == 'a,b\n"a\rb",c'


def test_multiple_rows_in_list_order():
    rows = [
        {"a": "1", "b": "x"},
        {"a": "2", "b": "y"},
        {"a": "3", "b": "z"},
    ]
    assert export.export_csv(rows) == "a,b\n1,x\n2,y\n3,z"


def test_non_string_scalars_render_via_str():
    row = {"i": 42, "f": 3.14, "n": None, "t": True}
    assert export.export_csv([row]) == "i,f,n,t\n42,3.14,None,True"


def test_no_trailing_newline():
    out = export.export_csv([{"a": "1"}])
    assert out == "a\n1"
    assert not out.endswith("\n")


def test_header_keys_use_same_quoting_rule():
    assert export.export_csv([{"a,b": "1"}]) == '"a,b"\n1'


def test_normalize_name_no_surrounding_whitespace():
    assert export.normalize_name("name") == "name"


def test_normalize_name_single_character_surrounding():
    assert export.normalize_name(" a") == "a"
    assert export.normalize_name("a ") == "a"
    assert export.normalize_name("\ta") == "a"
    assert export.normalize_name("a\n") == "a"


def test_normalize_name_multiple_surrounding_whitespace():
    assert export.normalize_name("  a b  ") == "a b"
    assert export.normalize_name("\r\n\n x\r\n\n") == "x"


def test_normalize_name_tab_newline_mix():
    assert export.normalize_name("\t x\n") == "x"


def test_normalize_name_empty_string():
    assert export.normalize_name("") == ""


def test_normalize_name_whitespace_only():
    assert export.normalize_name("   \t  ") == ""


def test_normalize_name_is_public_module_level_function():
    import inspect

    fn = export.normalize_name
    assert not fn.__name__.startswith("_")
    assert inspect.isfunction(fn)
    assert fn.__module__ == "export"


def test_existing_helpers_are_byte_for_byte_unchanged():
    import inspect

    expected = {
        "_needs_quoting": (
            "def _needs_quoting(text):\n"
            "    for ch in text:\n"
            '        if ch in ",\\\"\\r\\n":\n'
            "            return True\n"
            "    return False\n"
        ),
        "_format_field": (
            "def _format_field(value):\n"
            "    text = value if isinstance(value, str) else str(value)\n"
            "    if _needs_quoting(text):\n"
            "        return '\"' + text.replace('\"', '\"\"') + '\"'\n"
            "    return text\n"
        ),
        "export_csv": (
            "def export_csv(rows):\n"
            "    if not rows:\n"
            '        return ""\n'
            "    keys = list(rows[0].keys())\n"
            '    lines = [",".join(_format_field(k) for k in keys)]\n'
            "    for row in rows:\n"
            '        lines.append(",".join(_format_field(row[k]) for k in keys))\n'
            '    return "\\n".join(lines)\n'
        ),
    }
    for name, source in expected.items():
        assert inspect.getsource(getattr(export, name)) == source


for _test in (
    test_header_key_order_and_bare_values,
    test_header_row_equals_first_row_keys_insertion_order,
    test_empty_input,
    test_value_with_comma_is_quoted,
    test_value_with_double_quotes_is_doubled,
    test_value_with_newline_is_quoted,
    test_value_with_crlf_is_quoted,
    test_value_with_carriage_return_is_quoted,
    test_multiple_rows_in_list_order,
    test_non_string_scalars_render_via_str,
    test_no_trailing_newline,
    test_header_keys_use_same_quoting_rule,
    test_normalize_name_no_surrounding_whitespace,
    test_normalize_name_single_character_surrounding,
    test_normalize_name_multiple_surrounding_whitespace,
    test_normalize_name_tab_newline_mix,
    test_normalize_name_empty_string,
    test_normalize_name_whitespace_only,
    test_normalize_name_is_public_module_level_function,
    test_existing_helpers_are_byte_for_byte_unchanged,
):
    _test()
