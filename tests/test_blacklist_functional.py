import json
import pytest
from pydantic import ValidationError

from src.manager import Manager
from src.models import BlacklistedTenant, Parameters


def _create_empty_base_files(tmp_path):
    apartments_file = tmp_path / "apartments.json"
    tenants_file = tmp_path / "tenants.json"
    bills_file = tmp_path / "bills.json"
    transfers_file = tmp_path / "transfers.json"

    apartments_file.write_text(json.dumps({}), encoding="utf-8")
    tenants_file.write_text(json.dumps({}), encoding="utf-8")
    bills_file.write_text(json.dumps([]), encoding="utf-8")
    transfers_file.write_text(json.dumps([]), encoding="utf-8")

    return apartments_file, tenants_file, bills_file, transfers_file


def test_blacklisted_tenant_model_validation():
    entry = BlacklistedTenant(name="Marek Nieuczciwy", reason="Zaległości w czynszu")
    assert entry.name == "Marek Nieuczciwy"
    assert entry.reason == "Zaległości w czynszu"

    with pytest.raises(ValidationError):
        BlacklistedTenant(name="Marek Nieuczciwy")

    with pytest.raises(ValidationError):
        BlacklistedTenant(reason="Brak powodu")


def test_default_blacklist_file_is_loaded():
    """Manager powinien domyślnie wczytywać czarną listę z pliku 'data/blacklist.json'."""
    params = Parameters()
    assert params.blacklist_json_path == "data/blacklist.json"

    manager = Manager(params)
    assert isinstance(manager.blacklist, list)
    assert len(manager.blacklist) > 0
    for entry in manager.blacklist:
        assert isinstance(entry, BlacklistedTenant)
        assert isinstance(entry.name, str) and len(entry.name.strip()) > 0
        assert isinstance(entry.reason, str) and len(entry.reason.strip()) > 0


def test_is_tenant_blacklisted(tmp_path):
    """Metoda is_tenant_blacklisted(name) sprawdza, czy najemca znajduje się na czarnej liście."""
    apartments_file, tenants_file, bills_file, transfers_file = _create_empty_base_files(tmp_path)
    blacklist_file = tmp_path / "blacklist.json"
    blacklist_file.write_text(
        json.dumps([
            {"name": "Janusz Dłużnik", "reason": "Brak płatności przez 3 miesiące"},
            {"name": "Anna Problemowa", "reason": "Zniszczenie wyposażenia mieszkania"},
        ]),
        encoding="utf-8",
    )

    params = Parameters(
        apartments_json_path=str(apartments_file),
        tenants_json_path=str(tenants_file),
        bills_json_path=str(bills_file),
        transfers_json_path=str(transfers_file),
        blacklist_json_path=str(blacklist_file),
    )
    manager = Manager(params)

    assert manager.is_tenant_blacklisted("Janusz Dłużnik") is True
    assert manager.is_tenant_blacklisted("Anna Problemowa") is True
    assert manager.is_tenant_blacklisted("janusz dłużnik") is True
    assert manager.is_tenant_blacklisted("Jan Nowak") is False


def test_is_tenant_blacklisted_when_list_is_empty(tmp_path):
    """Dla pustej czarnej listy metoda powinna zwracać False."""
    apartments_file, tenants_file, bills_file, transfers_file = _create_empty_base_files(tmp_path)
    blacklist_file = tmp_path / "blacklist.json"
    blacklist_file.write_text(json.dumps([]), encoding="utf-8")

    params = Parameters(
        apartments_json_path=str(apartments_file),
        tenants_json_path=str(tenants_file),
        bills_json_path=str(bills_file),
        transfers_json_path=str(transfers_file),
        blacklist_json_path=str(blacklist_file),
    )
    manager = Manager(params)

    assert manager.blacklist == []
    assert manager.is_tenant_blacklisted("Jan Nowak") is False