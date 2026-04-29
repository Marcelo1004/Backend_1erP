import requests
import json

BASE_URL = "http://127.0.0.1:8000/api/v1"

def test_login_and_me():
    print("\n--- Test: Login y /auth/me (Mobile Compatibility) ---")
    payload = {
        "username": "gerente@taller.com",
        "password": "123456"
    }
    response = requests.post(f"{BASE_URL}/auth/login", data=payload)
    if response.status_code == 200:
        token = response.json()["access_token"]
        print("Login exitoso.")
        
        headers = {"Authorization": f"Bearer {token}"}
        me_response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
        if me_response.status_code == 200:
            print("/auth/me exitoso:", json.dumps(me_response.json(), indent=2))
        else:
            print(f"/auth/me falló: {me_response.status_code} - {me_response.text}")
    else:
        print(f"Login falló: {response.status_code} - {response.text}")

def test_onboarding_taller():
    print("\n--- Test: Onboarding Taller (Roles y Técnico) ---")
    import random
    rand_id = random.randint(1000, 9999)
    payload = {
        "empresa": {
            "razon_soc": f"Taller Test {rand_id} S.A.",
            "nombre": f"Test Motors {rand_id}",
            "nit": 990000000 + rand_id,
            "telefono": "70000001",
            "direccion": "Calle Falsa 123",
            "correo": f"test{rand_id}@taller.com"
        },
        "sucursal": {
            "nombre": f"Sucursal Test {rand_id}",
            "direccion": "Avenida Siempre Viva",
            "telefono": "70000002",
            "latitud": -17.0,
            "longitud": -63.0
        },
        "admin": {
            "correo": f"owner{rand_id}@taller.com",
            "password": "password123",
            "nombres": "Owner",
            "apellidos": "Test",
            "ci": f"CI-{rand_id}",
            "telefono": "70000003"
        }
    }
    response = requests.post(f"{BASE_URL}/onboarding/taller", json=payload)
    if response.status_code == 200:
        data = response.json()
        print("Onboarding exitoso.")
        # Verificar roles y técnico via login
        login_payload = {"username": payload["admin"]["correo"], "password": payload["admin"]["password"]}
        login_res = requests.post(f"{BASE_URL}/auth/login", data=login_payload)
        token = login_res.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        me_res = requests.get(f"{BASE_URL}/auth/me", headers=headers)
        me_data = me_res.json()
        print("Roles asignados:", me_data.get("roles"))
        print("Tecnico ID:", me_data.get("tecnico_id"))
        
        # Verificar si sucursal_id está seteado
        print("Sucursal ID del owner:", me_data.get("sucursal_id"))
        if me_data.get("sucursal_id") is not None:
            print("CORRECTO: sucursal_id está seteado.")
        else:
            print("ERROR: sucursal_id es None.")
            
    else:
        print(f"Onboarding falló: {response.status_code} - {response.text}")

def test_ci_uniqueness():
    print("\n--- Test: CI Duplicado ---")
    # Intentar crear un usuario con un CI que ya existe (del seeder)
    # Primero necesitamos token de admin
    login_payload = {"username": "admin@veltra.com", "password": "123456"}
    token = requests.post(f"{BASE_URL}/auth/login", data=login_payload).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    payload = {
        "correo": "duplicado@test.com",
        "password": "password123",
        "nombres": "Duplicado",
        "apellidos": "Test",
        "ci": "CI-Adm", # CI del seeder
        "type": "empresa",
        "empresa_id": 1,
        "sucursal_id": 1
    }
    # El endpoint es POST /usuarios/?rol_id=...
    response = requests.post(f"{BASE_URL}/usuarios/?rol_id=5", json=payload, headers=headers)
    if response.status_code != 200:
        print("CORRECTO: Falló al crear usuario con CI duplicado.")
        print("Error:", response.json().get("detail"))
    else:
        print("ERROR: Permitió crear usuario con CI duplicado.")

def test_auto_tecnico():
    print("\n--- Test: Auto-crear Técnico al crear usuario ---")
    login_payload = {"username": "admin@veltra.com", "password": "123456"}
    token = requests.post(f"{BASE_URL}/auth/login", data=login_payload).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    import random
    rand = random.randint(10000, 99999)
    payload = {
        "correo": f"tecnico{rand}@test.com",
        "password": "password123",
        "nombres": "Nuevo",
        "apellidos": "Tecnico",
        "ci": f"CI-{rand}",
        "type": "empresa",
        "empresa_id": 1,
        "sucursal_id": 1
    }
    # 5 es el ID de tecnico usualmente, pero busquemoslo por nombre si fuera posible? 
    # El endpoint pide rol_id. Asumamos 5 por ahora o busquemoslo.
    # En el seeder es el 5to rol creado.
    response = requests.post(f"{BASE_URL}/usuarios/?rol_id=5", json=payload, headers=headers)
    if response.status_code == 200:
        u_data = response.json()
        print("Usuario técnico creado.")
        # Login para ver si tiene tecnico_id
        login_u = {"username": payload["correo"], "password": payload["password"]}
        token_u = requests.post(f"{BASE_URL}/auth/login", data=login_u).json()["access_token"]
        me_u = requests.get(f"{BASE_URL}/auth/me", headers={"Authorization": f"Bearer {token_u}"}).json()
        print("Tecnico ID autogenerado:", me_u.get("tecnico_id"))
        if me_u.get("tecnico_id"):
            print("CORRECTO: Se creó la entidad Técnico.")
        else:
            print("ERROR: No se creó la entidad Técnico.")
    else:
        print(f"Error al crear usuario: {response.text}")

def test_owner_protection():
    print("\n--- Test: Protección Inactivar Owner ---")
    login_payload = {"username": "admin@veltra.com", "password": "123456"}
    token = requests.post(f"{BASE_URL}/auth/login", data=login_payload).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # ID del gerente es 3 en el seeder original
    response = requests.delete(f"{BASE_URL}/usuarios/3", headers=headers)
    if response.status_code != 200:
        print("CORRECTO: No permitió inactivar al owner.")
        print("Error:", response.json().get("detail"))
    else:
        print("ERROR: Permitió inactivar al owner.")

if __name__ == "__main__":
    test_login_and_me()
    test_onboarding_taller()
    test_ci_uniqueness()
    test_auto_tecnico()
    test_owner_protection()
