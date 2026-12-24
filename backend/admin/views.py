from rest_framework.views import APIView
from rest_framework.response import Response
# Create your views here.


class HomePageAdminView(APIView):

    def get(self, request):


        return Response("Hello, world")

    def post(self, request):

        return Response("Hello, world")


class AnnouncementAdminView(APIView):

    def get(self, request):
        return Response("Hello, world")

    def post(self, request):
        return Response("Hello, world")

    def put(self, request):
        return Response("Hello, world")
    def delete(self, request):
        return Response("Hello, world")



class ProfileAdminView(APIView):
    def get(self, request):
        return Response("Hello, world")

    def post(self, request):
        return Response("Hello, world")

    def put(self, request):
        return Response("Hello, world")

    def delete(self, request):
        return Response("Hello, world")