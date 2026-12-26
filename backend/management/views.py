from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from rest_framework.views import APIView
from rest_framework.response import Response
# Create your views here.
from home.models import Announcement
from management.serializers import AnnouncementAdminViewAPI as AnnouncementAdminViewSerializer
class HomePageAdminViewAPI(APIView):

    def get(self, request):


        return Response({"code": 200, "msg": "success", "data": "Hello, world"})

    def post(self, request):

        return Response({"code": 200, "msg": "success", "data": "Hello, world"})


class AnnouncementAdminViewAPI(APIView):

    def get(self, request):

        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('size', 10))
        announcements = Announcement.objects.all()
        paginator = Paginator(announcements, page_size)
        current_page = paginator.page(page)
        serializer = AnnouncementAdminViewSerializer(current_page.object_list, many=True)
        return Response({
            "code": 200,
            "msg": "success",
            "data": {
                "announcements": serializer.data,
                "total": paginator.count,
                "total_pages": paginator.num_pages,
                "current_page": current_page.number,
                "page_size": page_size,
            }
        })

    def post(self, request):
        return Response({"code": 200, "msg": "success", "data": "Hello, world"})

    def put(self, request):
        
        return Response({"code": 200, "msg": "success", "data": "Hello, world"})
    def delete(self, request):
        return Response({"code": 200, "msg": "success", "data": "Hello, world"})



class ProfileAdminView(APIView):
    def get(self, request):
        return Response({"code": 200, "msg": "success", "data": "Hello, world"})

    def post(self, request):
        return Response({"code": 200, "msg": "success", "data": "Hello, world"})

    def put(self, request):
        return Response({"code": 200, "msg": "success", "data": "Hello, world"})

    def delete(self, request):
        return Response({"code": 200, "msg": "success", "data": "Hello, world"})