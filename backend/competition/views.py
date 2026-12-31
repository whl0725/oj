from django.shortcuts import render
from django.core.paginator import Paginator
from django.db.models import F
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Competition,Submit,CompetitionProblem
from .serializers import CompetitionSerializer,DescriptionSerializer,SubmitSerializer
from home.serializers import HomePageSerializer
from problem.models import Problem
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from user.models import User
class PasswordAPI(APIView):


    def post(self,request):
        password = request.data.get("password")
        
        return Response({
            "code": 200,
            "msg": "success",
            "data": "ok"
        })


class CompetitionAPI(APIView):
    permission_classes = [IsAuthenticated]
    def get(self,request):
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 10))
        
        # 获取所有可见的比赛
        competitions = Competition.objects.all().filter(visible=True)
        
        # 计算总数
        total = competitions.count()
        
        # 计算分页
        start = (page - 1) * page_size
        end = start + page_size
        competitions = competitions[start:end]
        
        serializer = CompetitionSerializer(competitions, many=True)
        return Response({
            'code': 0,
            'data': {
                'contests': serializer.data,
                'total': total,
            },
            'msg': 'success'
        })


class DescriptionAPI(APIView):

    def get(self, request, id):
        Competitions = Competition.objects.filter(id=id)
        description = DescriptionSerializer(Competitions, many=True)
        #print(description.data)
        user_id = description.data[0]['created_by']
        user = User.objects.get(id=user_id)
        description.data[0]['created_by'] = user.username
        return Response({
            'code': 200,
            'msg': 'success',
            'data': description.data,
        })



class PasswordAPI(APIView):

    def post(self,request):
        data = request.data.get("password")
        id = request.data.get("id")
        password= Competition.objects.filter(id=id).get().password
        if(data == password):
            return Response({
                "code": 200,
                "msg": "success",
                "data": "ok"
            })
        else:
            return Response({
                'code': 401,
                'msg': 'no',
                'data': None,
            }, status=status.HTTP_401_UNAUTHORIZED)



class AnnouncementAPI(APIView):

    def get(self, request, id):
        competition = Competition.objects.filter(id=id).first()
        if competition is None:
            return Response({
                "code": 1,
                "msg": "比赛不存在",
                "data": None,
            }, status=status.HTTP_404_NOT_FOUND)

        page = int(request.GET.get("page", 1) or 1)
        page_size = int(
            request.GET.get("page_size") or request.GET.get("size") or 5
        )
        if page < 1:
            page = 1
        if page_size < 1:
            page_size = 5

        announcements = competition.announcements.filter(
            visible=True
        ).order_by("-create_time")
        paginator = Paginator(announcements, page_size)
        current_page = paginator.get_page(page)
        serializer = HomePageSerializer(current_page.object_list, many=True)

        return Response({
            "code": 0,
            "data": {
                "announcements": serializer.data,
                "total": paginator.count,
                "total_pages": paginator.num_pages,
                "current_page": current_page.number if paginator.count else page,
                "page_size": page_size,
            },
            "msg": "success"
        })



