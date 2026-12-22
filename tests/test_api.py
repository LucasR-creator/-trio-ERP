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

def test_company_data_is_isolated_and_foreign_resources_rejected(client):
    first_branch = register(client)
    product = client.post('/api/products', json={'name':'Produto privado','sku':'PRIVADO','branch_id':first_branch,'initial_quantity':4,'price':10}).json()['id']
    client.post('/api/auth/logout')
    other = client.post('/api/auth/register', json={'company':'Outra Empresa','name':'Outra Pessoa','email':'outra@example.com','password':'outra-senha-segura'})
    assert other.status_code == 200
    second_branch = client.get('/api/me').json()['branches'][0]['id']
    assert client.get('/api/products').json() == []
    assert client.put(f'/api/products/{product}',json={'price':1}).status_code == 404
    assert client.post('/api/stock',json={'product_id':product,'branch_id':second_branch,'delta':1}).status_code == 404
    assert client.post('/api/sales',json={'branch_id':first_branch,'payment':'Pix','items':[{'product_id':product,'quantity':1}]}).status_code == 404
    assert client.get('/api/sales').json() == []


def test_failed_multi_item_sale_does_not_change_stock_or_finances(client):
    branch = register(client)
    a = client.post('/api/products',json={'name':'Produto A','sku':'A','branch_id':branch,'initial_quantity':3,'price':10}).json()['id']
    b = client.post('/api/products',json={'name':'Produto B','sku':'B','branch_id':branch,'initial_quantity':1,'price':5}).json()['id']
    response = client.post('/api/sales',json={'branch_id':branch,'payment':'Pix','items':[{'product_id':a,'quantity':1},{'product_id':b,'quantity':2}]})
    assert response.status_code == 409
    quantities = {p['id']:p['quantity'] for p in client.get('/api/products').json()}
    assert quantities == {a:3,b:1}
    assert client.get('/api/sales').json() == []
    assert client.get('/api/finance').json() == []


def test_mutations_require_security_header(client):
    register(client)
    with TestClient(main.app) as untrusted:
        response = untrusted.post('/api/auth/login',json={'email':'lucas@example.com','password':'senha-segura-123'})
        assert response.status_code == 403
