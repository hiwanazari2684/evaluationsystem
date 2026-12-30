from rest_framework.routers import DefaultRouter

from projects.views import *    
router=DefaultRouter()
router.register(r'projects',ProjectViewSet,basename="projects")
router.register(r'membership',ProjectMembershipViewSet,basename="membership")
urlpatterns=router.urls