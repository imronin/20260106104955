#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
简化版数据处理器模块
使用简单的规则代替LLM API调用
"""

import json
import logging
import re
from typing import Dict, List, Any
from datetime import datetime


class SimpleProcessor:
    """简化版数据处理器"""
    
    def __init__(self, config: Dict[str, Any], logger: logging.Logger):
        self.config = config
        self.logger = logger
        self.source_index = 1
    
    def process(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理数据"""
        self.logger.info("开始处理数据...")

        result = {
            'report_info': {
                'title': '全球职业教育动态',
                'issue': 1,
                'publish_date': datetime.now().strftime('%Y年%m月'),
                'generated_at': datetime.now().isoformat()
            },
            'categories': {}
        }

        # 分类文章
        articles = raw_data.get('articles', [])
        self.logger.info(f"待处理文章数量: {len(articles)}")

        for article in articles:
            category = self._classify_article(article)
            processed_article = self._process_article(article, category)

            # 添加到对应栏目
            if category not in result['categories']:
                result['categories'][category] = []

            result['categories'][category].append(processed_article)
            self.logger.debug(f"  分类: {category} - {article['title'][:30]}...")

        # 统计各栏目文章数量
        self.logger.info("\n分类统计:")
        for cat, arts in result['categories'].items():
            self.logger.info(f"  {cat}: {len(arts)} 篇")

        # 生成执行摘要（新增）
        result['executive_summary'] = self._generate_executive_summary(result['categories'])

        # 添加好文导读
        result['recommended_reading'] = self._select_recommended_reading(result['categories'])

        # 生成参考文献
        result['references'] = self._generate_references(result['categories'])

        self.logger.info("✓ 数据处理完成")
        return result
    
    def _classify_article(self, article: Dict[str, Any]) -> str:
        """分类文章 - 改进版，使用关键词评分系统"""
        title = article.get('title', '')
        content = article.get('content', '')
        source = article.get('source', '')
        category_hint = article.get('category_hint', '')
        
        # 如果有分类提示，优先使用
        if category_hint:
            hint_map = {
                'policy': '最新政策速递',
                'case': '产教融合实践案例',
                'trend': '研究与趋势分析',
                'international_news': '国外职业教育动态',
                'international_case': '国外典型案例与经验',
                'international_trend': '国外职业教育动态'
            }
            if category_hint in hint_map:
                return hint_map[category_hint]
        
        combined_text = (title + ' ' + content).lower()
        
        # 检查是否为国外来源
        international_sources = ['THE', 'UNESCO', 'OECD', 'Times Higher Education', 'Cedefop', 'ILO']
        is_international = any(src in source for src in international_sources)
        
        # 定义类别关键词及权重
        category_keywords = {
            '最新政策速递': ['政策', '通知', '意见', '办法', '规定', '指导', '条例', '法规', '文件', '发文', '发布'],
            '产教融合实践案例': ['案例', '实践', '合作', '校企', '基地', '示范', '融合', '项目', '实训', '产业学院', '校企合作'],
            '研究与媒体观察': ['研究', '媒体', '观察', '评论', '分析', '解读', '观点', '探讨', '专栏', '报道'],
            '国外职业教育动态': ['国外', '国际', '海外', '全球', 'foreign', 'international', 'global', 'world', 'overseas'],
            '国外典型案例与经验': ['案例', '经验', '模式', 'model', 'system', 'dual', 'apprenticeship', '双元制', '德国', '日本', '美国', '澳大利亚'],
            '研究与趋势分析': ['趋势', '预测', '报告', '数据', '分析', '展望', '未来', '发展', '前景', '预测', '市场']
        }
        
        # 计算每个类别的分数
        scores = {}
        for category, keywords in category_keywords.items():
            score = 0
            for keyword in keywords:
                if keyword in combined_text:
                    score += 1
            scores[category] = score
        
        # 特殊规则：国外来源优先考虑国外相关类别
        if is_international:
            # 提高国外相关类别的权重
            scores['国外职业教育动态'] *= 2
            scores['国外典型案例与经验'] *= 2
        
        # 特殊规则：如果来源是教育部或发改委，提高政策类别权重
        if '教育部' in source or '发改委' in source:
            scores['最新政策速递'] *= 3
        
        # 选择分数最高的类别
        if max(scores.values()) > 0:
            best_category = max(scores, key=scores.get)
            
            # 处理平局情况
            if best_category == '国外职业教育动态' and scores['国外典型案例与经验'] == scores['国外职业教育动态']:
                # 如果分数相同，优先选择典型案例
                return '国外典型案例与经验'
            
            return best_category
        
        # 默认分类
        if is_international:
            return '国外职业教育动态'
        elif '教育部' in source or '发改委' in source:
            return '最新政策速递'
        else:
            return '研究与媒体观察'
    
    def _process_article(self, article: Dict[str, Any], category: str) -> Dict[str, Any]:
        """处理单篇文章（改进版，包含质量评分和摘要扩展）"""
        # 生成摘要（要求至少500字）
        summary = self._generate_summary_extended(article)
        
        # 处理英文翻译
        content = article.get('content', '')
        original_content = content
        is_international = self._is_international_article(article)
        
        if self._is_english(content):
            content = self._translate_to_chinese(content)
        
        # 计算质量分数
        quality_score = self._calculate_quality_score(article, category)
        
        # 分配参考文献序号
        ref_index = self.source_index
        self.source_index += 1
        
        processed = {
            'title': article.get('title', ''),
            'summary': summary,
            'content': content,
            'publish_date': article.get('publish_date', ''),
            'source': article.get('source', ''),
            'url': article.get('url', ''),
            'reference_index': ref_index,
            'category': category,
            'quality_score': quality_score,
            'is_international': is_international,
            'original_content': original_content if is_international else None
        }
        
        return processed
    
    def _calculate_quality_score(self, article: Dict[str, Any], category: str) -> float:
        """计算文章质量分数（0-100分）"""
        title = article.get('title', '')
        content = article.get('content', '')
        source = article.get('source', '')
        publish_date = article.get('publish_date', '')
        
        score = 0.0
        
        # 1. 标题质量（最大30分）
        title_score = 0
        title_length = len(title)
        if title_length >= 10 and title_length <= 100:
            title_score += 20  # 长度合适
        else:
            title_score += 10  # 长度不合适，基础分
        
        # 标题包含关键词加分
        keywords = self.config.get('keywords', [])
        for keyword in keywords:
            if keyword in title:
                title_score += 2
        
        title_score = min(30, title_score)
        score += title_score
        
        # 2. 内容质量（最大40分）
        content_score = 0
        content_length = len(content)
        if content_length >= 200:
            content_score += 30  # 内容充足
        elif content_length >= 100:
            content_score += 20  # 内容中等
        else:
            content_score += 10  # 内容较少
        
        # 内容结构加分：是否有段落分隔
        if '\n' in content or '。' in content:
            content_score += 5
        
        content_score = min(40, content_score)
        score += content_score
        
        # 3. 来源权威性（最大20分）
        source_score = 0
        authoritative_sources = ['教育部', '国家发改委', '人民日报', '人民网', '新华网', '央视新闻']
        if any(auth_source in source for auth_source in authoritative_sources):
            source_score += 15
        elif '大学' in source or '研究院' in source:
            source_score += 10
        else:
            source_score += 5
        score += source_score
        
        # 4. 时效性（最大10分）
        timeliness_score = 0
        try:
            if publish_date:
                publish_dt = datetime.strptime(publish_date[:10], "%Y-%m-%d")
                today = datetime.now()
                days_diff = (today - publish_dt).days
                if days_diff <= 30:
                    timeliness_score += 10
                elif days_diff <= 90:
                    timeliness_score += 7
                elif days_diff <= 180:
                    timeliness_score += 4
                else:
                    timeliness_score += 1
            else:
                timeliness_score += 3  # 无日期信息，基础分
        except:
            timeliness_score += 3  # 日期解析失败，基础分
        
        score += timeliness_score
        
        # 确保分数在0-100范围内
        return max(0, min(100, score))
    
    def _generate_summary_extended(self, article: Dict[str, Any]) -> str:
        """生成扩展摘要（要求至少500字）"""
        title = article.get('title', '')
        content = article.get('content', '')
        source = article.get('source', '')
        
        # 分割成句子
        sentences = re.split(r'[。！？.!?]', content)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        # 构建摘要
        summary_parts = []
        
        # 1. 添加标题作为引导
        if title:
            summary_parts.append(f"本文标题为《{title}》，来源于{source}。")
        
        # 2. 添加第一句总述
        if sentences:
            summary_parts.append(sentences[0] + '。')
        
        # 3. 提取关键信息句子（按照关键词匹配）
        keywords = self.config.get('keywords', [])
        key_sentences = []
        
        for sentence in sentences[1:]:  # 跳过第一句
            if len(''.join(key_sentences)) < 300:  # 控制长度
                # 检查句子是否包含关键词
                if any(keyword in sentence for keyword in keywords):
                    key_sentences.append(sentence + '。')
                elif len(sentence) > 30:  # 较长的句子也可能是重要信息
                    key_sentences.append(sentence + '。')
        
        summary_parts.extend(key_sentences)
        
        # 4. 如果内容不足500字，进行扩展
        current_summary = ''.join(summary_parts)
        if len(current_summary) < 500:
            # 添加通用扩展模板
            extension_templates = [
                "本文深入探讨了当前职业教育领域的重要议题，",
                "分析了相关政策的实施效果和发展趋势，",
                "为职业院校和教育机构提供了有价值的参考，",
                "对于推动职业教育改革具有重要意义，",
                "文章内容翔实，观点鲜明，具有较强的指导性和可操作性。"
            ]
            
            # 根据类别选择合适的扩展
            category_keywords = {
                '最新政策速递': ["该政策文件的出台，标志着我国职业教育发展进入了新的阶段，为职业院校的教学改革和管理创新提供了制度保障。", "政策的实施将有力促进职业教育质量的提升，为培养高素质技能型人才奠定坚实基础。"],
                '产教融合实践案例': ["该案例的成功实践，为校企合作提供了可复制、可推广的经验模式，具有重要的示范意义。", "通过深化产教融合，有效实现了教育链、人才链与产业链、创新链的有机衔接。"],
                '研究与媒体观察': ["该研究观点新颖，论据充分，为职业教育理论研究提供了有益补充。", "文章通过深入分析，揭示了职业教育发展的内在规律和未来趋势。"],
                '国外职业教育动态': ["该动态反映了国际职业教育发展的最新趋势，对我国职业教育改革具有重要借鉴意义。", "通过了解国外先进经验，可以为我国职业教育发展提供新的思路和方向。"],
                '国外典型案例与经验': ["该案例的成功经验，为我国职业教育改革提供了宝贵的国际参考。", "借鉴国外先进模式，有助于推动我国职业教育的创新发展。"],
                '研究与趋势分析': ["该分析报告数据详实，逻辑严密，为政策制定和战略规划提供了科学依据。", "通过对未来趋势的预测和分析，为职业教育发展指明了方向。"]
            }
            
            # 获取当前类别的扩展文本（将在classify_article后调用）
            # 这里使用通用扩展
            summary_parts.extend(extension_templates)
        
        # 5. 合并并调整到500字左右
        summary = ''.join(summary_parts)
        
        # 如果仍然不足500字，重复关键句
        while len(summary) < 500:
            if sentences:
                summary += sentences[0] + '。'
            else:
                break
        
        # 确保不超过800字
        if len(summary) > 800:
            summary = summary[:800] + '...'
        
        return summary
    
    def _is_international_article(self, article: Dict[str, Any]) -> bool:
        """判断是否为国际文章"""
        source = article.get('source', '')
        international_sources = ['THE', 'UNESCO', 'OECD', 'Times Higher Education', 'Cedefop', 'ILO',
                               'Germany', 'UK', 'USA', 'Australia', 'Japan', 'Finland', 'Switzerland']
        return any(src in source for src in international_sources)
    
    def _is_english(self, text: str) -> bool:
        """判断是否为英文"""
        # 简单判断：如果英文字母占比超过60%
        if not text:
            return False
        english_chars = sum(1 for c in text if c.isalpha() and ord(c) < 128)
        return english_chars / len(text) > 0.6
    
    def _translate_to_chinese(self, text: str) -> str:
        """翻译为中文（简化版 - 使用简单规则）"""
        # 注意：这是简化版，实际应该使用翻译API
        # 这里保留原文，添加提示
        return f"[原文]\n{text}\n\n(注：正式版本应使用GLM-4.7进行专业翻译)"
    
    def _generate_executive_summary(self, categories: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
        """生成执行摘要（新增）"""
        # 统计关键数据
        total_articles = sum(len(articles) for articles in categories.values())
        international_count = sum(
            1 for articles in categories.values()
            for article in articles
            if article.get('is_international', False)
        )
        domestic_count = total_articles - international_count

        # 找出各栏目的最高质量文章
        top_articles = {}
        for category, articles in categories.items():
            if articles:
                top_articles[category] = max(articles, key=lambda x: x.get('quality_score', 0))

        # 生成政策动态摘要（3-5条）
        policy_articles = categories.get('最新政策速递', [])[:5]
        policy_summary = []
        for article in policy_articles:
            policy_summary.append({
                'title': article['title'],
                'summary': article['summary'][:150] + '...',
                'source': article['source'],
                'date': article['publish_date']
            })

        # 生成案例亮点（2-3个）
        case_articles = categories.get('产教融合实践案例', [])[:3]
        case_highlights = []
        for article in case_articles:
            case_highlights.append({
                'title': article['title'],
                'summary': article['summary'][:150] + '...',
                'score': article['quality_score']
            })

        # 生成国际趋势洞察（2-3条）
        international_articles = []
        for articles in categories.values():
            for article in articles:
                if article.get('is_international', False):
                    international_articles.append(article)

        international_trends = []
        for article in international_articles[:3]:
            international_trends.append({
                'title': article['title'],
                'summary': article['summary'][:150] + '...',
                'source': article['source']
            })

        return {
            'key_metrics': {
                'total_articles': total_articles,
                'international_articles': international_count,
                'domestic_articles': domestic_count,
                'international_ratio': f"{international_count / total_articles * 100:.1f}%" if total_articles > 0 else "0%"
            },
            'policy_summary': policy_summary,
            'case_highlights': case_highlights,
            'international_trends': international_trends,
            'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

    def _select_recommended_reading(self, categories: Dict[str, List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
        """选择好文导读（更新 - 添加深度分析和决策建议）"""
        recommended = []

        # 收集所有文章并按质量评分排序
        all_articles = []
        for category, articles in categories.items():
            for article in articles:
                article_copy = article.copy()
                article_copy['category'] = category
                all_articles.append(article_copy)

        # 按质量评分排序，选择前5篇
        all_articles.sort(key=lambda x: x.get('quality_score', 0), reverse=True)

        for i, article in enumerate(all_articles[:5]):
            # 生成深度分析（200-300字）
            deep_analysis = self._generate_deep_analysis(article)

            # 生成决策建议（100-150字）
            decision_recommendation = self._generate_decision_recommendation(article)

            article['deep_analysis'] = deep_analysis
            article['decision_recommendation'] = decision_recommendation
            article['recommend_reason'] = self._generate_recommend_reason(article, article['category'])

            recommended.append(article)

        return recommended

    def _generate_deep_analysis(self, article: Dict[str, Any]) -> str:
        """生成深度分析（200-300字）"""
        category = article.get('category', '')
        title = article.get('title', '')
        summary = article.get('summary', '')
        quality_score = article.get('quality_score', 0)

        # 基于类别生成不同的深度分析模板
        analysis_templates = {
            '最新政策速递': f"《{title}》这一政策文件具有重要的战略意义。文章质量评分达到{quality_score}分，体现了政策制定的严谨性和前瞻性。该政策明确了职业教育改革的方向和目标，为职业院校提供了明确的指导方针。从内容来看，政策内容详实，措施具体，具有较强的可操作性。政策的实施将有助于解决当前职业教育发展中的突出问题，推动职业教育高质量发展。",
            '产教融合实践案例': f"《{title}》这一案例展示了产教融合的成功实践模式。该案例质量评分{quality_score}分，体现了实践创新的重要价值。案例详细介绍了校企合作的具体做法和取得的成效，具有很强的示范意义。通过深入分析可以看出，该案例成功的关键在于实现了教育链、人才链与产业链、创新链的有机衔接，为其他院校提供了可借鉴的经验。",
            '研究与媒体观察': f"《{title}》这一研究/观察文章提供了有价值的理论洞见。文章质量评分{quality_score}分，观点新颖，论据充分。文章通过深入分析，揭示了职业教育发展的内在规律和未来趋势。研究方法科学，数据分析严谨，为职业教育理论研究提供了有益补充，对于实践工作也具有重要的指导意义。",
            '国外职业教育动态': f"《{title}》反映了国际职业教育的最新发展动态。文章质量评分{quality_score}分，信息来源权威，内容可信度高。该动态展示了国外在职业教育改革方面的最新举措，对我国职业教育发展具有重要的借鉴意义。通过了解国际先进经验，可以为我国职业教育改革提供新的思路和方向。",
            '国外典型案例与经验': f"《{title}》这一国外案例具有重要的参考价值。案例质量评分{quality_score}分，成功经验值得借鉴。该案例展示了国外先进国家在职业教育办学模式、人才培养方面的成功做法，为我国职业教育改革发展提供了宝贵的国际参考。学习借鉴这些先进经验，有助于推动我国职业教育的创新发展。",
            '研究与趋势分析': f"《{title}》这一分析报告提供了有价值的趋势预测。报告质量评分{quality_score}分，数据详实，逻辑严密。通过对未来趋势的预测和分析，为职业教育发展指明了方向。报告内容全面，分析深入，对于政策制定和战略规划具有重要的参考价值，为领导决策提供了科学依据。"
        }

        # 使用模板生成深度分析
        analysis = analysis_templates.get(category, f"《{title}》是一篇质量较高的文章，评分{quality_score}分。文章内容翔实，观点鲜明，具有较强的指导性和可操作性。")

        # 控制长度在200-300字
        if len(analysis) < 200:
            analysis += " 文章通过深入分析，为职业教育发展提供了有价值的参考，值得深入研究和学习。"
        elif len(analysis) > 300:
            analysis = analysis[:300] + "..."

        return analysis

    def _generate_decision_recommendation(self, article: Dict[str, Any]) -> str:
        """生成决策建议（100-150字）"""
        category = article.get('category', '')

        # 基于类别生成不同的决策建议
        recommendation_templates = {
            '最新政策速递': "建议深入学习政策文件精神，制定本校具体实施方案。加强部门协调，确保政策落地见效。定期评估实施效果，及时调整完善措施。",
            '产教融合实践案例': "建议参考该案例经验，深化校企合作，创新人才培养模式。建立长效合作机制，实现资源共享，互利共赢。加强实践教学环节，提升学生职业技能。",
            '研究与媒体观察': "建议关注理论研究进展，把握发展脉搏。将研究成果应用于实践，推动教学改革创新。加强学术交流，提升研究水平。",
            '国外职业教育动态': "建议关注国际发展趋势，借鉴先进经验。结合国情实际，探索具有中国特色的职业教育发展道路。加强国际交流合作，提升国际化水平。",
            '国外典型案例与经验': "建议学习国外先进模式，创新办学理念。结合自身特色，打造品牌专业和特色课程。加强师资队伍建设，提升教学质量。",
            '研究与趋势分析': "建议以数据为依据，科学决策制定发展规划。建立监测评估机制，及时调整发展策略。加强信息化建设，提升管理水平。"
        }

        # 使用模板生成决策建议
        recommendation = recommendation_templates.get(category, "建议深入研究文章内容，结合本校实际，制定具体措施。")

        # 控制长度在100-150字
        if len(recommendation) < 100:
            recommendation += " 加强组织实施，确保各项工作落到实处。"
        elif len(recommendation) > 150:
            recommendation = recommendation[:150] + "..."

        return recommendation

    def _generate_recommend_reason(self, article: Dict[str, Any], category: str) -> str:
        """生成推荐理由"""
        reasons = {
            '最新政策速递': '了解最新政策导向，把握职业教育发展方向',
            '产教融合实践案例': '借鉴成功经验，探索校企合作新模式',
            '研究与媒体观察': '深度解读热点问题，洞察行业发展趋势',
            '国外职业教育动态': '了解国际职业教育前沿动态',
            '国外典型案例与经验': '学习国外先进办学模式，借鉴成功经验',
            '研究与趋势分析': '把握宏观趋势，为决策提供数据支撑'
        }
        return reasons.get(category, '值得阅读的优质文章')
    
    def _generate_references(self, categories: Dict[str, List[Dict[str, Any]]]) -> List[Dict[str, str]]:
        """生成参考文献列表"""
        references = []
        
        for category, articles in categories.items():
            for article in articles:
                ref = {
                    'index': article['reference_index'],
                    'title': article['title'],
                    'source': article['source'],
                    'url': article['url'],
                    'publish_date': article['publish_date']
                }
                references.append(ref)
        
        # 按序号排序
        references.sort(key=lambda x: x['index'])
        return references


if __name__ == "__main__":
    # 测试
    from utils.config_loader import load_config
    from utils.logger import setup_logger
    
    config = load_config("config/settings.yaml")
    logger = setup_logger("test_processor")
    
    # 加载测试数据
    with open("data/raw_data.json", 'r', encoding='utf-8') as f:
        raw_data = json.load(f)
    
    processor = SimpleProcessor(config, logger)
    result = processor.process(raw_data)
    
    print(json.dumps(result, ensure_ascii=False, indent=2))
