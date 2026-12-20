from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('tracker', '0003_application_interview_date_alter_application_status'),
    ]

    operations = [
        migrations.AddField(
            model_name='application',
            name='interview_round',
            field=models.CharField(blank=True, max_length=100),
        ),
        migrations.AddField(
            model_name='application',
            name='job_link',
            field=models.URLField(blank=True),
        ),
        migrations.AddField(
            model_name='application',
            name='prep_checklist',
            field=models.JSONField(blank=True, default=list),
        ),
    ]
