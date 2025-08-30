from django.shortcuts import render
from . import moodle_api
from .forms import MoodleUserForm
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse

def index(request):
    mensaje = ""
    if request.method == "POST":
        if "cargar" in request.POST:
            usuarios = moodle_api.get_usuarios()
            moodle_api.carga_usuarios(usuarios)
            mensaje = "Usuarios cargados correctamente."
        elif "listar" in request.POST:
            mensaje = "Ver consola para listado de usuarios."
            moodle_api.listar_todos_los_usuarios()

    return render(request, "users/index.html", {"mensaje": mensaje})

def add_user(request):
    mensaje = ""
    if request.method == "POST":
        form = MoodleUserForm(request.POST)
        if form.is_valid():
            user_data = {
                "username": request.POST.get("username", "").strip().lower(),
                "firstname": request.POST.get("firstname", ""),
                "lastname": request.POST.get("lastname", ""),
                "email": request.POST.get("email", "").strip().lower(),
                "phone1": request.POST.get("phone1", ""),
            }
            resultado = moodle_api.crear_usuario(user_data)
            print("resultado:", resultado)
            if resultado:
                mensaje     = f"Usuario creado: {resultado[0]['id']}"
                user_id     = int(resultado[0]["id"])
                course_id   = moodle_api.course_id
                result_matricula = moodle_api.matricular_usuario_en_curso(user_id, course_id)
                print("result_matricula:", result_matricula)
                form = MoodleUserForm()
            else:
                mensaje = "Error al crear el usuario."
    else:
        form = MoodleUserForm()
    

    return render(request, "users/add_user.html", {
        "form": form,
        "mensaje": mensaje
    })

@csrf_exempt
def test_moodle_token(request):
    
    MOODLE_URL = "https://aulavirtual.mejoreduc.cl"
    """
    Vista para probar si un token de Moodle es válido.
    Recibe GET o POST con 'token' y devuelve JSON.
    """
    token = request.GET.get("token") or request.POST.get("token")
    if not token:
        return JsonResponse({"error": "No se proporcionó token"}, status=400)

    is_valid, data = moodle_api.check_token_valid(MOODLE_URL, token)  # ahora sí devuelve 2 valores
    return JsonResponse({
        "token_valid": is_valid,
        "response": data
    })