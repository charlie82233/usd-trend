import pytest

from agent import check_sql


def test_allows_select():
    assert check_sql("SELECT rate FROM usd_twd;") == "SELECT rate FROM usd_twd"


@pytest.mark.parametrize(
    "sql",
    [
        "DELETE FROM usd_twd",
        "DROP TABLE usd_twd",
        "SELECT 1; DROP TABLE usd_twd",
    ],
)
def test_rejects_dangerous_sql(sql):
    with pytest.raises(ValueError):
        check_sql(sql)
