from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('problem', '0003_backfill_problemtest_problem_ref'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='problem',
            name='test',
        ),
        migrations.RemoveField(
            model_name='problemtest',
            name='problem',
        ),
        migrations.RenameField(
            model_name='problemtest',
            old_name='problem_ref',
            new_name='problem',
        ),
    ]
