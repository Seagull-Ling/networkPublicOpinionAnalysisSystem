#coding=utf-8
"""分析模块视图：情感分析、热点话题追踪、关键词词云"""

from django.shortcuts import render
from django.http import JsonResponse
import json
import os

from .analysis_tools import NewsAnalyzer, load_news_from_csv

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEWS_CSV_PATH = os.path.join(BASE_DIR, 'data', 'roll_news_sina_com_cn.csv')

analyzer = NewsAnalyzer()
news_list = load_news_from_csv(NEWS_CSV_PATH)

def sentiment_analysis(request):
    """情感分析页面"""
    sentiment_stats = {'positive': 0, 'negative': 0, 'neutral': 0}
    sentiment_news = []
    
    for news in news_list[:100]:
        title = news.get('title', '')
        sentiment_result = analyzer.analyze_news_sentiment(title)
        sentiment = sentiment_result['sentiment']
        sentiment_stats[sentiment] += 1
        
        sentiment_news.append({
            'title': title,
            'time': news.get('time', ''),
            'label': news.get('label', ''),
            'url': news.get('url', ''),
            'sentiment': sentiment,
            'sentiment_score': round(sentiment_result['score'], 2)
        })
    
    sentiment_trend = analyzer.analyze_sentiment_trend(news_list)
    
    total = sum(sentiment_stats.values())
    if total > 0:
        sentiment_ratios = {
            'positive': round(sentiment_stats['positive'] * 100.0 / total, 2),
            'negative': round(sentiment_stats['negative'] * 100.0 / total, 2),
            'neutral': round(sentiment_stats['neutral'] * 100.0 / total, 2)
        }
    else:
        sentiment_ratios = {'positive': 0, 'negative': 0, 'neutral': 0}
    
    context = {
        'sentiment_stats': sentiment_stats,
        'sentiment_ratios': sentiment_ratios,
        'sentiment_news': sentiment_news[:50],
        'sentiment_trend': json.dumps(sentiment_trend, ensure_ascii=False)
    }
    
    return render(request, 'system/sentiment_analysis.html', context)

def hot_topics(request):
    """热点话题追踪页面"""
    label = request.GET.get('label', '')
    topN = int(request.GET.get('topN', 20))
    
    filtered_news = news_list
    if label:
        filtered_news = [n for n in news_list if n.get('label') == label]
    
    topics = analyzer.detect_topics(filtered_news, topN=topN)
    
    hot_news = analyzer.get_hot_news(filtered_news, topN=20)
    
    labels = set([n.get('label', '') for n in news_list if n.get('label')])
    
    context = {
        'topics': topics,
        'topics_json': json.dumps(topics, ensure_ascii=False),
        'hot_news': hot_news,
        'labels': sorted(labels),
        'current_label': label
    }
    
    return render(request, 'system/hot_topics.html', context)

def keyword_cloud(request):
    """关键词词云展示页面"""
    label = request.GET.get('label', '')
    topN = int(request.GET.get('topN', 100))
    
    filtered_news = news_list
    if label:
        filtered_news = [n for n in news_list if n.get('label') == label]
    
    word_cloud_data = analyzer.generate_word_cloud_data(filtered_news, topN=topN, by_label=False)
    
    label_cloud_data = analyzer.generate_word_cloud_data(news_list, topN=50, by_label=True)
    
    labels = set([n.get('label', '') for n in news_list if n.get('label')])
    
    context = {
        'word_cloud_data': json.dumps(word_cloud_data['words'], ensure_ascii=False),
        'label_cloud_data': json.dumps(label_cloud_data, ensure_ascii=False),
        'labels': sorted(labels),
        'current_label': label,
        'total_count': word_cloud_data['count']
    }
    
    return render(request, 'system/keyword_cloud.html', context)

