#coding=utf-8
from __future__ import unicode_literals

import os
import csv
import re
import math
from collections import defaultdict, Counter
from datetime import datetime, timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.views.decorators.http import require_POST
from django.db.models import Count
from django.utils import timezone
from django.core.paginator import Paginator

from .models import News, Favorite, AlertConfig, AlertRecord
from networkPublicOpinionAnalysisSystem import settings


NEWS_CACHE = None
TFIDF_CACHE = None
NEWS_LIST_CACHE = None


def load_news_data():
    global NEWS_CACHE, NEWS_LIST_CACHE
    if NEWS_CACHE is not None:
        return NEWS_CACHE, NEWS_LIST_CACHE
    
    csv_path = os.path.join(settings.BASE_DIR, 'data', 'roll_news_sina_com_cn.csv')
    if not os.path.exists(csv_path):
        csv_path = os.path.join(settings.BASE_DIR, 'roll_news_sina_com_cn.csv')
    
    news_dict = {}
    news_list = []
    
    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            for idx, row in enumerate(reader):
                if len(row) >= 4:
                    label = row[0].strip()
                    title = row[1].strip()
                    url = row[2].strip()
                    time_str = row[3].strip()
                    
                    try:
                        news_time = datetime.strptime(time_str, '%Y-%m-%d %H:%M')
                    except:
                        news_time = datetime.now()
                    
                    news_item = {
                        'id': idx,
                        'label': label,
                        'title': title,
                        'url': url,
                        'time': news_time,
                        'time_str': time_str,
                    }
                    news_dict[idx] = news_item
                    news_list.append(news_item)
    except Exception as e:
        print("Error loading news data:", e)
    
    news_list.sort(key=lambda x: x['time'], reverse=True)
    NEWS_CACHE = news_dict
    NEWS_LIST_CACHE = news_list
    return news_dict, news_list


def get_news_by_id(news_id):
    news_dict, _ = load_news_data()
    return news_dict.get(int(news_id))


def get_all_labels():
    _, news_list = load_news_data()
    labels = set()
    for news in news_list:
        labels.add(news['label'])
    return sorted(list(labels))


def tokenize(text):
    stopwords = set()
    stopwords_path = os.path.join(settings.BASE_DIR, 'stopword.txt')
    if os.path.exists(stopwords_path):
        with open(stopwords_path, 'r', encoding='utf-8') as f:
            for line in f:
                stopwords.add(line.strip())
    
    words = re.findall(r'[\u4e00-\u9fa5]+|[a-zA-Z]+', text)
    return [w for w in words if w not in stopwords and len(w) > 1]


def build_tfidf():
    global TFIDF_CACHE
    if TFIDF_CACHE is not None:
        return TFIDF_CACHE
    
    _, news_list = load_news_data()
    doc_count = len(news_list)
    
    doc_word_counts = []
    word_doc_count = defaultdict(int)
    
    for news in news_list:
        words = tokenize(news['title'])
        word_count = Counter(words)
        doc_word_counts.append(word_count)
        for word in word_count:
            word_doc_count[word] += 1
    
    idf = {}
    for word, count in word_doc_count.items():
        idf[word] = math.log(doc_count / (count + 1))
    
    tfidf_vectors = []
    for i, word_count in enumerate(doc_word_counts):
        tfidf = {}
        total_words = sum(word_count.values())
        for word, count in word_count.items():
            tf = count / total_words if total_words > 0 else 0
            tfidf[word] = tf * idf.get(word, 0)
        tfidf_vectors.append(tfidf)
    
    TFIDF_CACHE = (tfidf_vectors, idf)
    return TFIDF_CACHE


def cosine_similarity(vec1, vec2):
    if not vec1 or not vec2:
        return 0.0
    
    common_words = set(vec1.keys()) & set(vec2.keys())
    dot_product = sum(vec1[w] * vec2[w] for w in common_words)
    
    norm1 = math.sqrt(sum(v * v for v in vec1.values()))
    norm2 = math.sqrt(sum(v * v for v in vec2.values()))
    
    if norm1 == 0 or norm2 == 0:
        return 0.0
    
    return dot_product / (norm1 * norm2)


