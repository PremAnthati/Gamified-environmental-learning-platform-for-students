from django.contrib.auth import get_user_model
from django.db.models import Sum
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import mixins, serializers, viewsets
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response

from classrooms.permissions import classrooms_for

from .models import Achievement, Badge, PointsTransaction
from .serializers import BadgeSerializer, PointsSerializer, RankSerializer
from .services import LEVEL_POINTS


class RankFilter(serializers.Serializer):
    classroom = serializers.IntegerField(
        required=False, min_value=1, max_value=2**63 - 1
    )


class LeaderboardView(GenericAPIView):
    queryset = get_user_model().objects.none()
    serializer_class = RankSerializer

    @extend_schema(
        parameters=[OpenApiParameter("classroom", int)],
        responses=RankSerializer(many=True),
    )
    def get(self, request):
        query = RankFilter(data=request.query_params)
        query.is_valid(raise_exception=True)
        users = get_user_model().objects.filter(is_active=True)
        room_id = query.validated_data.get("classroom")
        if room_id is not None:
            room = get_object_or_404(classrooms_for(request.user), pk=room_id)
            users = users.filter(classrooms=room)
        else:
            users = users.filter(
                account__show_on_leaderboard=True, account__verified_at__isnull=False
            )
        ranking = users.annotate(
            points=Sum("points_transactions__points", default=0)
        ).filter(points__gt=0)
        page = self.paginate_queryset(
            ranking.values("username", "points").order_by("-points", "id")
        )
        start = self.paginator.page.start_index()
        for rank, row in enumerate(page, start=start):
            row.update(rank=rank, level=1 + row["points"] // LEVEL_POINTS)
        return self.get_paginated_response(RankSerializer(page, many=True).data)


class BadgeView(GenericAPIView):
    queryset = Badge.objects.none()
    serializer_class = BadgeSerializer

    @extend_schema(responses=BadgeSerializer(many=True))
    def get(self, request):
        achievements = dict(
            Achievement.objects.filter(student=request.user).values_list(
                "badge_id", "earned_at"
            )
        )
        badges = Badge.objects.all()
        for badge in badges:
            badge.earned_at = achievements.get(badge.pk)
        return Response(BadgeSerializer(badges, many=True).data)


class PointsViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    queryset = PointsTransaction.objects.none()
    serializer_class = PointsSerializer

    def get_queryset(self):
        return PointsTransaction.objects.filter(student=self.request.user).order_by(
            "-earned_at", "-id"
        )
