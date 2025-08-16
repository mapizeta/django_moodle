from django import forms

class MoodleUserForm(forms.Form):
    username = forms.CharField(
        label="RUT (sin puntos ni guion)",
        max_length=150,
        help_text="Ejemplo: 12345678",
    )

    firstname = forms.CharField(
        label="Nombre",
        max_length=150,
    )
    lastname = forms.CharField(
        label="Apellido",
        max_length=150,
    )
    email = forms.EmailField(
        label="Correo electrónico",
    )
    phone1 = forms.CharField(
        label="Teléfono",
        max_length=20,
        required=False,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            # Clase de Bootstrap
            field.widget.attrs["class"] = "form-control"

            # Help text con estilo
            if field.help_text:
                field.help_text = f'<small class="form-text text-muted">{field.help_text}</small>'
