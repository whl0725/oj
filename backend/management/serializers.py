from django.utils import timezone
from rest_framework import serializers
from AI.models import KnowledgeBase
from competition.models import Competition, CompetitionProblem
from home.models import Announcement
from judger.models import JudgeServer
from problem.models import Problem, ProblemTag
from user.models import User, UserProfile


class AnnouncementCreatorSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username']


class AnnouncementAdminViewAPI(serializers.ModelSerializer):
    created_by = AnnouncementCreatorSerializer(read_only=True)

    class Meta:
        model = Announcement
        fields = '__all__'


class UserAdminListSerializer(serializers.ModelSerializer):
    accepted_number = serializers.SerializerMethodField()
    submission_number = serializers.SerializerMethodField()
    avatar = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'avatar',
            'email',
            'admin_type',
            'is_disabled',
            'is_active',
            'create_time',
            'last_login',
            'accepted_number',
            'submission_number',
        ]

    def _get_profile(self, obj):
        try:
            return obj.userprofile
        except Exception:
            return None

    def get_accepted_number(self, obj):
        profile = self._get_profile(obj)
        return profile.accepted_number if profile else 0

    def get_submission_number(self, obj):
        profile = self._get_profile(obj)
        return profile.submission_number if profile else 0

    def get_avatar(self, obj):
        profile = self._get_profile(obj)
        return profile.avatar if profile else ''


class UserAdminDetailSerializer(serializers.ModelSerializer):
    accepted_number = serializers.SerializerMethodField()
    submission_number = serializers.SerializerMethodField()
    real_name = serializers.SerializerMethodField()
    avatar = serializers.SerializerMethodField()
    school = serializers.SerializerMethodField()
    major = serializers.SerializerMethodField()
    language = serializers.SerializerMethodField()
    github = serializers.SerializerMethodField()
    blog = serializers.SerializerMethodField()
    mood = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'email',
            'admin_type',
            'problem_permission',
            'is_disabled',
            'is_active',
            'is_staff',
            'is_superuser',
            'create_time',
            'last_login',
            'accepted_number',
            'submission_number',
            'real_name',
            'avatar',
            'school',
            'major',
            'language',
            'github',
            'blog',
            'mood',
        ]

    def _get_profile(self, obj):
        try:
            return obj.userprofile
        except Exception:
            return None

    def get_accepted_number(self, obj):
        profile = self._get_profile(obj)
        return profile.accepted_number if profile else 0

    def get_submission_number(self, obj):
        profile = self._get_profile(obj)
        return profile.submission_number if profile else 0

    def get_real_name(self, obj):
        profile = self._get_profile(obj)
        return profile.real_name if profile else ''

    def get_avatar(self, obj):
        profile = self._get_profile(obj)
        return profile.avatar if profile else ''

    def get_school(self, obj):
        profile = self._get_profile(obj)
        return profile.school if profile else ''

    def get_major(self, obj):
        profile = self._get_profile(obj)
        return profile.major if profile else ''

    def get_language(self, obj):
        profile = self._get_profile(obj)
        return profile.language if profile else ''

    def get_github(self, obj):
        profile = self._get_profile(obj)
        return profile.github if profile else ''

    def get_blog(self, obj):
        profile = self._get_profile(obj)
        return profile.blog if profile else ''

    def get_mood(self, obj):
        profile = self._get_profile(obj)
        return profile.mood if profile else ''



class JudgeServerAdminSerializer(serializers.ModelSerializer):
    address = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()
    status_text = serializers.SerializerMethodField()
    is_alive = serializers.SerializerMethodField()

    class Meta:
        model = JudgeServer
        fields = [
            'id',
            'server_name',
            'server_ip',
            'server_port',
            'address',
            'server_status',
            'status',
            'status_text',
            'is_alive',
            'is_disabled',
            'server_token',
            'server_create_time',
            'server_HeartTime',
        ]

    def _effective_status(self, obj):
        if obj.is_disabled:
            return 'disabled'
        if not obj.is_alive():
            return '2'
        return obj.server_status if obj.server_status in ('0', '1') else '2'

    def get_address(self, obj):
        return f"{obj.server_ip}:{obj.server_port}"

    def get_status(self, obj):
        return self._effective_status(obj)

    def get_status_text(self, obj):
        return {
            'disabled': '已禁用',
            '0': '空闲',
            '1': '繁忙',
            '2': '离线',
        }.get(self._effective_status(obj), '离线')

    def get_is_alive(self, obj):
        return obj.is_alive()