def find_similar_news(news_id, top_n=5):
    tfidf_vectors, _ = build_tfidf()
    _, news_list = load_news_data()
    
    news_id = int(news_id)
    if news_id >= len(tfidf_vectors):
        return []
    
    target_vec = tfidf_vectors[news_id]
    similarities = []
    
    for i, vec in enumerate(tfidf_vectors):
        if i != news_id:
            sim = cosine_similarity(target_vec, vec)
            if sim > 0:
                similarities.append((i, sim))
    
    similarities.sort(key=lambda x: x[1], reverse=True)
    
    result = []
    for idx, sim in similarities[:top_n]:
        if idx < len(news_list):
            news_item = news_list[idx].copy()
            news_item['similarity'] = round(sim * 100, 2)
            result.append(news_item)
    
    return result


def cluster_news(n_clusters=5):
    tfidf_vectors, _ = build_tfidf()
    _, news_list = load_news_data()
    
    if not tfidf_vectors or len(tfidf_vectors) < n_clusters:
        return []
    
    import random
    n_news = len(tfidf_vectors)
    sample_size = min(200, n_news)
    sample_indices = random.sample(range(n_news), sample_size)
    
    centroids = random.sample(sample_indices, n_clusters)
    centroid_vecs = [tfidf_vectors[i] for i in centroids]
    
    for _ in range(10):
        clusters = defaultdict(list)
        
        for idx in sample_indices:
            vec = tfidf_vectors[idx]
            max_sim = -1
            best_cluster = 0
            for c_idx, c_vec in enumerate(centroid_vecs):
                sim = cosine_similarity(vec, c_vec)
                if sim > max_sim:
                    max_sim = sim
                    best_cluster = c_idx
            clusters[best_cluster].append(idx)
        
        for c_idx in range(n_clusters):
            if clusters[c_idx]:
                first_idx = clusters[c_idx][0]
                centroid_vecs[c_idx] = tfidf_vectors[first_idx]
    
    result = []
    for c_idx in range(n_clusters):
        cluster_news = []
        for idx in clusters[c_idx][:10]:
            if idx < len(news_list):
                cluster_news.append(news_list[idx])
        if cluster_news:
            result.append({
                'cluster_id': c_idx,
                'news_count': len(clusters[c_idx]),
                'sample_news': cluster_news,
                'representative': cluster_news[0]['title'][:20] + '...' if cluster_news else ''
            })
    
    return result


def get_time_series_data(period='day', label=None):
    _, news_list = load_news_data()
    
    if label and label != 'all':
        news_list = [n for n in news_list if n['label'] == label]
    
    time_counts = defaultdict(int)
    
    for news in news_list:
        news_time = news['time']
        if period == 'day':
            key = news_time.strftime('%Y-%m-%d')
        elif period == 'week':
            week_start = news_time - timedelta(days=news_time.weekday())
            key = week_start.strftime('%Y-%m-%d')
        elif period == 'month':
            key = news_time.strftime('%Y-%m')
        else:
            key = news_time.strftime('%Y-%m-%d')
        
        time_counts[key] += 1
    
    sorted_items = sorted(time_counts.items(), key=lambda x: x[0])
    return [{'date': k, 'count': v} for k, v in sorted_items]


def get_label_time_comparison():
    _, news_list = load_news_data()
    labels = get_all_labels()
    
    label_data = {}
    for label in labels:
        daily_counts = defaultdict(int)
        for news in news_list:
            if news['label'] == label:
                day = news['time'].strftime('%Y-%m-%d')
                daily_counts[day] += 1
        sorted_dates = sorted(daily_counts.items(), key=lambda x: x[0])
        label_data[label] = [{'date': k, 'count': v} for k, v in sorted_dates]
    
    return label_data


def check_alert_conditions(user):
    active_configs = AlertConfig.objects.filter(user=user, is_active=True)
    
    for config in active_configs:
        _, news_list = load_news_data()
        
        matching_news = []
        for news in news_list:
            if config.keyword.lower() in news['title'].lower():
                matching_news.append(news)
        
        if config.alert_type in ['keyword', 'both']:
            if len(matching_news) >= config.volume_threshold:
                existing = AlertRecord.objects.filter(
                    user=user,
                    keyword=config.keyword,
                    created_at__gte=timezone.now() - timedelta(hours=1)
                ).exists()
                
                if not existing:
                    level = 'high' if len(matching_news) >= config.volume_threshold * 2 else 'medium'
                    AlertRecord.objects.create(
                        user=user,
                        alert_config=config,
                        alert_type='keyword',
                        keyword=config.keyword,
                        level=level,
                        message=u'关键词"%s"相关新闻达到%d条，超过阈值%d条' % (
                            config.keyword, len(matching_news), config.volume_threshold
                        ),
                        news_count=len(matching_news),
                        is_read=False
                    )
    
    return True


