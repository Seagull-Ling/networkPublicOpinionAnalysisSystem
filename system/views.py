#coding=utf-8
from django.shortcuts import render
import os
import csv

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEWS_CSV_PATH = os.path.join(BASE_DIR, 'data', 'roll_news_sina_com_cn.csv')

def load_news_from_csv():
    """从CSV文件加载新闻数据"""
    news_list = []
    try:
        with open(NEWS_CSV_PATH, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            for row in reader:
                if len(row) >= 4:
                    news_list.append({
                        'label': row[0].strip(),
                        'title': row[1].strip(),
                        'url': row[2].strip(),
                        'time': row[3].strip()
                    })
    except Exception as e:
        print(f"加载CSV文件失败: {e}")
    return news_list

def convertDfToList(DataFrame):
    """将 DataFrame 转换为 List（保留旧接口）"""
    return []

def index(request):
    """系统首页，显示最新新闻"""
    news_list = load_news_from_csv()
    
    news_list_sorted = sorted(news_list, key=lambda x: x['time'], reverse=True)
    
    sinaNewsList = news_list_sorted[:20]
    
    return render(request, 'system/index.html', {'sinaNewsList': sinaNewsList})

def search(request):
    """按查询条件返回结果"""
    news_list = load_news_from_csv()
    resultList = []
    
    if request.method == 'POST':
        label = request.POST.get('label', '')
        kw = request.POST.get('kw', '')
        time = request.POST.get('time', '')
        
        for news in news_list:
            match = True
            if label and news['label'] != label:
                match = False
            if kw and kw not in news['title']:
                match = False
            if time and time not in news['time']:
                match = False
            if match:
                resultList.append(news)
    
    return render(request, 'system/search.html', {'resultList': resultList})

def showAsLabel(request):
    """按标签显示新闻"""
    news_list = load_news_from_csv()
    
    label = request.GET.get('myLabel', '')
    
    resultList = []
    if label:
        resultList = [news for news in news_list if news['label'] == label]
    
    return render(request, 'system/showAsLabel.html', {'resultList': resultList})

def showWebsitesCrawled(request):
    """显示抓取的所有网站"""
    return render(request, {'resultList': []})

def dataUpdate(request):
    """开启爬虫，实时抓取数据，更新数据源"""
    return render(request, 'system/index.html', {'sinaNewsList': []})

def textPredict(request):
    """文本聚类，热度预测"""
    return render(request, {'resultList': []})

def getSensitiveNews(request):
    """查询敏感信息"""
    return render(request, 'system/index.html', {'sinaNewsList': []})

def predictTextHotDegree(request):
    """文本热度预测"""
    return render(request, 'system/index.html', {'sinaNewsList': []})