class ProblemListAPI(APIView):

    def get(self, request, id):
        try:
            competition = Competition.objects.get(id=id)
            # 获取比赛的所有题目，通过 CompetitionProblem 关联表
            competition_problems = competition.competitionproblem_set.all()
            
            problems_data = []
            for cp in competition_problems.select_related('problem').order_by('id'):
                problem = cp.problem
                problems_data.append({
                    'id': problem.id,
                    'display_id': problem._id,
                    'title': cp.alias,  # 使用比赛中设置的别名
                    'score': cp.score,
                    'submission_number': cp.submission_number,
                    'accepted_number': cp.accepted_number,
                    'AC Rate': round(cp.accepted_number / cp.submission_number * 100, 2) if cp.submission_number > 0 else 0.00
                })

            return Response({
                'code': 0,
                'data': problems_data,
                'msg': 'success'
            })
            
        except Competition.DoesNotExist:
            return Response({
                'code': 1,
                'msg': '比赛不存在',
                'data': None,
            }, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({
                'code': 1,
                'msg': str(e),
                'data': None,
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)



class ProblemDetails(APIView):

    def get(self, request, competition_id, problem_id):
        competition = Competition.objects.filter(id=competition_id).first()
        if competition is None:
            return Response({
                "code": 404,
                "msg": "比赛不存在",
                "data": None,
            }, status=status.HTTP_404_NOT_FOUND)

        competition_problem = CompetitionProblem.objects.select_related(
            "problem"
        ).filter(
            competition_id=competition_id,
            problem_id=problem_id,
        ).first()
        if competition_problem is None:
            return Response({
                "code": 404,
                "msg": "比赛题目不存在",
                "data": None,
            }, status=status.HTTP_404_NOT_FOUND)

        problem = competition_problem.problem
        now = timezone.now()
        if now < competition.start_time:
            contest_status = "Upcoming"
        elif now > competition.end_time:
            contest_status = "Ended"
        else:
            contest_status = "Underway"

        data = {
            "code": 200,
            "msg": "success",
            "data": {
                "id": problem.id,
                "display_id": problem._id,
                "title": competition_problem.alias,  # 使用比赛中的别名
                "original_title": problem.title,
                "description": problem.description,
                "hint": problem.hint,
                "samples": problem.samples or [],
                "source": problem.source,
                "languages": problem.languages,
                "time_limit": problem.time_limit,
                "memory_limit": problem.memory_limit,
                "difficulty": problem.difficulty,
                "mode": problem.mode,
                "submission_number": competition_problem.submission_number,
                "accepted_number": competition_problem.accepted_number,
                "score": competition_problem.score,
                "AC Rate": round(
                    competition_problem.accepted_number
                    / competition_problem.submission_number * 100, 2
                ) if competition_problem.submission_number > 0 else 0.00,
                "competition": {
                    "id": competition.id,
                    "title": competition.title,
                    "rule_type": competition.rule_type,
                    "start_time": competition.start_time,
                    "end_time": competition.end_time,
                    "status": contest_status,
                },
            }
        }
        return Response(data)


class SubmissionListAPI(APIView):

    def post(self,request):
        id = request.data.get("id")
        data = Submit.objects.select_related('user').filter(
            competition_id=id
        ).order_by('-submit_time')
        serializer = SubmitSerializer(data, many=True)
        serializer_data = serializer.data

        # 先获取该比赛的所有题目信息
        competition_problems = CompetitionProblem.objects.filter(competition_id=id)
        # 创建一个字典用于快速查找，key是problem_id
        problem_map = {str(cp.problem.id): cp for cp in competition_problems}

        # 为每个提交记录添加题目别名
        for submission in serializer_data:
            problem_id = str(submission['problem'])
            if problem_id in problem_map:
                cp = problem_map[problem_id]
                # 使用比赛中的题目别名
                submission['problem'] = cp.alias
                # 计算通过率
                #submission['acRate'] = round(cp.accepted_number / cp.submission_number * 100, 2) if cp.submission_number > 0 else 0.00

        return Response({
            'code': 200,
            'msg': 'success',
            'data': serializer_data,
        })


def collect_competition_rankings(competition, apply_freeze=True):
    """统计比赛提交并生成题目信息与排名数据，供排行榜接口与后台比赛数据复用"""
    competition_problems = list(
        CompetitionProblem.objects.select_related("problem")
        .filter(competition_id=competition.id)
        .order_by("id")
    )
    problems_info = []
    problem_score_map = {}
    for index, cp in enumerate(competition_problems):
        alias = (cp.alias or "").strip()
        label = alias.split(".")[0].strip() if "." in alias else chr(65 + index)
        problems_info.append({
            "id": cp.problem_id,
            "label": label,
            "title": alias or cp.problem.title,
            "score": cp.score,
        })
        problem_score_map[cp.problem_id] = cp.score

    is_acm = str(competition.rule_type) == "0"

    submissions = Submit.objects.select_related("user").filter(
        competition_id=competition.id
    )
    # 定时封榜：到达封榜时间后仅统计封榜前的提交，榜单不再变化
    if (
        apply_freeze
        and (getattr(competition, "rank_display_mode", "") or "realtime") == "freeze"
        and competition.rank_freeze_time
        and timezone.now() >= competition.rank_freeze_time
    ):
        submissions = submissions.filter(submit_time__lte=competition.rank_freeze_time)
    submissions = submissions.order_by("submit_time", "id")

    # user_id -> problem_id -> 统计信息
    user_stats = {}
    problem_stats = {}
    for sub in submissions:
        if sub.problem_id not in problem_score_map:
            continue
        stat_item = problem_stats.setdefault(
            sub.problem_id, {"submission_count": 0, "accepted_count": 0}
        )
        stat_item["submission_count"] += 1
        if sub.status == "Accepted":
            stat_item["accepted_count"] += 1
        stats = user_stats.setdefault(sub.user_id, {
            "user": sub.user,
            "problems": {},
        })
        problem_stat = stats["problems"].setdefault(sub.problem_id, {
            "accepted": False,
            "wrong_attempts": 0,
            "attempts": 0,
            "accepted_time": None,
            "accepted_timestamp": None,
            "score": 0,
        })
        problem_stat["attempts"] += 1
        if sub.status == "Accepted":
            if not problem_stat["accepted"]:
                problem_stat["accepted"] = True
                elapsed = max(
                    0,
                    (sub.submit_time - competition.start_time).total_seconds() / 60
                )
                problem_stat["accepted_time"] = round(elapsed, 2)
                problem_stat["accepted_timestamp"] = sub.submit_time
                problem_stat["score"] = problem_score_map.get(sub.problem_id, 0)
        elif not problem_stat["accepted"]:
            problem_stat["wrong_attempts"] += 1

    rows = []
    for uid, stats in user_stats.items():
        solved = 0
        score = 0
        penalty = 0
        total_time = 0
        last_accepted = None
        problem_results = {}
        for pid, problem_stat in stats["problems"].items():
            accepted = problem_stat["accepted"]
            attempts = problem_stat["attempts"]
            wrong_attempts = problem_stat["wrong_attempts"]
            accepted_time = problem_stat["accepted_time"]
            if accepted:
                solved += 1
                score += problem_stat["score"]
                total_time += accepted_time or 0
                if is_acm:
                    # ACM/ICPC 罚时：通过用时 + 20 分钟 × 通过前错误提交次数
                    penalty += (accepted_time or 0) + 20 * wrong_attempts
                    # 通过格子显示开赛到通过的时间（分钟，保留两位小数）
                    display = f"{accepted_time:.2f}min"
                else:
                    # OI 格子显示该题得分
                    display = str(problem_stat["score"])
                if last_accepted is None or problem_stat["accepted_timestamp"] > last_accepted:
                    last_accepted = problem_stat["accepted_timestamp"]
            elif is_acm:
                # 做错显示叉，未通过的题目不计入总罚时
                display = "×" if wrong_attempts > 0 else ""
            else:
                # OI 未通过显示 0 分（无提交则留空）
                display = "0" if attempts > 0 else ""
            problem_results[str(pid)] = {
                "accepted": accepted,
                "attempts": attempts,
                "score": problem_stat["score"],
                "accepted_time": accepted_time if accepted else None,
                "wrong_attempts": wrong_attempts,
                "display": display,
            }

        rows.append({
            "user_id": uid,
            "username": stats["user"].username,
            "solved": solved,
            "score": score,
            "penalty": round(penalty, 2),
            "total_time": round(total_time, 2),
            "last_accepted": last_accepted,
            "problem_results": problem_results,
        })

    if is_acm:
        # 先按通过题数，再按罚时，再按总用时
        rows.sort(key=lambda r: (
            -r["solved"],
            r["penalty"],
            r["total_time"],
            r["username"],
        ))
    else:
        # 先按总分，得分相同比较总用时
        rows.sort(key=lambda r: (
            -r["score"],
            r["penalty"],
            r["total_time"],
            r["username"],
        ))

    for index, row in enumerate(rows, start=1):
        row["rank"] = index

    return problems_info, rows, is_acm, problem_stats


class CompetitionRankingAPI(APIView):
    """比赛排行榜接口：支持 ACM 与 OI 两种赛制排名"""

    def get(self, request, competition_id):
        competition = Competition.objects.filter(
            id=competition_id, visible=True
        ).first()
        if competition is None:
            return Response({
                "code": 404,
                "msg": "比赛不存在或不可见",
                "data": None,
            }, status=status.HTTP_404_NOT_FOUND)

        rank_mode = getattr(competition, "rank_display_mode", "") or "realtime"
        if rank_mode == "hidden":
            return Response({
                "code": 403,
                "msg": "该比赛不展示排名",
                "data": None,
            }, status=status.HTTP_403_FORBIDDEN)

        page = int(request.GET.get("page", 1) or 1)
        page_size = int(
            request.GET.get("page_size") or request.GET.get("size") or 20
        )
        if page < 1:
            page = 1
        if page_size < 1:
            page_size = 20

        problems_info, rows, is_acm, _ = collect_competition_rankings(competition)
        rank_frozen = bool(
            rank_mode == "freeze"
            and competition.rank_freeze_time
            and timezone.now() >= competition.rank_freeze_time
        )

        total = len(rows)
        total_pages = (total + page_size - 1) // page_size if total > 0 else 1
        start_index = (page - 1) * page_size
        page_rows = rows[start_index:start_index + page_size]

        return Response({
            "code": 0,
            "msg": "success",
            "data": {
                "rule_type": competition.rule_type,
                "competition": {
                    "id": competition.id,
                    "title": competition.title,
                    "start_time": competition.start_time,
                    "end_time": competition.end_time,
                },
                "rank_display_mode": rank_mode,
                "rank_freeze_time": competition.rank_freeze_time,
                "rank_frozen": rank_frozen,
                "problems": problems_info,
                "rankings": page_rows,
                "top_rankings": [
                    {
                        "rank": row["rank"],
                        "username": row["username"],
                        "solved": row["solved"],
                        "score": row["score"],
                        "penalty": row["penalty"],
                    }
                    for row in rows[:10]
                ],
                "chart_rankings": [
                    {
                        "rank": row["rank"],
                        "username": row["username"],
                        "solved": row["solved"],
                        "score": row["score"],
                        "penalty": row["penalty"],
                    }
                    for row in rows
                ],
                "total": total,
                "total_pages": total_pages,
                "current_page": page,
                "page_size": page_size,
            },
        })


class CompetitionSubmitAPI(APIView):
    """比赛题目提交接口：校验比赛、题目、时间窗口与语言后创建提交并调度判题"""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        code = request.data.get("code")
        language = str(request.data.get("language") or "").strip()
        competition_id = request.data.get("competition_id")
        problem_id = request.data.get("problem_id")

        if not code or not str(code).strip():
            return Response({
                "code": 600,
                "msg": "代码不能为空",
                "data": None,
            }, status=status.HTTP_400_BAD_REQUEST)
        if not competition_id or not problem_id or not language:
            return Response({
                "code": 600,
                "msg": "参数不完整",
                "data": None,
            }, status=status.HTTP_400_BAD_REQUEST)
        if len(code) > 65535:
            return Response({
                "code": 600,
                "msg": "代码长度超出限制",
                "data": None,
            }, status=status.HTTP_400_BAD_REQUEST)

        competition = Competition.objects.filter(
            id=competition_id, visible=True
        ).first()
        if competition is None:
            return Response({
                "code": 404,
                "msg": "比赛不存在或不可见",
                "data": None,
            }, status=status.HTTP_404_NOT_FOUND)

        competition_problem = CompetitionProblem.objects.select_related(
            "problem"
        ).filter(
            competition_id=competition.id,
            problem_id=problem_id,
        ).first()
        if competition_problem is None:
            # 兼容传入题目展示编号 _id 的情况
            display_problem = Problem.objects.filter(_id=str(problem_id)).first()
            if display_problem:
                competition_problem = CompetitionProblem.objects.select_related(
                    "problem"
                ).filter(
                    competition_id=competition.id,
                    problem=display_problem,
                ).first()
        if competition_problem is None:
            return Response({
                "code": 602,
                "msg": "比赛题目不存在",
                "data": None,
            }, status=status.HTTP_404_NOT_FOUND)

        problem = competition_problem.problem
        supported_languages = problem.languages or {}
        if isinstance(supported_languages, dict):
            supported = language in supported_languages
        elif isinstance(supported_languages, (list, tuple)):
            supported = language in supported_languages
        else:
            supported = False
        if not supported:
            return Response({
                "code": 600,
                "msg": "不支持的编程语言",
                "data": None,
            }, status=status.HTTP_400_BAD_REQUEST)

        now = timezone.now()
        if now < competition.start_time:
            return Response({
                "code": 603,
                "msg": "比赛尚未开始，无法提交",
                "data": None,
            }, status=status.HTTP_400_BAD_REQUEST)
        if now > competition.end_time:
            return Response({
                "code": 603,
                "msg": "比赛已结束，无法提交",
                "data": None,
            }, status=status.HTTP_400_BAD_REQUEST)

        submit = Submit.objects.create(
            code=code,
            problem=problem,
            language=language,
            user=request.user,
            status="处理中",
            competition=competition,
        )
        CompetitionProblem.objects.filter(id=competition_problem.id).update(
            submission_number=F("submission_number") + 1
        )

        try:
            from utils.untils import (
                Choise_Judger,
                cache_initial_result,
                process_judge_request,
            )
            judge_servers, available_server = Choise_Judger()
            cache_initial_result(submit)
            if available_server:
                process_judge_request(
                    code,
                    problem.id,
                    language,
                    problem,
                    request.user.username,
                    submit,
                    judge_servers,
                    available_server,
                    competition_id=competition.id,
                )
            else:
                from judger.views import SubmitAPI
                SubmitAPI()._add_to_queue(
                    problem_obj=problem,
                    code=code,
                    language=language,
                    submit=submit,
                )
        except Exception as e:
            submit.status = "提交失败"
            submit.result = {"error": str(e)}
            submit.save(update_fields=["status", "result"])
            return Response({
                "code": 603,
                "msg": f"提交失败：{str(e)}",
                "data": None,
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response({
            "code": 200,
            "msg": "提交成功",
            "data": {"submit_id": submit.id},
        })