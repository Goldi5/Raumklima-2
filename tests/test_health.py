

def test_trv_offline_erst_nach_2_stunden() -> None:
    from custom_components.raumklima.health import check_trv_offline

    assert check_trv_offline({}) is None
    assert check_trv_offline({"Gästezimmer": 1.5}) is None, "kurz weg: noch keine Nachricht"
    issue = check_trv_offline({"Gästezimmer": 3.2, "Fenster": 2.5})
    assert issue is not None and issue.code == "trv_offline"
    assert "3" in issue.title and "Gästezimmer" in issue.message and "1" in issue.message
