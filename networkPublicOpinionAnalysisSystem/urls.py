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
from learn import views as learn_views
from system import views as system_views
from system import views_analysis as analysis_views

urlpatterns = [
    url(r'^admin/', admin.site.urls),
    url(r'^index',system_views.index),
    url(r'^search',system_views.search),
    url(r'^showAsLabel',system_views.showAsLabel),
    
    url(r'^sentiment_analysis', analysis_views.sentiment_analysis, name='sentiment_analysis'),
    url(r'^hot_topics', analysis_views.hot_topics, name='hot_topics'),
    url(r'^keyword_cloud', analysis_views.keyword_cloud, name='keyword_cloud'),
    url(r'^hot_news', analysis_views.hot_news_page, name='hot_news'),
    url(r'^sensitive_news', analysis_views.sensitive_news_page, name='sensitive_news'),
    
    url(r'^api/sentiment_analysis', analysis_views.api_sentiment_analysis, name='api_sentiment_analysis'),
    url(r'^api/hot_topics', analysis_views.api_hot_topics, name='api_hot_topics'),
    url(r'^api/keyword_cloud', analysis_views.api_keyword_cloud, name='api_keyword_cloud'),
    url(r'^api/search_by_keyword', analysis_views.api_search_by_keyword, name='api_search_by_keyword'),
]
