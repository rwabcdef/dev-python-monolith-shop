"""Generates the Postman collection + environments in this folder.

    python postman/generate_collection.py
"""
import json
from pathlib import Path

out = Path(__file__).resolve().parent
out.mkdir(parents=True, exist_ok=True)

PRE_REQUEST = r"""
// Collection pre-request: keeps {{access_token}} valid for {{username}}.
// Requests in the "Auth" folder set their own token; anonymous requests
// have auth "No Auth" and are unaffected.
const user = pm.environment.get('username');
const expires = Number(pm.environment.get('token_expires_at') || 0);
const sameUser = pm.environment.get('token_user') === user;
if (!user || (sameUser && Date.now() < expires - 30000)) { return; }

pm.sendRequest({
  url: pm.environment.get('keycloakUrl') + '/realms/shop/protocol/openid-connect/token',
  method: 'POST',
  header: { 'Content-Type': 'application/x-www-form-urlencoded' },
  body: {
    mode: 'urlencoded',
    urlencoded: [
      { key: 'grant_type', value: 'password' },
      { key: 'client_id', value: 'shop-frontend' },
      { key: 'username', value: user },
      { key: 'password', value: pm.environment.get('password') },
      { key: 'scope', value: 'openid' }
    ]
  }
}, (err, res) => {
  if (err || res.code !== 200) { console.error('Token request failed', err || res.text()); return; }
  const t = res.json();
  pm.environment.set('access_token', t.access_token);
  pm.environment.set('token_expires_at', Date.now() + t.expires_in * 1000);
  pm.environment.set('token_user', user);
});
""".strip().splitlines()


def token_test(user):
    return [
        "pm.test('token issued', () => pm.response.to.have.status(200));",
        "const t = pm.response.json();",
        "pm.environment.set('access_token', t.access_token);",
        "pm.environment.set('token_expires_at', Date.now() + t.expires_in * 1000);",
        f"pm.environment.set('username', '{user}');",
        f"pm.environment.set('password', '{'admin123' if user == 'admin' else 'customer123'}');",
        f"pm.environment.set('token_user', '{user}');",
    ]


def url(path, query=None):
    raw = "{{baseUrl}}/api" + path
    u = {"raw": raw, "host": ["{{baseUrl}}"], "path": ["api"] + [p for p in path.split("/") if p]}
    if query:
        u["query"] = [{"key": k, "value": v, **({"disabled": True} if d else {})} for k, v, d in query]
        enabled = "&".join(f"{k}={v}" for k, v, d in query if not d)
        if enabled:
            u["raw"] += "?" + enabled
    return u


def req(name, method, path, body=None, tests=None, query=None, anonymous=False, desc=None):
    r = {"method": method, "header": [], "url": url(path, query)}
    if desc:
        r["description"] = desc
    if body is not None:
        r["header"].append({"key": "Content-Type", "value": "application/json"})
        r["body"] = {"mode": "raw", "raw": json.dumps(body, indent=2), "options": {"raw": {"language": "json"}}}
    if anonymous:
        r["auth"] = {"type": "noauth"}
    item = {"name": name, "request": r}
    if tests:
        item["event"] = [{"listen": "test", "script": {"type": "text/javascript", "exec": tests}}]
    return item


def status(code):
    return [f"pm.test('status {code}', () => pm.response.to.have.status({code}));"]


def token_request(user, password):
    return {
        "name": f"Get token - {user}",
        "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": token_test(user)}}],
        "request": {
            "auth": {"type": "noauth"},
            "method": "POST",
            "header": [{"key": "Content-Type", "value": "application/x-www-form-urlencoded"}],
            "body": {"mode": "urlencoded", "urlencoded": [
                {"key": "grant_type", "value": "password"},
                {"key": "client_id", "value": "shop-frontend"},
                {"key": "username", "value": user},
                {"key": "password", "value": password},
                {"key": "scope", "value": "openid"},
            ]},
            "url": {
                "raw": "{{keycloakUrl}}/realms/shop/protocol/openid-connect/token",
                "host": ["{{keycloakUrl}}"],
                "path": ["realms", "shop", "protocol", "openid-connect", "token"],
            },
            "description": f"Password grant against Keycloak; stores the access token in the environment and makes {user} the current user.",
        },
    }


product_body = {
    "PRD_CAT_Id": 1, "PRD_Sku": "PM-{{$randomInt}}", "PRD_Name": "Postman Gadget",
    "PRD_Desc": "Created from Postman", "PRD_Price": 19.99, "PRD_Stock": 10,
    "PRD_ImageUrl": "https://picsum.photos/seed/postman/400/300", "PRD_IsActive": True,
}

