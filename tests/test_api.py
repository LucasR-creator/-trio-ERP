import os
import tempfile

import pytest
from fastapi.testclient import TestClient

_db = tempfile.NamedTemporaryFile(suffix='.sqlite', delete=False)
_db.close()
os.environ['DATABASE_URL'] = 'sqlite:///' + _db.name
import main

@pytest.fixture(autouse=True)
def reset_db():
    main.Base.metadata.drop_all(main.engine)
    main.Base.metadata.create_all(main.engine)
    main._login_attempts.clear()
    yield

@pytest.fixture
def client():
    with TestClient(main.app, headers={'X-Atrio-Request':'1'}) as c:
        yield c

def register(client):
    r=client.post('/api/auth/register',json={'company':'Empresa Teste','name':'Lucas','email':'lucas@example.com','password':'senha-segura-123'})
    assert r.status_code == 200, r.text
    return client.get('/api/me').json()['branches'][0]['id']

def test_login_and_limit(client):
    register(client)
    client.post('/api/auth/logout')
    for _ in range(5):
        assert client.post('/api/auth/login',json={'email':'lucas@example.com','password':'errada'}).status_code == 401
    limited=client.post('/api/auth/login',json={'email':'lucas@example.com','password':'senha-segura-123'})
    assert limited.status_code == 429
    assert int(limited.headers['retry-after']) > 0
    main._login_attempts.clear()
    assert client.post('/api/auth/login',json={'email':'lucas@example.com','password':'senha-segura-123'}).status_code == 200
    assert client.get('/api/me').status_code == 200

def test_stock_and_sale_flow(client):
    branch=register(client)
    response=client.post('/api/products',json={'name':'Produto teste','sku':'TESTE','price':'12.50','cost':'5','branch_id':branch,'initial_quantity':5})
    assert response.status_code == 200, response.text
    product=response.json()['id']
    assert client.post('/api/stock',json={'product_id':product,'branch_id':branch,'delta':-6}).status_code == 409
    assert client.post('/api/stock',json={'product_id':product,'branch_id':branch,'delta':2}).json()['quantity'] == 7
    response=client.post('/api/sales',json={'branch_id':branch,'payment':'Pix','items':[{'product_id':product,'quantity':3}]})
    assert response.status_code == 200, response.text
    assert response.json()['total'] == 37.5
    assert client.get('/api/products').json()[0]['quantity'] == 4
    assert client.get('/api/finance').json()[0]['amount'] == 37.5
    assert client.post('/api/sales',json={'branch_id':branch,'payment':'Pix','items':[{'product_id':product,'quantity':5}]}).status_code == 409
    assert client.get('/api/products').json()[0]['quantity'] == 4

def test_invalid_inputs_return_422(client):
    branch=register(client)
    assert client.post('/api/products',json={'name':'Produto','sku':'P','minimum':'invalido'}).status_code == 422
    assert client.post('/api/stock',json={'product_id':'abc','branch_id':branch,'delta':1}).status_code == 422
    assert client.post('/api/sales',json={'branch_id':branch,'payment':'Pix','items':[{'product_id':1,'quantity':'erro'}]}).status_code == 422
    assert client.post('/api/finance',json={'direction':'entrada','amount':'erro','description':'Teste','branch_id':branch}).status_code == 422

def test_static_pages_available(client):
    for path in ('/','/entrar','/cadastrar','/painel','/privacidade','/assets/style.css'):
        assert client.get(path).status_code == 200
