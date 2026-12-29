from rest_framework import serializers
from home.models import Announcement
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

    class Meta:
        model = User
        fields = [
            'id',
            'username',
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