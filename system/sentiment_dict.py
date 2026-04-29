#coding=utf-8
"""情感词典模块"""

positive_words = [
    u'好', u'棒', u'优秀', u'出色', u'精彩', u'成功', u'胜利', u'进步',
    u'增长', u'上涨', u'盈利', u'获利', u'收益', u'回报', u'提升', u'提高',
    u'领先', u'夺冠', u'冠军', u'第一', u'创新', u'突破', u'超越', u'领先',
    u'积极', u'正面', u'乐观', u'看好', u'支持', u'赞同', u'认可', u'肯定',
    u'赞美', u'表扬', u'称赞', u'好评', u'推荐', u'满意', u'高兴', u'开心',
    u'快乐', u'幸福', u'健康', u'安全', u'稳定', u'繁荣', u'发展', u'振兴',
    u'崛起', u'复兴', u'辉煌', u'伟大', u'完美', u'最佳', u'顶级', u'一流',
    u'强势', u'强劲', u'有力', u'有力', u'高效', u'优质', u'精品', u'杰作',
    u'奇迹', u'传奇', u'神话', u'英雄', u'偶像', u'明星', u'巨星', u'天王',
    u'天后', u'女神', u'男神', u'天才', u'神童', u'高手', u'大师', u'专家',
    u'权威', u'泰斗', u'鼻祖', u'创始人', u'领袖', u'领导人', u'先锋', u'先驱',
    u'开拓者', u'创新者', u'改革者', u'推动者', u'贡献者', u'功臣', u'英雄',
    u'模范', u'榜样', u'表率', u'典范', u'楷模', u'标杆', u'旗帜', u'灯塔'
]

negative_words = [
    u'差', u'坏', u'糟糕', u'恶劣', u'差劲', u'失败', u'失利', u'退步',
    u'下降', u'下跌', u'亏损', u'损失', u'减少', u'降低', u'下滑', u'缩水',
    u'落后', u'失利', u'输球', u'淘汰', u'出局', u'危机', u'风险', u'问题',
    u'麻烦', u'困难', u'挑战', u'压力', u'困境', u'逆境', u'低谷', u'低迷',
    u'疲软', u'疲软', u'疲软', u'负面', u'消极', u'悲观', u'看空', u'反对',
    u'拒绝', u'否定', u'质疑', u'批评', u'指责', u'谴责', u'攻击', u'诽谤',
    u'谣言', u'丑闻', u'黑幕', u'腐败', u'贪污', u'受贿', u'贿赂', u'犯罪',
    u'违法', u'违规', u'违纪', u'事故', u'灾难', u'悲剧', u'惨案', u'惨剧',
    u'惨案', u'惨案', u'死亡', u'伤亡', u'受伤', u'患病', u'疫情', u'病毒',
    u'流感', u'癌症', u'心脏病', u'高血压', u'糖尿病', u'慢性病', u'传染病',
    u'疫情', u'疫情', u'疫情', u'冲突', u'战争', u'暴力', u'恐怖', u'袭击',
    u'爆炸', u'枪击', u'绑架', u'抢劫', u'盗窃', u'诈骗', u'欺诈', u'造假',
    u'假冒', u'伪劣', u'不合格', u'缺陷', u'瑕疵', u'问题', u'隐患', u'风险'
]

degree_words = {
    u'最': 2.0,
    u'极': 2.0,
    u'非常': 1.8,
    u'特别': 1.8,
    u'相当': 1.6,
    u'很': 1.5,
    u'太': 1.5,
    u'真': 1.5,
    u'好': 1.5,
    u'比较': 1.3,
    u'较': 1.2,
    u'稍微': 1.1,
    u'略': 1.1,
    u'有点': 1.1
}

negative_adverbs = [
    u'不', u'没', u'无', u'未', u'非', u'否', u'别', u'莫', u'勿', u'毋'
]

def analyze_sentiment(text):
    """
    分析文本情感倾向
    返回: (情感倾向, 情感得分)
    情感倾向: 'positive', 'negative', 'neutral'
    """
    if not text:
        return ('neutral', 0.0)
    
    score = 0.0
    word_count = 0
    
    for word in positive_words:
        count = text.count(word)
        if count > 0:
            score += count * 1.0
            word_count += count
    
    for word in negative_words:
        count = text.count(word)
        if count > 0:
            score -= count * 1.0
            word_count += count
    
    for adverb in negative_adverbs:
        adverb_positions = []
        pos = 0
        while True:
            idx = text.find(adverb, pos)
            if idx == -1:
                break
            adverb_positions.append(idx)
            pos = idx + 1
        
        for adverb_pos in adverb_positions:
            window_end = min(adverb_pos + 10, len(text))
            window_text = text[adverb_pos:window_end]
            
            for word in positive_words:
                if word in window_text:
                    score -= 2.0
            
            for word in negative_words:
                if word in window_text:
                    score += 2.0
    
    for degree_word, multiplier in degree_words.items():
        degree_positions = []
        pos = 0
        while True:
            idx = text.find(degree_word, pos)
            if idx == -1:
                break
            degree_positions.append(idx)
            pos = idx + 1
        
        for degree_pos in degree_positions:
            window_end = min(degree_pos + 10, len(text))
            window_text = text[degree_pos:window_end]
            
            for word in positive_words:
                if word in window_text:
                    score *= multiplier
            
            for word in negative_words:
                if word in window_text:
                    score *= multiplier
    
    if score > 0.5:
        sentiment = 'positive'
    elif score < -0.5:
        sentiment = 'negative'
    else:
        sentiment = 'neutral'
    
    return (sentiment, score)
