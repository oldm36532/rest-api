import httpx
limits=httpx.Limits(max_keepalive_connections=5,keepalive_expiry=4.0)
transport = httpx.HTTPTransport(local_address="0.0.0.0")
with httpx.Client(transport=transport,base_url="http://127.0.0.1:8000",limits=limits) as c:
    c.post("/register", json={"email": "ada@example.com", "password": "secret",
                              "full_name": "Ada Lovelace"})
    token = c.post("/token", data={"username": "ada@example.com",
                                   "password": "secret"}).json()["access_token"]
    auth = {"Authorization": f"Bearer {token}"}

    order = c.post("/orders", json={"product_id": 2, "quantity": 2}, headers=auth).json()
    print(c.get("/orders", headers=auth).json())
    print("ОТВЕТ СЕРВЕРА:",order)
    print(c.get(f"/orders/{order['id']}", headers=auth).json())
