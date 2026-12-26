import functools
from rest_framework import status
from rest_framework.response import Response


def validate_serializer(serializer):
    """
    @validate_serializer(TestSerializer)
    def post(self, request):
        return self.success(request.data)
    """
    def validate(view_method):
        @functools.wraps(view_method)
        def handle(*args, **kwargs):
            self = args[0]
            request = args[1]
            s = serializer(data=request.data)
            if s.is_valid():
                validated_data = s.validated_data
                request.serializer = s
                return view_method(*args, validated=validated_data, **kwargs)
            return Response({
                'code': 400,
                'msg': '语义有误',
                'data': s.errors,
            }, status=status.HTTP_400_BAD_REQUEST)

        return handle

    return validate
