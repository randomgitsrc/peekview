import json, urllib.request, urllib.error, base64, hashlib, secrets, urllib.parse
MCP="http://127.0.0.1:8899/mcp"; B="http://127.0.0.1:8888"; CB="http://127.0.0.1:8889/callback"
def api(m,p,json_body=None,headers=None,form=None):
    url=B+p; data=None; h=dict(headers or {})
    if json_body is not None: data=json.dumps(json_body).encode(); h["Content-Type"]="application/json"
    elif form is not None: data=urllib.parse.urlencode(form).encode(); h["Content-Type"]="application/x-www-form-urlencoded"
    r=urllib.request.Request(url,data=data,headers=h,method=m)
    try:
        with urllib.request.urlopen(r,timeout=20) as resp:
            raw=resp.read(); ct=resp.headers.get("Content-Type","")
            return resp.status,(json.loads(raw) if "json" in ct else raw)
    except urllib.error.HTTPError as e:
        raw=e.read(); ct=e.headers.get("Content-Type","") if e.headers else ""
        return e.code,(json.loads(raw) if "json" in ct else raw)
def mcp(token, body):
    r=urllib.request.Request(MCP,data=json.dumps(body).encode(),
      headers={"Content-Type":"application/json","Accept":"application/json, text/event-stream","Authorization":f"Bearer {token}"},method="POST")
    try:
        with urllib.request.urlopen(r,timeout=25) as resp:
            raw=resp.read().decode()
            if "json" in resp.headers.get("Content-Type",""):
                return resp.status, json.loads(raw)
            out=None
            for line in raw.splitlines():
                if line.startswith("data: "):
                    try: out=json.loads(line[6:])
                    except Exception: pass
            return resp.status, out
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:300]

tok=api("POST","/api/v1/auth/login",json_body={"username":"alice","password":"testpass123"})[1]["access_token"]
v=secrets.token_urlsafe(48); c=base64.urlsafe_b64encode(hashlib.sha256(v.encode()).digest()).rstrip(b"=").decode()
q=urllib.parse.urlencode({"client_id":"mcp","redirect_uri":CB,"response_type":"code","scope":"read write","state":"t1","code_challenge":c,"code_challenge_method":"S256"})
ctx=api("GET",f"/api/v1/oauth/consent-context?{q}",headers={"Authorization":f"Bearer {tok}"})[1]
cons=api("POST","/api/v1/oauth/authorize/consent",json_body={"decision":"approve","client_id":"mcp","state":"t1"},headers={"Authorization":f"Bearer {tok}","X-CSRF-Token":ctx["csrf_token"],"Origin":B})[1]
code=urllib.parse.parse_qs(urllib.parse.urlparse(cons["redirect_to"]).query)["code"][0]
at=api("POST","/oauth/token",form={"grant_type":"authorization_code","code":code,"redirect_uri":CB,"client_id":"mcp","code_verifier":v})[1]["access_token"]

mcp(at, {"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"probe","version":"1"}}})
st,tl = mcp(at, {"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}})
names=[t["name"] for t in tl["result"]["tools"]] if isinstance(tl,dict) and "result" in tl else []
print("tools/list:", st, names)
st2,r2 = mcp(at, {"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"list_entries","arguments":{"per_page":3}}})
print("tools/call list_entries:", st2)
if isinstance(r2,dict) and "result" in r2:
    txt = r2["result"]["content"][0]["text"] if r2["result"].get("content") else ""
    print("  isError:", r2["result"].get("isError"))
    print("  payload[:400]:", txt[:400])
