from django.shortcuts import render
from . import moodle_api
from .forms import MoodleUserForm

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

