"""networkPublicOpinionAnalysisSystem URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/1.9/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  url(r'^$', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  url(r'^$', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.conf.urls import url, include
    2. Add a URL to urlpatterns:  url(r'^blog/', include('blog.urls'))
"""
from django.conf.urls import url
from django.contrib import admin
from system import views as system_views

urlpatterns = [
    url(r'^admin/', admin.site.urls),
    url(r'^$', system_views.index, name='index'),
    url(r'^index/$', system_views.index, name='index'),
    
    url(r'^search/$', system_views.search, name='search'),
    url(r'^showAsLabel/$', system_views.showAsLabel, name='showAsLabel'),
    url(r'^news/(?P<news_id>\d+)/$', system_views.news_detail, name='news_detail'),
    
    url(r'^time-series/$', system_views.time_series, name='time_series'),
    
    url(r'^similar-news/$', system_views.similar_news_view, name='similar_news'),
    
    url(r'^favorites/$', system_views.favorite_list, name='favorite_list'),
    url(r'^favorites/add/$', system_views.add_favorite, name='add_favorite'),
    url(r'^favorites/remove/$', system_views.remove_favorite, name='remove_favorite'),
    
    url(r'^alerts/$', system_views.alert_config, name='alert_config'),
    url(r'^alerts/toggle/$', system_views.toggle_alert_config, name='toggle_alert_config'),
    url(r'^alerts/delete/$', system_views.delete_alert_config, name='delete_alert_config'),
    url(r'^alerts/mark-read/$', system_views.mark_alert_read, name='mark_alert_read'),
    
    url(r'^login/$', system_views.user_login, name='login'),
    url(r'^logout/$', system_views.user_logout, name='logout'),
]
