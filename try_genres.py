import httpx

api = httpx.Client(base_url="http://localhost:8000")
for question in ["Lo mejor de terror", "Una comedia, por favor", "¿Algo de terror?"]:
    print(api.post("/ask", json={"question": question}).json()["answer"])