collection = {
    "info": {
        "name": "Python Monolith Shop API",
        "description": (
            "REST API of the Python Monolith Shop.\n\n"
            "Pick the **Shop - operational** (port 27402) or **Shop - test** (port 27403) environment. "
            "Every request sends `Authorization: Bearer {{access_token}}`; the collection pre-request "
            "script fetches/refreshes that token from Keycloak for `{{username}}`/`{{password}}`. "
            "Run *Auth > Get token - admin* or *- customer1* to switch user.\n\n"
            "Field names match the database columns (PRD_Id, PRD_Name, ...)."
        ),
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
    },
    "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{access_token}}", "type": "string"}]},
    "event": [{"listen": "prerequest", "script": {"type": "text/javascript", "exec": PRE_REQUEST}}],
    "item": [
        {"name": "Auth", "item": [token_request("customer1", "customer123"), token_request("admin", "admin123")]},
        req("Health", "GET", "/health", anonymous=True, tests=status(200)),
        {"name": "Categories", "item": [
            req("List categories", "GET", "/categories", anonymous=True, tests=status(200)),
            req("Get category", "GET", "/categories/1", anonymous=True, tests=status(200)),
            req("Create category (admin)", "POST", "/categories",
                body={"CAT_Name": "Garden {{$randomInt}}", "CAT_Desc": "Plants and tools"},
                tests=status(201) + ["pm.environment.set('categoryId', pm.response.json().CAT_Id);"]),
            req("Update category (admin)", "PUT", "/categories/{{categoryId}}",
                body={"CAT_Name": "Garden & Outdoor {{$randomInt}}", "CAT_Desc": "Updated from Postman"},
                tests=status(200)),
            req("Delete category (admin)", "DELETE", "/categories/{{categoryId}}", tests=status(204)),
        ]},
        {"name": "Products", "item": [
            req("Search products", "GET", "/products", anonymous=True, tests=status(200), query=[
                ("categoryId", "1", True), ("search", "", True), ("page", "1", False),
                ("pageSize", "12", False), ("sort", "name", False), ("includeInactive", "false", True),
            ], desc="sort: name | price_asc | price_desc | newest. includeInactive only works for admins."),
            req("Get product", "GET", "/products/1", tests=status(200)),
            req("Create product (admin)", "POST", "/products", body=product_body,
                tests=status(201) + ["pm.environment.set('productId', pm.response.json().PRD_Id);"]),
            req("Update product (admin)", "PUT", "/products/{{productId}}",
                body={**product_body, "PRD_Sku": "PM-UPD-{{$randomInt}}", "PRD_Price": 24.99}, tests=status(200)),
            req("Delete product (admin)", "DELETE", "/products/{{productId}}", tests=status(204)),
        ]},
        {"name": "Customers", "item": [
            req("My profile", "GET", "/me", tests=status(200)),
            req("Update my profile", "PUT", "/me", body={
                "CUS_FirstName": "Chris", "CUS_LastName": "Customer",
                "CUS_Phone": "+44 7700 900002", "CUS_Address": "22 Market Road, Leeds, LS1 4AB"},
                tests=status(200)),
            req("Token info", "GET", "/me/token", tests=status(200),
                desc="What the API read from the bearer token (user, roles)."),
            req("List customers (admin)", "GET", "/customers", tests=status(200)),
            req("Get customer (admin)", "GET", "/customers/2", tests=status(200)),
        ]},
        {"name": "Orders", "item": [
            req("My orders", "GET", "/orders", tests=status(200)),
            req("Place order", "POST", "/orders", body={
                "items": [{"ORI_PRD_Id": 2, "ORI_Quantity": 1}, {"ORI_PRD_Id": 13, "ORI_Quantity": 2}],
                "ORD_ShipAddress": None},
                tests=status(201) + ["pm.environment.set('orderId', pm.response.json().ORD_Id);"],
                desc="ORD_ShipAddress null = use the customer's saved address."),
            req("Get order", "GET", "/orders/{{orderId}}", tests=status(200)),
            req("Pay order (simulated)", "POST", "/orders/{{orderId}}/pay", tests=status(200)),
            req("Cancel order", "POST", "/orders/{{orderId}}/cancel", tests=status(200)),
            req("All orders (admin)", "GET", "/admin/orders", tests=status(200),
                query=[("status", "Pending", True)]),
            req("Change order status (admin)", "PUT", "/admin/orders/{{orderId}}/status",
                body={"ORD_Status": "Shipped"},
                desc="Pending->Paid|Cancelled, Paid->Shipped|Cancelled, Shipped->Delivered"),
        ]},
    ],
}

(out / "shop-api.postman_collection.json").write_text(json.dumps(collection, indent=2), encoding="utf-8")


def env(name, base):
    values = [
        ("baseUrl", base, "default"), ("keycloakUrl", "http://localhost:27402/auth", "default"),
        ("username", "customer1", "default"), ("password", "customer123", "secret"),
        ("access_token", "", "secret"), ("token_expires_at", "", "default"), ("token_user", "", "default"),
        ("productId", "", "default"), ("categoryId", "", "default"), ("orderId", "", "default"),
    ]
    return {"name": name, "values": [{"key": k, "value": v, "type": t, "enabled": True} for k, v, t in values],
            "_postman_variable_scope": "environment"}


(out / "shop-operational.postman_environment.json").write_text(
    json.dumps(env("Shop - operational", "http://localhost:27402"), indent=2), encoding="utf-8")
(out / "shop-test.postman_environment.json").write_text(
    json.dumps(env("Shop - test", "http://localhost:27403"), indent=2), encoding="utf-8")
print("ok")
