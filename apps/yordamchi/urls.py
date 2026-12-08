from django.urls import path

from .views import UstaHaqidaView, UstalarniQidirView

urlpatterns = [
    path('ustalarni-qidir/', UstalarniQidirView.as_view(), name='yordamchi-ustalarni-qidir'),
    path('ustalar/<int:usta_id>/', UstaHaqidaView.as_view(), name='yordamchi-usta-haqida'),
]