def hot_news_page(request):
    """热门舆情页面（增强版，包含情感分析）"""
    label = request.GET.get('label', '')
    topN = int(request.GET.get('topN', 30))
    
    filtered_news = news_list
    if label:
        filtered_news = [n for n in news_list if n.get('label') == label]
    
    hot_news = analyzer.get_hot_news(filtered_news, topN=topN)
    
    sentiment_stats = {'positive': 0, 'negative': 0, 'neutral': 0}
    
    for news in hot_news:
        sentiment_result = analyzer.analyze_news_sentiment(news['title'])
        news['sentiment'] = sentiment_result['sentiment']
        news['sentiment_score'] = round(sentiment_result['score'], 2)
        sentiment_stats[news['sentiment']] += 1
    
    labels = set([n.get('label', '') for n in news_list if n.get('label')])
    
    context = {
        'hot_news': hot_news,
        'hot_news_json': json.dumps(hot_news, ensure_ascii=False),
        'labels': sorted(labels),
        'current_label': label,
        'sentiment_stats': sentiment_stats,
        'total_count': len(hot_news)
    }
    
    return render(request, 'system/hot_news.html', context)

def sensitive_news_page(request):
    """敏感舆情页面（增强版，基于情感分析）"""
    label = request.GET.get('label', '')
    threshold = float(request.GET.get('threshold', -0.5))
    
    filtered_news = news_list
    if label:
        filtered_news = [n for n in news_list if n.get('label') == label]
    
    sensitive_news = analyzer.get_sensitive_news(filtered_news, threshold=threshold)
    
    high_risk = 0
    medium_risk = 0
    for news in sensitive_news:
        score = news.get('sentiment_score', 0)
        if score <= -1.0:
            high_risk += 1
        elif score >= -1.0 and score < -0.5:
            medium_risk += 1
    
    labels = set([n.get('label', '') for n in news_list if n.get('label')])
    
    context = {
        'sensitive_news': sensitive_news[:50],
        'sensitive_news_json': json.dumps(sensitive_news[:50], ensure_ascii=False),
        'labels': sorted(labels),
        'current_label': label,
        'threshold': threshold,
        'total_count': len(sensitive_news[:50]),
        'high_risk_count': high_risk,
        'medium_risk_count': medium_risk
    }
    
    return render(request, 'system/sensitive_news.html', context)

def api_sentiment_analysis(request):
    """API: 情感分析"""
    if request.method == 'POST':
        text = request.POST.get('text', '')
        if text:
            result = analyzer.analyze_news_sentiment(text)
            return JsonResponse(result)
    return JsonResponse({'error': 'Invalid request'}, status=400)

def api_hot_topics(request):
    """API: 获取热点话题"""
    label = request.GET.get('label', '')
    topN = int(request.GET.get('topN', 20))
    
    filtered_news = news_list
    if label:
        filtered_news = [n for n in news_list if n.get('label') == label]
    
    topics = analyzer.detect_topics(filtered_news, topN=topN)
    
    return JsonResponse({'topics': topics})

def api_keyword_cloud(request):
    """API: 获取词云数据"""
    label = request.GET.get('label', '')
    topN = int(request.GET.get('topN', 100))
    by_label = request.GET.get('by_label', 'false').lower() == 'true'
    
    filtered_news = news_list
    if label:
        filtered_news = [n for n in news_list if n.get('label') == label]
    
    word_cloud_data = analyzer.generate_word_cloud_data(filtered_news, topN=topN, by_label=by_label)
    
    return JsonResponse(word_cloud_data)

def api_search_by_keyword(request):
    """API: 按关键词搜索新闻"""
    keyword = request.GET.get('keyword', '')
    if not keyword:
        return JsonResponse({'error': 'Keyword required'}, status=400)
    
    results = []
    for news in news_list:
        title = news.get('title', '')
        if keyword in title:
            sentiment_result = analyzer.analyze_news_sentiment(title)
            results.append({
                'title': title,
                'time': news.get('time', ''),
                'label': news.get('label', ''),
                'url': news.get('url', ''),
                'sentiment': sentiment_result['sentiment'],
                'sentiment_score': round(sentiment_result['score'], 2)
            })
    
    return JsonResponse({'results': results[:50]})