def index(request):
    _, news_list = load_news_data()
    labels = get_all_labels()
    
    recent_news = news_list[:20]
    
    label_counts = defaultdict(int)
    for news in news_list:
        label_counts[news['label']] += 1
    
    label_stats = [{'label': k, 'count': v} for k, v in sorted(label_counts.items(), key=lambda x: -x[1])]
    
    unread_alerts = 0
    if request.user.is_authenticated:
        unread_alerts = AlertRecord.objects.filter(user=request.user, is_read=False).count()
    
    context = {
        'recent_news': recent_news,
        'labels': labels,
        'label_stats': label_stats,
        'total_news': len(news_list),
        'unread_alerts': unread_alerts,
    }
    return render(request, 'system/index.html', context)


def search(request):
    _, news_list = load_news_data()
    labels = get_all_labels()
    
    query = request.GET.get('q', '')
    label_filter = request.GET.get('label', '')
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    
    results = news_list
    
    if query:
        results = [n for n in results if query.lower() in n['title'].lower()]
    
    if label_filter and label_filter != 'all':
        results = [n for n in results if n['label'] == label_filter]
    
    if date_from:
        try:
            from_date = datetime.strptime(date_from, '%Y-%m-%d')
            results = [n for n in results if n['time'].date() >= from_date.date()]
        except:
            pass
    
    if date_to:
        try:
            to_date = datetime.strptime(date_to, '%Y-%m-%d')
            results = [n for n in results if n['time'].date() <= to_date.date()]
        except:
            pass
    
    paginator = Paginator(results, 20)
    page = request.GET.get('page', 1)
    try:
        page_results = paginator.page(page)
    except:
        page_results = paginator.page(1)
    
    context = {
        'results': page_results,
        'query': query,
        'label_filter': label_filter,
        'date_from': date_from,
        'date_to': date_to,
        'labels': labels,
        'total_count': len(results),
    }
    return render(request, 'system/search.html', context)


def showAsLabel(request):
    label = request.GET.get('myLabel', '')
    _, news_list = load_news_data()
    
    results = [n for n in news_list if n['label'] == label]
    
    paginator = Paginator(results, 20)
    page = request.GET.get('page', 1)
    try:
        page_results = paginator.page(page)
    except:
        page_results = paginator.page(1)
    
    context = {
        'label': label,
        'results': page_results,
        'total_count': len(results),
    }
    return render(request, 'system/showAsLabel.html', context)


def news_detail(request, news_id):
    news_item = get_news_by_id(news_id)
    
    if not news_item:
        return render(request, 'system/404.html', status=404)
    
    similar_news = find_similar_news(news_id, top_n=5)
    
    is_favorite = False
    if request.user.is_authenticated:
        is_favorite = Favorite.objects.filter(
            user=request.user,
            news_url=news_item['url']
        ).exists()
    
    context = {
        'news': news_item,
        'similar_news': similar_news,
        'is_favorite': is_favorite,
    }
    return render(request, 'system/news_detail.html', context)


def time_series(request):
    period = request.GET.get('period', 'day')
    label = request.GET.get('label', 'all')
    labels = get_all_labels()
    
    daily_data = get_time_series_data('day', label)
    weekly_data = get_time_series_data('week', label)
    monthly_data = get_time_series_data('month', label)
    
    label_comparison = get_label_time_comparison()
    
    def get_max_count(data_list):
        if not data_list:
            return 1
        return max([item['count'] for item in data_list])
    
    daily_max = get_max_count(daily_data)
    weekly_max = get_max_count(weekly_data)
    monthly_max = get_max_count(monthly_data)
    
    context = {
        'period': period,
        'label': label,
        'labels': labels,
        'daily_data': daily_data,
        'weekly_data': weekly_data,
        'monthly_data': monthly_data,
        'label_comparison': label_comparison,
        'daily_max': daily_max,
        'weekly_max': weekly_max,
        'monthly_max': monthly_max,
    }
    return render(request, 'system/time_series.html', context)


def similar_news_view(request):
    news_id = request.GET.get('news_id', None)
    labels = get_all_labels()
    
    similar_list = []
    current_news = None
    clusters = []
    
    if news_id:
        current_news = get_news_by_id(news_id)
        if current_news:
            similar_list = find_similar_news(news_id, top_n=10)
    
    clusters = cluster_news(n_clusters=5)
    
    context = {
        'current_news': current_news,
        'similar_list': similar_list,
        'clusters': clusters,
        'labels': labels,
    }
    return render(request, 'system/similar_news.html', context)


