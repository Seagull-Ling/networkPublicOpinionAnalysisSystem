#coding=utf-8
"""分析工具模块：情感分析、关键词提取、话题检测"""

import re
from collections import Counter, defaultdict

try:
    import jieba
    import jieba.analyse
    JIEBA_AVAILABLE = True
except ImportError:
    JIEBA_AVAILABLE = False

from .sentiment_dict import analyze_sentiment, positive_words, negative_words


class SimpleTokenizer:
    """简单分词器（当 jieba 不可用时使用）"""
    
    def __init__(self):
        self.common_words = self._get_common_words()
    
    def _get_common_words(self):
        """获取常见中文词汇用于简单分词"""
        return [
            u'中国', u'美国', u'俄罗斯', u'日本', u'韩国', u'朝鲜', u'伊朗', u'伊拉克',
            u'北京', u'上海', u'广州', u'深圳', u'香港', u'台湾', u'澳门',
            u'体育', u'娱乐', u'财经', u'科技', u'军事', u'社会', u'国内', u'国际',
            u'足球', u'篮球', u'比赛', u'联赛', u'冠军', u'球队', u'球员', u'教练',
            u'电影', u'明星', u'歌手', u'音乐', u'演唱会', u'电视剧', u'节目',
            u'经济', u'市场', u'企业', u'公司', u'股票', u'投资', u'金融', u'银行',
            u'政府', u'政策', u'改革', u'发展', u'建设', u'项目', u'工程',
            u'新闻', u'报道', u'记者', u'媒体', u'采访',
            u'事故', u'灾难', u'疫情', u'病毒', u'感染', u'死亡', u'受伤',
            u'成功', u'失败', u'胜利', u'失利', u'夺冠', u'晋级', u'淘汰',
            u'增长', u'下降', u'上涨', u'下跌', u'增加', u'减少',
            u'新', u'年', u'月', u'日', u'今天', u'明天', u'昨天',
            u'第一', u'第二', u'第三', u'最新', u'首次',
            u'宣布', u'表示', u'称', u'说', u'认为', u'指出',
            u'将', u'已', u'被', u'把', u'让', u'给',
            u'的', u'了', u'是', u'在', u'我', u'有', u'和', u'就',
            u'不', u'人', u'都', u'一', u'一个', u'上', u'也', u'很',
            u'到', u'说', u'要', u'去', u'你', u'会', u'着', u'没有'
        ]
    
    def cut(self, text):
        """简单分词方法"""
        if not text:
            return []
        
        words = []
        
        for word in self.common_words:
            if word in text:
                words.append(word)
        
        if len(words) < 3:
            for i in range(len(text) - 1):
                two_char = text[i:i+2]
                if re.match(u'[\u4e00-\u9fa5]{2}', two_char):
                    words.append(two_char)
        
        return list(set(words))
    
    def extract_tags(self, text, topK=10, withWeight=False):
        """简单关键词提取"""
        words = self.cut(text)
        
        word_scores = {}
        for word in words:
            if len(word) >= 2:
                score = text.count(word) + len(word) * 0.5
                word_scores[word] = score
        
        sorted_words = sorted(word_scores.items(), key=lambda x: x[1], reverse=True)[:topK]
        
        if withWeight:
            return sorted_words
        return [word for word, score in sorted_words]
    
    def textrank(self, text, topK=10, withWeight=False):
        """简单 TextRank 模拟"""
        return self.extract_tags(text, topK, withWeight)


