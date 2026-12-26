from django.db import migrations
from django.db.models import Count


def backfill_problem_refs(apps, schema_editor):
    Problem = apps.get_model('problem', 'Problem')
    ProblemTest = apps.get_model('problem', 'ProblemTest')

    duplicate_test_ids = list(
        Problem.objects.values('test_id')
        .annotate(problem_count=Count('id'))
        .filter(problem_count__gt=1)
        .values_list('test_id', flat=True)
    )
    if duplicate_test_ids:
        raise RuntimeError(
            f'多道题共用了测试数据，无法直接建立一对一关系，test_id: {duplicate_test_ids}'
        )

    problems = list(Problem.objects.values('id', 'test_id'))
    test_ids = set(ProblemTest.objects.values_list('id', flat=True))
    missing = [problem for problem in problems if problem['test_id'] not in test_ids]
    if missing:
        raise RuntimeError(f'题目引用的测试数据不存在，关系: {missing}')

    for problem in problems:
        ProblemTest.objects.filter(id=problem['test_id']).update(
            problem_ref_id=problem['id']
        )


class Migration(migrations.Migration):

    dependencies = [
        ('problem', '0002_problemtest_problem_ref_and_protect_deletions'),
    ]

    operations = [
        migrations.RunPython(backfill_problem_refs, migrations.RunPython.noop),
    ]
