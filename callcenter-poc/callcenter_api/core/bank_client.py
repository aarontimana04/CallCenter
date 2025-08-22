import json, os
from datetime import datetime, timedelta, timezone
import requests
from django.conf import settings

BASE = settings.BANK_API_URL
MOCK = settings.MOCK_BANK
STORE = os.path.join(os.path.dirname(__file__), 'mock_bank_storage.json')

def _load_store():
    if not os.path.exists(STORE):
        with open(STORE, 'w', encoding='utf-8') as f:
            json.dump({'clients': [], 'payments': []}, f)
    with open(STORE, 'r', encoding='utf-8') as f:
        return json.load(f)

def _save_store(data):
    with open(STORE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def list_debtors():
    if MOCK:
        data = _load_store()
        return [c for c in data['clients'] if c.get('condition') == 'DEBTOR']
    r = requests.get(f"{BASE}/clients/", params={'condition':'DEBTOR'}, timeout=5)
    r.raise_for_status(); return r.json()

def set_condition(client_id:int, condition:str, comments:str=''):
    if MOCK:
        data = _load_store()
        for c in data['clients']:
            if c['id'] == client_id:
                c['condition'] = condition
                if comments: c['comments'] = comments
                _save_store(data); return c
        raise RuntimeError('client not found in mock store')
    r = requests.patch(f"{BASE}/clients/{client_id}/set_condition/", json={'condition':condition, 'comments':comments}, timeout=5)
    r.raise_for_status(); return r.json()

def get_status(client_id:int):
    if MOCK:
        data = _load_store()
        client = next((c for c in data['clients'] if c['id']==client_id), None)
        if not client: raise RuntimeError('client not found')
        # pago reciente: 7 días
        last = None
        for p in sorted([p for p in data['payments'] if p['client']==client_id], key=lambda x: x['created_at'], reverse=True):
            last = p; break
        has_recent = False; last_amount=None; last_at=None
        if last:
            last_at = datetime.fromisoformat(last['created_at'])
            has_recent = last_at >= datetime.now(timezone.utc) - timedelta(days=7)
            last_amount = last['amount']
        return {
            'condition': client['condition'],
            'has_recent_payment': has_recent,
            'last_payment_amount': last_amount,
            'last_payment_at': last_at.isoformat() if last_at else None,
        }
    r = requests.get(f"{BASE}/clients/{client_id}/status/", timeout=5)
    r.raise_for_status(); return r.json()

def get_client_by_dni(dni:str):
    if MOCK:
        data = _load_store()
        return next((c for c in data['clients'] if c['dni']==dni), None)
    r = requests.get(f"{BASE}/clients/", params={'dni':dni}, timeout=5)
    r.raise_for_status(); data=r.json()
    return data[0] if data else None