class CompetitionAdminListSerializer(serializers.ModelSerializer):
    created_by = AnnouncementCreatorSerializer(read_only=True)
    contest_type = serializers.CharField(source='ContestType', read_only=True)
    rule_text = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()
    status_text = serializers.SerializerMethodField()
    problem_count = serializers.SerializerMethodField()
    submission_count = serializers.SerializerMethodField()

    class Meta:
        model = Competition
        fields = [
            'id',
            'title',
            'rule_type',
            'rule_text',
            'contest_type',
            'start_time',
            'end_time',
            'create_time',
            'last_update_time',
            'visible',
            'is_promoted',
            'created_by',
            'problem_count',
            'submission_count',
            'status',
            'status_text',
        ]

    def get_rule_text(self, obj):
        return 'ACM' if str(obj.rule_type) == '0' else 'OI'

    def _status(self, obj):
        now = timezone.now()
        if now < obj.start_time:
            return 'upcoming'
        if now > obj.end_time:
            return 'ended'
        return 'underway'

    def get_status(self, obj):
        return self._status(obj)

    def get_status_text(self, obj):
        return {
            'upcoming': '未开始',
            'underway': '进行中',
            'ended': '已结束',
        }.get(self._status(obj), '未开始')

    def get_problem_count(self, obj):
        return obj.competitionproblem_set.count()

    def get_submission_count(self, obj):
        return obj.submit_set.count()


class CompetitionAdminDetailSerializer(CompetitionAdminListSerializer):
    class Meta(CompetitionAdminListSerializer.Meta):
        fields = CompetitionAdminListSerializer.Meta.fields + [
            'description',
            'password',
            'real_time_rank',
            'rank_display_mode',
            'rank_freeze_time',
        ]


class CompetitionProblemAdminSerializer(serializers.ModelSerializer):
    problem_display_id = serializers.CharField(source='problem._id', read_only=True)
    problem_title = serializers.CharField(source='problem.title', read_only=True)
    title = serializers.SerializerMethodField()

    class Meta:
        model = CompetitionProblem
        fields = [
            'id',
            'problem_id',
            'problem_display_id',
            'problem_title',
            'alias',
            'title',
            'score',
            'submission_number',
            'accepted_number',
        ]

    def get_title(self, obj):
        alias = (obj.alias or '').strip()
        return alias or obj.problem.title


class CompetitionAnnouncementAdminSerializer(serializers.ModelSerializer):
    created_by = AnnouncementCreatorSerializer(read_only=True)

    class Meta:
        model = Announcement
        fields = [
            'id',
            'title',
            'create_time',
            'last_update_time',
            'visible',
            'created_by',
        ]


class KnowledgeBaseAdminSerializer(serializers.ModelSerializer):
    chat_count = serializers.SerializerMethodField()

    class Meta:
        model = KnowledgeBase
        fields = [
            'id',
            'name',
            'description',
            'ip',
            'api_key',
            'app_id',
            'is_active',
            'chat_count',
        ]

    def get_chat_count(self, obj):
        return obj.aichatsession_set.count()


class ProblemsSerializer(serializers.ModelSerializer):

    class Meta:
        model = Problem
        fields = '__all__'


class ProblemTestListSerializer(serializers.ModelSerializer):
    testcase_count = serializers.SerializerMethodField()

    class Meta:
        model = Problem
        fields = [
            'id',
            '_id',
            'title',
            'mode',
            'visible',
            'testcase_count',
            'create_time',
            'last_update_time',
        ]

    def get_testcase_count(self, obj):
        try:
            test_data = obj.test_data.test
        except Exception:
            return 0
        return len(test_data) if isinstance(test_data, list) else 0


class ProblemTagListSerializer(serializers.ModelSerializer):
    problem_count = serializers.SerializerMethodField()

    class Meta:
        model = ProblemTag
        fields = [
            'id',
            'name',
            'problem_count',
        ]

    def get_problem_count(self, obj):
        return obj.problem_set.count()


class ProblemTagBriefSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProblemTag
        fields = ['id', 'name']


class ProblemAdminListSerializer(serializers.ModelSerializer):
    tags = ProblemTagBriefSerializer(many=True, read_only=True)
    testcase_count = serializers.SerializerMethodField()

    class Meta:
        model = Problem
        fields = [
            'id',
            '_id',
            'title',
            'difficulty',
            'mode',
            'visible',
            'tags',
            'testcase_count',
            'accepted_number',
            'submission_number',
            'create_time',
            'last_update_time',
        ]

    def get_testcase_count(self, obj):
        try:
            test_data = obj.test_data.test
        except Exception:
            return 0
        return len(test_data) if isinstance(test_data, list) else 0


class ProblemAdminDetailSerializer(serializers.ModelSerializer):
    tags = ProblemTagBriefSerializer(many=True, read_only=True)
    testcase_count = serializers.SerializerMethodField()

    class Meta:
        model = Problem
        fields = [
            'id',
            '_id',
            'title',
            'description',
            'hint',
            'source',
            'difficulty',
            'mode',
            'visible',
            'is_public',
            'tags',
            'samples',
            'languages',
            'time_limit',
            'memory_limit',
            'testcase_count',
            'accepted_number',
            'submission_number',
            'create_time',
            'last_update_time',
        ]

    def get_testcase_count(self, obj):
        try:
            test_data = obj.test_data.test
        except Exception:
            return 0
        return len(test_data) if isinstance(test_data, list) else 0