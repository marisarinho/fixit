from django.db import migrations


def criar_grupos(apps, schema_editor):
    grupo = apps.get_model("auth", "Group")
    grupos = grupo.objects.using(schema_editor.connection.alias)
    for nome in ("Solicitante", "Técnico"):
        grupos.get_or_create(name=nome)


class Migration(migrations.Migration):
    dependencies = [
        ("auth", "0012_alter_user_first_name_max_length"),
        ("chamados", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(criar_grupos, migrations.RunPython.noop),
    ]
