
from rest_framework.routers import DefaultRouter
from academics.views import *
router=DefaultRouter()
router.register('terms',AcademicTerViewSet,basename='term')
router.register('course',CourseViewSet,basename='course')
router.register('class',ClassCourseViewSet,basename='class')
router.register('enrollment',CourseEnrollmentViewSet,basename='enrollment')
urlpatterns = router.urls
