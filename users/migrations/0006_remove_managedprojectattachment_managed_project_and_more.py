
# Generated migration - corrected to preserve existing database data

import datetime

import django.db.models.deletion
import users.models

from django.conf import settings
from django.db import migrations, models


def transfer_existing_data(apps, schema_editor):
    Profile = apps.get_model('users', 'Profile')
    User = apps.get_model('users', 'User')
    Project = apps.get_model('users', 'Project')
    ProjectType = apps.get_model('users', 'ProjectType')
    ProjectStatus = apps.get_model('users', 'ProjectStatus')
    ProjectTask = apps.get_model('users', 'ProjectTask')
    TaskStatus = apps.get_model('users', 'TaskStatus')

    # 1. Preserve old Profile active status.
    for profile in Profile.objects.all():
        profile.status = 'Active' if profile.is_active else 'Inactive'
        profile.save(update_fields=['status'])

    # 2. Preserve old User Profile FK before profiles becomes JSONField.
    for user in User.objects.all():
        old_profile_id = user.profiles_id
        if old_profile_id:
            user.profile_id = old_profile_id
            user.save(update_fields=['profile'])

    # 3. Preserve Project types and map them to ProjectType.
    for project in Project.objects.all():
        old_type = project.legacy_type

        if old_type:
            project_type, _ = ProjectType.objects.get_or_create(
                name=old_type
            )
            project.project_type_master_id = project_type.pk
            project.save(update_fields=['project_type_master'])

    # 4. Preserve old Project statuses in ProjectStatus.
    # Project.status itself becomes Active/Inactive.
    for project in Project.objects.all():
        old_status = project.status

        if old_status:
            project_status, _ = ProjectStatus.objects.get_or_create(
                name=old_status
            )
            project.project_status_master_id = project_status.pk

            if old_status.lower() == 'inactive':
                project.status = 'Inactive'
            else:
                project.status = 'Active'

            project.save(
                update_fields=['project_status_master', 'status']
            )

    # 5. Preserve old Task statuses in TaskStatus.
    for task in ProjectTask.objects.all():
        old_status = task.status

        if old_status:
            task_status, _ = TaskStatus.objects.get_or_create(
                name=old_status
            )
            task.task_status_master_id = task_status.pk
            task.save(update_fields=['task_status_master'])

    # 6. Transfer old Developer FK values to developers M2M.
    for task in ProjectTask.objects.all():
        old_developer_id = task.developer_id

        if old_developer_id:
            task.developers.add(old_developer_id)

    # 7. Transfer old Team Leader FK values to temporary M2M.
    for task in ProjectTask.objects.all():
        old_team_leader_id = task.team_leader_id

        if old_team_leader_id:
            task.team_leaders_new.add(old_team_leader_id)

    # 8. Preserve existing Project start dates.
    # If a date is NULL, use the existing project's creation date.
    for project in Project.objects.all():
        if project.start_date is None:
            if project.created_at:
                project.start_date = project.created_at.date()
            else:
                project.start_date = datetime.date.today()

            project.save(update_fields=['start_date'])


def populate_user_profiles_json(apps, schema_editor):
    User = apps.get_model('users', 'User')
    Profile = apps.get_model('users', 'Profile')

    for user in User.objects.all():
        if user.profile_id:
            profile = Profile.objects.filter(
                pk=user.profile_id
            ).first()

            if profile:
                user.profiles = {
                    'id': profile.pk,
                    'role': profile.name or 'Standard',
                    'is_active': profile.status == 'Active',
                    'is_default': profile.is_default,
                }
        else:
            user.profiles = {
                'role': 'Standard',
                'is_active': True,
                'is_default': True,
            }

        user.save(update_fields=['profiles'])