@login_required
def favorite_list(request):
    favorites = Favorite.objects.filter(user=request.user).order_by('-created_at')
    
    paginator = Paginator(favorites, 20)
    page = request.GET.get('page', 1)
    try:
        page_favorites = paginator.page(page)
    except:
        page_favorites = paginator.page(1)
    
    context = {
        'favorites': page_favorites,
        'total_count': favorites.count(),
    }
    return render(request, 'system/favorite_list.html', context)


@login_required
@require_POST
def add_favorite(request):
    news_id = request.POST.get('news_id')
    news_item = get_news_by_id(news_id)
    
    if not news_item:
        return JsonResponse({'success': False, 'message': '新闻不存在'})
    
    existing = Favorite.objects.filter(
        user=request.user,
        news_url=news_item['url']
    ).exists()
    
    if existing:
        return JsonResponse({'success': False, 'message': '已收藏'})
    
    Favorite.objects.create(
        user=request.user,
        news_title=news_item['title'],
        news_url=news_item['url'],
        news_label=news_item['label'],
        news_time=news_item['time'],
    )
    
    return JsonResponse({'success': True, 'message': '收藏成功'})


@login_required
@require_POST
def remove_favorite(request):
    favorite_id = request.POST.get('favorite_id')
    news_url = request.POST.get('news_url')
    
    try:
        if favorite_id:
            favorite = Favorite.objects.get(id=favorite_id, user=request.user)
            favorite.delete()
        elif news_url:
            Favorite.objects.filter(user=request.user, news_url=news_url).delete()
        return JsonResponse({'success': True, 'message': '取消收藏成功'})
    except Favorite.DoesNotExist:
        return JsonResponse({'success': False, 'message': '收藏不存在'})


@login_required
def alert_config(request):
    if request.method == 'POST':
        keyword = request.POST.get('keyword', '').strip()
        alert_type = request.POST.get('alert_type', 'keyword')
        volume_threshold = int(request.POST.get('volume_threshold', 10))
        
        if keyword:
            AlertConfig.objects.create(
                user=request.user,
                keyword=keyword,
                alert_type=alert_type,
                volume_threshold=volume_threshold,
            )
        return redirect('alert_config')
    
    configs = AlertConfig.objects.filter(user=request.user).order_by('-created_at')
    
    check_alert_conditions(request.user)
    
    unread_alerts = AlertRecord.objects.filter(user=request.user, is_read=False).order_by('-created_at')
    recent_alerts = AlertRecord.objects.filter(user=request.user).order_by('-created_at')[:50]
    
    context = {
        'configs': configs,
        'unread_alerts': unread_alerts,
        'recent_alerts': recent_alerts,
        'unread_count': unread_alerts.count(),
    }
    return render(request, 'system/alert_config.html', context)


@login_required
@require_POST
def toggle_alert_config(request):
    config_id = request.POST.get('config_id')
    try:
        config = AlertConfig.objects.get(id=config_id, user=request.user)
        config.is_active = not config.is_active
        config.save()
        return JsonResponse({'success': True, 'is_active': config.is_active})
    except AlertConfig.DoesNotExist:
        return JsonResponse({'success': False, 'message': '配置不存在'})


@login_required
@require_POST
def delete_alert_config(request):
    config_id = request.POST.get('config_id')
    try:
        config = AlertConfig.objects.get(id=config_id, user=request.user)
        config.delete()
        return JsonResponse({'success': True})
    except AlertConfig.DoesNotExist:
        return JsonResponse({'success': False, 'message': '配置不存在'})


@login_required
@require_POST
def mark_alert_read(request):
    alert_id = request.POST.get('alert_id')
    try:
        alert = AlertRecord.objects.get(id=alert_id, user=request.user)
        alert.is_read = True
        alert.save()
        return JsonResponse({'success': True})
    except AlertRecord.DoesNotExist:
        return JsonResponse({'success': False})


def user_login(request):
    if request.user.is_authenticated:
        return redirect('index')
    
    error_message = ''
    if request.method == 'POST':
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        
        user = authenticate(username=username, password=password)
        if user is not None:
            login(request, user)
            next_url = request.GET.get('next', '/index/')
            return redirect(next_url)
        else:
            error_message = '用户名或密码错误'
    
    context = {
        'error_message': error_message,
    }
    return render(request, 'system/login.html', context)


def user_logout(request):
    logout(request)
    return redirect('index')
