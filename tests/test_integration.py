
import pandas as pd
import pytest

from src.integration import integrate_tables


def make_table2():
    return pd.DataFrame({
        "region": ["Philippines", "Central Luzon"],
        "illiterate_both_rate": [3.5, 2.0],
        "is_national": [True, False]
    })


def make_table4():
    return pd.DataFrame({
        "region": ["Philippines", "Central Luzon"],
        "basic_both_rate": [96.5, 98.0],
        "functional_both_rate": [70.0, 75.0],
        "is_national": [True, False]
    })


def test_integration_success():
    table2 = make_table2()
    table4 = make_table4()

    result = integrate_tables(table2, table4)

    assert len(result) == 2
    assert "region" in result.columns

    assert "age5plus_illiterate_both_rate" in result.columns
    assert "age10to64_basic_both_rate" in result.columns
    assert "age10to64_functional_both_rate" in result.columns

    assert result.loc[0, "region"] == "Philippines"


def test_integration_preserves_measurement_values():
    result = integrate_tables(
        make_table2(),
        make_table4()
    )

    central_luzon = result[
        result["region"] == "Central Luzon"
    ].iloc[0]

    assert central_luzon[
        "age5plus_illiterate_both_rate"
    ] == 2.0

    assert central_luzon[
        "age10to64_basic_both_rate"
    ] == 98.0


def test_integration_rejects_unmatched_regions():
    table2 = make_table2()

    table4 = pd.DataFrame({
        "region": ["Philippines", "CALABARZON"],
        "basic_both_rate": [96.5, 97.0]
    })

    with pytest.raises(ValueError):
        integrate_tables(table2, table4)


def test_integration_rejects_duplicate_regions():
    table2 = pd.DataFrame({
        "region": ["Central Luzon", " central luzon "],
        "illiterate_both_rate": [2.0, 3.0]
    })

    with pytest.raises(ValueError):
        integrate_tables(
            table2,
            make_table4()
        )


def test_integration_does_not_modify_original_tables():
    table2 = make_table2()
    table4 = make_table4()

    original_table2 = table2.copy(deep=True)
    original_table4 = table4.copy(deep=True)

    integrate_tables(table2, table4)

    pd.testing.assert_frame_equal(table2, original_table2)
    pd.testing.assert_frame_equal(table4, original_table4)