class Migration(migrations.Migration):

    dependencies = [
        ('users', '0005_project_start_date'),
    ]

    operations = [

        # Rename old fields instead of deleting their data.
        migrations.RenameField(
            model_name='profile',
            old_name='role',
            new_name='name',
        ),

        migrations.RenameField(
            model_name='project',
            old_name='title',
            new_name='project_title',
        ),

        migrations.RenameField(
            model_name='project',
            old_name='type',
            new_name='legacy_type',
        ),

        migrations.RenameField(
            model_name='project',
            old_name='clientproject',
            new_name='client',
        ),

        migrations.RenameField(
            model_name='project',
            old_name='modify_by',
            new_name='modified_by',
        ),

        migrations.RenameField(
            model_name='project',
            old_name='whoismanagerassigned',
            new_name='assigned_manager',
        ),

        migrations.RenameField(
            model_name='projecttask',
            old_name='title',
            new_name='task_title',
        ),

        # Preserve the existing attachment table and its records.
        migrations.RenameModel(
            old_name='ManagedProjectAttachment',
            new_name='ProjectAttachment',
        ),

        migrations.RenameField(
            model_name='projectattachment',
            old_name='managed_project',
            new_name='project',
        ),

        migrations.RenameField(
            model_name='projectattachment',
            old_name='file',
            new_name='attachment',
        ),

        # Create lookup/master tables.
        migrations.CreateModel(
            name='ProjectType',
            fields=[
                ('id', models.BigAutoField(
                    auto_created=True,
                    primary_key=True,
                    serialize=False,
                    verbose_name='ID',
                )),
                ('created_at', models.DateTimeField(
                    auto_now_add=True, null=True
                )),
                ('updated_at', models.DateTimeField(
                    auto_now=True, null=True
                )),
                ('name', models.CharField(max_length=100, unique=True)),
                ('is_active', models.BooleanField(default=True)),
                ('created_by', models.ForeignKey(
                    blank=True,
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='%(class)s_created',
                    to=settings.AUTH_USER_MODEL,
                )),
                ('modified_by', models.ForeignKey(
                    blank=True,
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='%(class)s_modified',
                    to=settings.AUTH_USER_MODEL,
                )),
            ],
        ),

        migrations.CreateModel(
            name='ProjectStatus',
            fields=[
                ('id', models.BigAutoField(
                    auto_created=True,
                    primary_key=True,
                    serialize=False,
                    verbose_name='ID',
                )),
                ('created_at', models.DateTimeField(
                    auto_now_add=True, null=True
                )),
                ('updated_at', models.DateTimeField(
                    auto_now=True, null=True
                )),
                ('name', models.CharField(max_length=100, unique=True)),
                ('is_active', models.BooleanField(default=True)),
                ('created_by', models.ForeignKey(
                    blank=True,
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='%(class)s_created',
                    to=settings.AUTH_USER_MODEL,
                )),
                ('modified_by', models.ForeignKey(
                    blank=True,
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='%(class)s_modified',
                    to=settings.AUTH_USER_MODEL,
                )),
            ],
        ),

        migrations.CreateModel(
            name='TaskStatus',
            fields=[
                ('id', models.BigAutoField(
                    auto_created=True,
                    primary_key=True,
                    serialize=False,
                    verbose_name='ID',
                )),
                ('created_at', models.DateTimeField(
                    auto_now_add=True, null=True
                )),
                ('updated_at', models.DateTimeField(
                    auto_now=True, null=True
                )),
                ('name', models.CharField(max_length=100, unique=True)),
                ('is_active', models.BooleanField(default=True)),
                ('created_by', models.ForeignKey(
                    blank=True,
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='%(class)s_created',
                    to=settings.AUTH_USER_MODEL,
                )),
                ('modified_by', models.ForeignKey(
                    blank=True,
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='%(class)s_modified',
                    to=settings.AUTH_USER_MODEL,
                )),
            ],
        ),

        # Profile fields.
        migrations.AddField(
            model_name='profile',
            name='created_at',
            field=models.DateTimeField(auto_now_add=True, null=True),
        ),

        migrations.AddField(
            model_name='profile',
            name='created_by',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='%(class)s_created',
                to=settings.AUTH_USER_MODEL,
            ),
        ),

        migrations.AddField(
            model_name='profile',
            name='description',
            field=models.TextField(blank=True, null=True),
        ),

        migrations.AddField(
            model_name='profile',
            name='modified_by',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='%(class)s_modified',
                to=settings.AUTH_USER_MODEL,
            ),
        ),

        migrations.AddField(
            model_name='profile',
            name='profile_data',
            field=models.JSONField(
                blank=True,
                default=users.models.get_default_profile,
            ),
        ),

        migrations.AddField(
            model_name='profile',
            name='status',
            field=models.CharField(
                choices=[('Active', 'Active'), ('Inactive', 'Inactive')],
                default='Active',
                max_length=10,
            ),
        ),

        migrations.AddField(
            model_name='profile',
            name='updated_at',
            field=models.DateTimeField(auto_now=True, null=True),
        ),

        migrations.AlterField(
            model_name='profile',
            name='name',
            field=models.CharField(
                blank=True,
                max_length=100,
                null=True,
            ),
        ),

        # Project fields.
        migrations.AddField(
            model_name='project',
            name='is_deleted',
            field=models.BooleanField(default=False),
        ),

        migrations.AddField(
            model_name='project',
            name='user_client',
            field=models.ForeignKey(
                blank=True,
                limit_choices_to={'profile__name': 'Client'},
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='user_client_projects',
                to=settings.AUTH_USER_MODEL,
            ),
        ),

        migrations.AddField(
            model_name='project',
            name='project_type_master',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name='projects',
                to='users.projecttype',
            ),
        ),

        migrations.AddField(
            model_name='project',
            name='project_status_master',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name='projects',
                to='users.projectstatus',
            ),
        ),

        migrations.AlterField(
            model_name='project',
            name='project_title',
            field=models.CharField(max_length=150),
        ),

        migrations.AlterField(
            model_name='project',
            name='client',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='projects',
                to='users.client',
            ),
        ),

        migrations.AlterField(
            model_name='project',
            name='assigned_manager',
            field=models.ForeignKey(
                blank=True,
                limit_choices_to={'profile__name': 'Manager'},
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='managed_projects',
                to=settings.AUTH_USER_MODEL,
            ),
        ),

        # Task fields.
        migrations.AddField(
            model_name='projecttask',
            name='developers',
            field=models.ManyToManyField(
                related_name='assigned_project_tasks',
                to=settings.AUTH_USER_MODEL,
            ),
        ),

        migrations.AddField(
            model_name='projecttask',
            name='team_leaders_new',
            field=models.ManyToManyField(
                blank=True,
                related_name='led_project_tasks',
                to=settings.AUTH_USER_MODEL,
            ),
        ),

        migrations.AddField(
            model_name='projecttask',
            name='task_status_master',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name='tasks',
                to='users.taskstatus',
            ),
        ),

        # New User profile FK. Old profiles FK remains until data is copied.
        migrations.AddField(
            model_name='user',
            name='profile',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name='users',
                to='users.profile',
            ),
        ),

        # Other fields required by the current models.
        migrations.AddField(
            model_name='user',
            name='country',
            field=models.CharField(blank=True, max_length=50, null=True),
        ),

        migrations.AddField(
            model_name='user',
            name='created_at',
            field=models.DateTimeField(auto_now_add=True, null=True),
        ),

        migrations.AddField(
            model_name='user',
            name='created_by',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='%(class)s_created',
                to=settings.AUTH_USER_MODEL,
            ),
        ),

        migrations.AddField(
            model_name='user',
            name='is_client',
            field=models.BooleanField(db_index=True, default=False),
        ),

        migrations.AddField(
            model_name='user',
            name='is_deleted',
            field=models.BooleanField(default=False),
        ),

        migrations.AddField(
            model_name='user',
            name='modified_by',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='%(class)s_modified',
                to=settings.AUTH_USER_MODEL,
            ),
        ),

        migrations.AddField(
            model_name='user',
            name='otp_request_timestamps',
            field=models.JSONField(blank=True, default=list, null=True),
        ),

        migrations.AddField(
            model_name='user',
            name='updated_at',
            field=models.DateTimeField(auto_now=True, null=True),
        ),

        # TaskComment BaseModel fields.
        migrations.AddField(
            model_name='taskcomment',
            name='created_by',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='%(class)s_created',
                to=settings.AUTH_USER_MODEL,
            ),
        ),

        migrations.AddField(
            model_name='taskcomment',
            name='modified_by',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='%(class)s_modified',
                to=settings.AUTH_USER_MODEL,
            ),
        ),

        # Preserve all old values before removing old fields.
        migrations.RunPython(
            transfer_existing_data,
            migrations.RunPython.noop,
        ),

        # Convert User.profiles FK to JSONField after copying its relation.
        migrations.AlterField(
            model_name='user',
            name='profiles',
            field=models.JSONField(
                blank=True,
                default=users.models.get_default_profile,
                null=True,
            ),
        ),

        migrations.RunPython(
            populate_user_profiles_json,
            migrations.RunPython.noop,
        ),

        # Remove old fields only after their data has been transferred.
        migrations.RemoveField(
            model_name='profile',
            name='is_active',
        ),

        migrations.RemoveField(
            model_name='project',
            name='legacy_type',
        ),

        migrations.RemoveField(
            model_name='projecttask',
            name='developer',
        ),

        migrations.RemoveField(
            model_name='projecttask',
            name='status',
        ),

        migrations.RemoveField(
            model_name='projecttask',
            name='team_leader',
        ),

        migrations.RenameField(
            model_name='projecttask',
            old_name='team_leaders_new',
            new_name='team_leader',
        ),

        # Project and Task date/status fields.
        migrations.AlterField(
            model_name='project',
            name='start_date',
            field=models.DateField(auto_now_add=True),
        ),

        migrations.AlterField(
            model_name='project',
            name='status',
            field=models.CharField(
                blank=True,
                choices=[('Active', 'Active'), ('Inactive', 'Inactive')],
                default='Active',
                max_length=10,
                null=True,
            ),
        ),

        migrations.AlterField(
            model_name='projecttask',
            name='task_title',
            field=models.CharField(max_length=255),
        ),

        migrations.AlterField(
            model_name='projecttask',
            name='start_date',
            field=models.DateField(auto_now_add=True),
        ),

        migrations.AddConstraint(
            model_name='projecttask',
            constraint=models.UniqueConstraint(
                fields=('project', 'task_title'),
                name='unique_task_title_per_project',
            ),
        ),

        # Attachment fields: existing rows and file paths remain.
        migrations.AlterField(
            model_name='projectattachment',
            name='project',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name='attachments',
                to='users.project',
            ),
        ),

        migrations.AlterField(
            model_name='projectattachment',
            name='attachment',
            field=models.FileField(upload_to='project_attachments/'),
        ),

        migrations.AddField(
            model_name='projectattachment',
            name='uploaded_by',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='uploaded_project_attachments',
                to=settings.AUTH_USER_MODEL,
            ),
        ),

        # ProjectMapping model.
        migrations.CreateModel(
            name='ProjectMapping',
            fields=[
                ('id', models.BigAutoField(
                    auto_created=True,
                    primary_key=True,
                    serialize=False,
                    verbose_name='ID',
                )),
                ('created_at', models.DateTimeField(
                    auto_now_add=True, null=True
                )),
                ('updated_at', models.DateTimeField(
                    auto_now=True, null=True
                )),
                ('assign_to', models.ManyToManyField(
                    related_name='mapped_projects',
                    to=settings.AUTH_USER_MODEL,
                )),
                ('assigned_by', models.ForeignKey(
                    blank=True,
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='assigned_project_mappings',
                    to=settings.AUTH_USER_MODEL,
                )),
                ('created_by', models.ForeignKey(
                    blank=True,
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='%(class)s_created',
                    to=settings.AUTH_USER_MODEL,
                )),
                ('modified_by', models.ForeignKey(
                    blank=True,
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='%(class)s_modified',
                    to=settings.AUTH_USER_MODEL,
                )),
                ('project', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='project_mappings',
                    to='users.project',
                )),
            ],
        ),

       
        migrations.SeparateDatabaseAndState(
            database_operations=[],
            state_operations=[
                migrations.RemoveField(
                    model_name='user',
                    name='otp_blocked_until',
                ),
                migrations.RemoveField(
                    model_name='user',
                    name='otp_request_count',
                ),
                migrations.RemoveField(
                    model_name='user',
                    name='otp_window_started_at',
                ),
            ],
        ),
    ]
