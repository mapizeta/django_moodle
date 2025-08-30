import gspread
from oauth2client.service_account import ServiceAccountCredentials
import requests

course_id = 4
scope = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

MOODLE_URL = "https://aulavirtual.mejoreduc.cl"
MOODLE_TOKEN = "e10499dfee0edea03d017248464ec375"
MOODLE_WS_FUNCTION_CREATE = "core_user_create_users"
MOODLE_WS_FUNCTION_GET = "core_user_get_users_by_field"

def load_spreadsheet():
    # Ruta al nuevo archivo descargado
    credenciales = ServiceAccountCredentials.from_json_keyfile_name("webpage-pyzarro-1e2aed448f70.json", scope)
    cliente = gspread.authorize(credenciales)
    # Acceso a la hoja (por nombre)
    spreadsheet = cliente.open("users")
    hoja = spreadsheet.worksheet("example")
    usuarios = hoja.get_all_records()    

def usuario_existe(username):
    url = f"{MOODLE_URL}/webservice/rest/server.php"
    params = {
        "wstoken": MOODLE_TOKEN,
        "wsfunction": "core_user_get_users_by_field",
        "moodlewsrestformat": "json",
        "field": "username",
        "values[0]": username
    }
    
    try:
        response = requests.get(url, params=params)
        data = response.json()
        print(f"🔍 Verificando '{username}' → Respuesta: {data}")  # Debug

        if isinstance(data, list) and len(data) > 0:
            return data[0]["id"]
        else:
            return False

    except Exception as e:
        print(f"⚠️ Error al verificar existencia de {username}: {e}")
        return False


# === FUNCIÓN: Crear usuario en Moodle ===
# user = [{"username":"","firstname":"","lastname":"", "email":"", "password":"", "phone1":"", "auth":"manual"}] 
def crear_usuario(user):
    url = f"{MOODLE_URL}/webservice/rest/server.php"
    params = {
        "wstoken": MOODLE_TOKEN,
        "wsfunction": MOODLE_WS_FUNCTION_CREATE,
        "moodlewsrestformat": "json"
    }

    payload = {
        "users[0][username]": str(user["username"]).strip().lower(),
        "users[0][firstname]": user["firstname"],
        "users[0][lastname]": user["lastname"],
        "users[0][email]": user["email"],
        "users[0][password]": "Alumno2025_",
        "users[0][phone1]": user["phone1"],
        "users[0][auth]": "manual"
    }
    
    response = requests.post(url, params=params, data=payload)
    return response.json()
    
def actualizar_usuario(user):
    url = f"{MOODLE_URL}/webservice/rest/server.php"
    params = {
        "wstoken": MOODLE_TOKEN,
        "wsfunction": "core_user_update_users",
        "moodlewsrestformat": "json"
    }

    payload = {
        "users[0][id]": user["id"],  # ID del usuario en Moodle
        "users[0][firstname]": user["firstname"],
        "users[0][lastname]": user["lastname"],
        "users[0][email]": user["email"],
        "users[0][phone1]": user["phone1"]
        # Puedes agregar más campos si es necesario
    }

    response = requests.post(url, params=params, data=payload)
    return response.json()
    
def carga_usuarios(usuarios):
    users_id = []
    for user in usuarios:
        username = str(user["username"]).strip().lower()
        if len(username) > 0:
            user_id = usuario_existe(username) 
            if user_id:
                print(f"Usuario: {username} existe...actualizando: ")
                user.update({"id": user_id})
                actualizar_usuario(user)
            else:
                resultado = crear_usuario(user)
                print(f"✅ Usuario creado: {username} → {resultado}")
                users_id.append(resultado[0]["id"])
    
    print(users_id)

def listar_todos_los_usuarios():
    url = f"{MOODLE_URL}/webservice/rest/server.php"
    params = {
        "wstoken": MOODLE_TOKEN,
        "wsfunction": "core_user_get_users",
        "moodlewsrestformat": "json",
        "criteria[0][key]": "auth",
        "criteria[0][value]": "manual"
    }
    response = requests.get(url, params=params)
    users = response.json().get("users", [])
    for u in users:
        print(f"🧑 {u['username']}: {u['firstname']} {u['lastname']}")

def matricular_usuario_en_curso(user_id, course_id, role_id=5):
    url = f"{MOODLE_URL}/webservice/rest/server.php"
    params = {
        "wstoken": MOODLE_TOKEN,
        "wsfunction": "enrol_manual_enrol_users",
        "moodlewsrestformat": "json"
    }

    payload = {
        "enrolments[0][roleid]": role_id,
        "enrolments[0][userid]": user_id,
        "enrolments[0][courseid]": course_id
    }

    response = requests.post(url, params=params, data=payload)

    if response.status_code == 200 and response.text in ["", "null"]:
        print(f"✅ Usuario {user_id} matriculado correctamente en curso {course_id}")
        return True
    else:
        print(f"❌ Error al matricular usuario {user_id}: {response.text}")
        return False

def eliminar_usuario_por_username(username):
    user_id = usuario_existe(username)
    if not user_id:
        print(f"❌ Usuario '{username}' no encontrado.")
        return False

    url = f"{MOODLE_URL}/webservice/rest/server.php"
    params = {
        "wstoken": MOODLE_TOKEN,
        "wsfunction": "core_user_delete_users",
        "moodlewsrestformat": "json"
    }
    data = {
        "userids[0]": user_id
    }

    response = requests.post(url, params=params, data=data)
    if response.status_code == 200:
        print(f"✅ Usuario '{username}' eliminado con éxito.")
        return True
    else:
        print(f"❌ Error al eliminar usuario: {response.text}")
        return False

def check_token_valid(moodle_url, token):
    params = {
        "wstoken": token,
        "wsfunction": "core_webservice_get_site_info",
        "moodlewsrestformat": "json"
    }
    try:
        r = requests.get(f"{moodle_url}/webservice/rest/server.php", params=params, timeout=5)
        data = r.json()
        if "exception" in data:
            return False, data  # token inválido, retorna error
        return True, data       # token válido, retorna info
    except Exception as e:
        return False, {"error": str(e)}