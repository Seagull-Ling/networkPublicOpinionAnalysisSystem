#coding=utf-8
from __future__ import unicode_literals

from django.db import models
from django.contrib.auth.models import User

class News(models.Model):
    label = models.CharField(max_length=50, verbose_name='分类标签')
    title = models.CharField(max_length=500, verbose_name='标题')
    url = models.URLField(max_length=500, verbose_name='链接')
    time = models.DateTimeField(verbose_name='发布时间')
    content = models.TextField(blank=True, null=True, verbose_name='内容')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='导入时间')
    
    class Meta:
        verbose_name = '新闻'
        verbose_name_plural = '新闻列表'
        ordering = ['-time']
    
    def __unicode__(self):
        return self.title

class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用户')
    news = models.ForeignKey(News, on_delete=models.CASCADE, verbose_name='新闻', null=True, blank=True)
    news_title = models.CharField(max_length=500, verbose_name='新闻标题')
    news_url = models.URLField(max_length=500, verbose_name='新闻链接')
    news_label = models.CharField(max_length=50, verbose_name='新闻分类')
    news_time = models.DateTimeField(verbose_name='新闻发布时间')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='收藏时间')
    
    class Meta:
        verbose_name = '收藏'
        verbose_name_plural = '收藏列表'
        unique_together = ['user', 'news_url']
        ordering = ['-created_at']
    
    def __unicode__(self):
        return u'%s - %s' % (self.user.username, self.news_title)

class AlertConfig(models.Model):
    ALERT_TYPE_CHOICES = (
        ('keyword', '关键词预警'),
        ('volume', '新闻量异常'),
        ('both', '关键词+新闻量'),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用户')
    keyword = models.CharField(max_length=100, verbose_name='敏感关键词')
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPE_CHOICES, default='keyword', verbose_name='预警类型')
    volume_threshold = models.IntegerField(default=10, verbose_name='新闻量阈值')
    is_active = models.BooleanField(default=True, verbose_name='是否启用')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        verbose_name = '预警配置'
        verbose_name_plural = '预警配置列表'
        ordering = ['-created_at']
    
    def __unicode__(self):
        return u'%s - %s' % (self.user.username, self.keyword)

class AlertRecord(models.Model):
    ALERT_LEVEL_CHOICES = (
        ('low', '低'),
        ('medium', '中'),
        ('high', '高'),
    )
    
    ALERT_TYPE_CHOICES = (
        ('keyword', '关键词预警'),
        ('volume', '新闻量异常'),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用户')
    alert_config = models.ForeignKey(AlertConfig, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='预警配置')
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPE_CHOICES, default='keyword', verbose_name='预警类型')
    keyword = models.CharField(max_length=100, verbose_name='关键词')
    level = models.CharField(max_length=10, choices=ALERT_LEVEL_CHOICES, default='medium', verbose_name='预警级别')
    message = models.TextField(verbose_name='预警消息')
    news_count = models.IntegerField(default=0, verbose_name='相关新闻数量')
    is_read = models.BooleanField(default=False, verbose_name='是否已读')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='预警时间')
    
    class Meta:
        verbose_name = '预警记录'
        verbose_name_plural = '预警记录列表'
        ordering = ['-created_at']
    
    def __unicode__(self):
        return u'%s - %s - %s' % (self.user.username, self.keyword, self.created_at)
