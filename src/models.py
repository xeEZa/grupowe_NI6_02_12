from pydantic import BaseModel, model_validator
from typing import Dict, List

import json


class Parameters(BaseModel):
    apartments_json_path: str = 'data/apartments.json'
    tenants_json_path: str = 'data/tenants.json'
    blacklist_json_path: str = 'data/blacklist.json'
    transfers_json_path: str = 'data/transfers.json'
    bills_json_path: str = 'data/bills.json'


class Room(BaseModel):
    name: str
    area_m2: float


class Apartment(BaseModel):
    key: str
    name: str
    location: str
    area_m2: float
    rooms: Dict[str, Room]

    @staticmethod
    def from_json_file(file_path: str) -> Dict[str, 'Apartment']:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
        assert isinstance(data, dict), "Expected a dictionary of apartments"
        return {key: Apartment(**apartment) for key, apartment in data.items()}


class Tenant(BaseModel):
    name: str
    apartment: str
    room: str
    rent_pln: float
    deposit_pln: float
    date_agreement_from: str
    date_agreement_to: str

    @staticmethod
    def from_json_file(file_path: str) -> Dict[str, 'Tenant']:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
        assert isinstance(data, dict), "Expected a dictionary of tenants"
        return {key: Tenant(**tenant) for key, tenant in data.items()}


class BlacklistedTenant(BaseModel):
    name: str
    reason: str

    @model_validator(mode='before')
    @classmethod
    def combine_first_and_last_name(cls, data):
        if isinstance(data, dict) and 'name' not in data:
            first_name = data.get('first_name')
            last_name = data.get('last_name')
            if first_name is not None and last_name is not None:
                data = {
                    **data,
                    'name': f"{first_name.strip()} {last_name.strip()}".strip(),
                }
        return data

    @staticmethod
    def from_json_file(file_path: str) -> List['BlacklistedTenant']:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
        assert isinstance(data, list), "Expected a list of blacklisted tenants"
        return [BlacklistedTenant(**tenant) for tenant in data]


class Transfer(BaseModel):
    amount_pln: float
    date: str
    settlement_year: int | None
    settlement_month: int | None
    tenant: str
    type: str | None = None

    @staticmethod
    def from_json_file(file_path: str) -> List['Transfer']:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
        assert isinstance(data, list), "Expected a list of transfers"
        return [Transfer(**transfer) for transfer in data]


class Bill(BaseModel):
    amount_pln: float
    date_due: str
    apartment: str
    settlement_year: int
    settlement_month: int
    type: str

    @staticmethod
    def from_json_file(file_path: str) -> List['Bill']:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
        assert isinstance(data, list), "Expected a list of bills"
        return [Bill(**bill) for bill in data]


class ApartmentSettlement(BaseModel):
    key: str
    apartment: str
    month: int
    year: int
    total_due_pln: float
    total_transfers_pln: float = 0.0
    balance_pln: float = 0.0


class TenantSettlement(BaseModel):
    tenant: str
    apartment_settlement: str
    month: int
    year: int
    total_due_pln: float
    total_transfers_pln: float = 0.0
    balance_pln: float = 0.0
