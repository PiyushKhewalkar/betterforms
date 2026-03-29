import asyncio
from httpx import AsyncClient, ASGITransport
from app.main import app
import uuid

async def test_auth_flow():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        # 1. Signup
        username = f"testuser_{uuid.uuid4().hex[:6]}"
        email = f"{username}@example.com"
        password = "testpassword"
        
        print(f"Testing signup for {username}...")
        response = await ac.post("/auth/signup", json={
            "username": username,
            "email": email,
            "password": password,
            "full_name": "Test User"
        })
        assert response.status_code == 200
        print("✅ Signup successful")

        # 2. Login
        print("Testing login...")
        response = await ac.post("/auth/login", data={
            "username": username,
            "password": password
        })
        assert response.status_code == 200
        token_data = response.json()
        assert "access_token" in token_data
        token = token_data["access_token"]
        print("✅ Login successful, token received")

        # 3. Access protected route (/auth/me)
        print("Testing /auth/me...")
        response = await ac.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 200
        assert response.json()["username"] == username
        print("✅ Protected route /auth/me accessed successfully")

        # 4. Access protected route (/forms/create)
        print("Testing /forms/create...")
        response = await ac.post("/forms/create", 
            headers={"Authorization": f"Bearer {token}"},
            json={
                "name": "Test Form",
                "description": "A test form",
                "owner_id": "placeholder" # Will be overwritten by backend
            }
        )
        assert response.status_code == 200
        print("✅ Protected route /forms/create accessed successfully")

        # 5. Access without token
        print("Testing access without token...")
        response = await ac.get("/auth/me")
        assert response.status_code == 401
        print("✅ Access denied without token as expected")

if __name__ == "__main__":
    asyncio.run(test_auth_flow())