class NewsAnalyzer:
    """新闻分析器"""
    
    def __init__(self, stopwords_path=None):
        self.stopwords = set()
        if stopwords_path:
            self._load_stopwords(stopwords_path)
        else:
            self._load_default_stopwords()
        
        if not JIEBA_AVAILABLE:
            self.simple_tokenizer = SimpleTokenizer()
    
    def _load_stopwords(self, path):
        """加载停用词"""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                for line in f:
                    word = line.strip()
                    if word:
                        self.stopwords.add(word)
        except:
            self._load_default_stopwords()
    
    def _load_default_stopwords(self):
        """加载默认停用词"""
        default_stopwords = [
            u'的', u'了', u'是', u'在', u'我', u'有', u'和', u'就',
            u'不', u'人', u'都', u'一', u'一个', u'上', u'也', u'很',
            u'到', u'说', u'要', u'去', u'你', u'会', u'着', u'没有',
            u'看', u'好', u'自己', u'这', u'那', u'他', u'她', u'它',
            u'们', u'这个', u'那个', u'什么', u'怎么', u'为什么', u'哪',
            u'些', u'啊', u'吧', u'呢', u'吗', u'呀', u'哦', u'嗯',
            u'将', u'已', u'被', u'把', u'让', u'给', u'向', u'对',
            u'于', u'等', u'中', u'大', u'小', u'多', u'少', u'又',
            u'还', u'或', u'而', u'与', u'及', u'并', u'但', u'可',
            u'却', u'因', u'为', u'以', u'所', u'从', u'由', u'当',
            u'比', u'如', u'若', u'即', u'及', u'乃', u'且', u'曾',
            u'仍', u'再', u'更', u'最', u'太', u'极', u'其', u'之',
            u'每', u'各', u'该', u'本', u'此', u'些', u'者', u'所'
        ]
        self.stopwords = set(default_stopwords)
    
    def tokenize(self, text):
        """分词"""
        if not text:
            return []
        
        if JIEBA_AVAILABLE:
            words = jieba.cut(text)
            return [word for word in words if word not in self.stopwords and len(word) > 1]
        else:
            words = self.simple_tokenizer.cut(text)
            return [word for word in words if word not in self.stopwords and len(word) > 1]
    
    def extract_keywords(self, text, topK=10):
        """
        提取关键词
        使用 TF-IDF 算法（或简单方法）
        """
        if not text:
            return []
        
        if JIEBA_AVAILABLE:
            keywords = jieba.analyse.extract_tags(text, topK=topK, withWeight=True)
            return [{'word': word, 'weight': weight} for word, weight in keywords]
        else:
            keywords = self.simple_tokenizer.extract_tags(text, topK=topK, withWeight=True)
            return [{'word': word, 'weight': weight} for word, weight in keywords]
    
    def extract_keywords_textrank(self, text, topK=10):
        """
        使用 TextRank 算法提取关键词
        """
        if not text:
            return []
        
        if JIEBA_AVAILABLE:
            keywords = jieba.analyse.textrank(text, topK=topK, withWeight=True)
            return [{'word': word, 'weight': weight} for word, weight in keywords]
        else:
            keywords = self.simple_tokenizer.textrank(text, topK=topK, withWeight=True)
            return [{'word': word, 'weight': weight} for word, weight in keywords]
    
    def analyze_news_sentiment(self, title, content=None):
        """
        分析新闻情感
        返回: {'sentiment': 'positive'|'negative'|'neutral', 'score': float}
        """
        text = title
        if content:
            text = title + ' ' + content
        
        sentiment, score = analyze_sentiment(text)
        
        return {
            'sentiment': sentiment,
            'score': score,
            'title': title
        }
    
    def detect_topics(self, news_list, topN=20):
        """
        从新闻列表中检测热门话题
        news_list: [{'title': '...', 'time': '...', 'label': '...'}, ...]
        返回: 按热度排序的话题列表
        """
        all_keywords = Counter()
        topic_time_distribution = defaultdict(lambda: defaultdict(int))
        topic_news = defaultdict(list)
        
        for news in news_list:
            title = news.get('title', '')
            time_str = news.get('time', '')
            label = news.get('label', '')
            
            keywords = self.extract_keywords(title, topK=5)
            
            time_key = self._parse_time_to_day(time_str)
            
            for kw in keywords:
                word = kw['word']
                all_keywords[word] += 1
                if time_key:
                    topic_time_distribution[word][time_key] += 1
                topic_news[word].append({
                    'title': title,
                    'time': time_str,
                    'label': label,
                    'url': news.get('url', '')
                })
        
        topics = []
        for word, count in all_keywords.most_common(topN):
            time_dist = sorted(topic_time_distribution[word].items())
            related_news = topic_news[word][:10]
            
            time_dist_list = [{'time': t, 'count': c} for t, c in time_dist]
            start_time = time_dist_list[0]['time'] if time_dist_list else None
            end_time = time_dist_list[-1]['time'] if time_dist_list else None
            
            topics.append({
                'topic': word,
                'hotness': count,
                'time_distribution': time_dist_list,
                'start_time': start_time,
                'end_time': end_time,
                'related_news': related_news
            })
        
        return topics
    
    def _parse_time_to_day(self, time_str):
        """将时间字符串解析为日期（用于时间分布统计）"""
        if not time_str:
            return None
        
        try:
            match = re.match(r'(\d{4}-\d{2}-\d{2})', time_str)
            if match:
                return match.group(1)
        except:
            pass
        return None
    
    def analyze_sentiment_trend(self, news_list):
        """
        分析情感趋势
        返回: 按时间分组的情感统计
        """
        time_sentiment = defaultdict(lambda: {'positive': 0, 'negative': 0, 'neutral': 0, 'total': 0})
        
        for news in news_list:
            title = news.get('title', '')
            time_str = news.get('time', '')
            
            time_key = self._parse_time_to_day(time_str)
            if not time_key:
                continue
            
            sentiment_result = self.analyze_news_sentiment(title)
            sentiment = sentiment_result['sentiment']
            
            time_sentiment[time_key][sentiment] += 1
            time_sentiment[time_key]['total'] += 1
        
        trend = []
        for time_key in sorted(time_sentiment.keys()):
            stats = time_sentiment[time_key]
            total = stats['total'] if stats['total'] > 0 else 1
            
            trend.append({
                'time': time_key,
                'positive': stats['positive'],
                'negative': stats['negative'],
                'neutral': stats['neutral'],
                'positive_ratio': round(stats['positive'] * 100.0 / total, 2),
                'negative_ratio': round(stats['negative'] * 100.0 / total, 2),
                'neutral_ratio': round(stats['neutral'] * 100.0 / total, 2)
            })
        
        return trend
    
    def generate_word_cloud_data(self, news_list, topN=100, by_label=False):
        """
        生成词云数据
        by_label: 是否按标签分类
        """
        if by_label:
            label_keywords = defaultdict(Counter)
            label_count = defaultdict(int)
            
            for news in news_list:
                title = news.get('title', '')
                label = news.get('label', '其他')
                
                keywords = self.extract_keywords(title, topK=10)
                for kw in keywords:
                    label_keywords[label][kw['word']] += kw['weight']
                label_count[label] += 1
            
            result = {}
            for label, counter in label_keywords.items():
                word_list = [{'word': word, 'weight': weight} for word, weight in counter.most_common(topN)]
                result[label] = {
                    'words': word_list,
                    'count': label_count[label]
                }
            return result
        else:
            all_keywords = Counter()
            
            for news in news_list:
                title = news.get('title', '')
                keywords = self.extract_keywords(title, topK=10)
                for kw in keywords:
                    all_keywords[kw['word']] += kw['weight']
            
            word_list = [{'word': word, 'weight': weight} for word, weight in all_keywords.most_common(topN)]
            return {'words': word_list, 'count': len(news_list)}
    
    def get_sensitive_news(self, news_list, threshold=-1.0):
        """
        获取敏感新闻（负面情感较强的新闻）
        """
        sensitive_news = []
        
        for news in news_list:
            title = news.get('title', '')
            sentiment_result = self.analyze_news_sentiment(title)
            
            if sentiment_result['score'] <= threshold:
                sensitive_news.append({
                    'title': title,
                    'time': news.get('time', ''),
                    'label': news.get('label', ''),
                    'url': news.get('url', ''),
                    'sentiment': sentiment_result['sentiment'],
                    'sentiment_score': sentiment_result['score']
                })
        
        return sorted(sensitive_news, key=lambda x: x['sentiment_score'])
    
    def get_hot_news(self, news_list, topN=20):
        """
        获取热门新闻（简单热度评分）
        这里使用关键词热度作为热度指标
        """
        news_with_hotness = []
        
        for news in news_list:
            title = news.get('title', '')
            keywords = self.extract_keywords(title, topK=5)
            
            hotness = sum(kw['weight'] for kw in keywords) if keywords else 0
            
            news_with_hotness.append({
                'title': title,
                'time': news.get('time', ''),
                'label': news.get('label', ''),
                'url': news.get('url', ''),
                'hotness': hotness,
                'keywords': [kw['word'] for kw in keywords]
            })
        
        return sorted(news_with_hotness, key=lambda x: x['hotness'], reverse=True)[:topN]


def load_news_from_csv(csv_path):
    """
    从CSV文件加载新闻数据
    CSV格式: label,title,url,time
    """
    import csv
    
    news_list = []
    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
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
