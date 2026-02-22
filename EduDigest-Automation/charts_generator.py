"""
数据可视化模块 - 生成7个核心图表
"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from wordcloud import WordCloud
import os
from datetime import datetime
from collections import Counter
import re

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

# 设置样式
sns.set_style("whitegrid")


class ChartsGenerator:
    """图表生成器 - 为领导报告生成专业的数据可视化图表"""

    def __init__(self, output_dir='charts'):
        """
        初始化图表生成器

        Args:
            output_dir: 图表输出目录
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

        # 配色方案（专业商务风格）
        self.color_scheme = {
            'primary': '#4E79A7',      # 蓝色
            'secondary': '#F28E2B',    # 橙色
            'accent': '#E15759',       # 红色
            'neutral': '#76B7B2',      # 青色
            'success': '#59A14F',      # 绿色
            'warning': '#EDC948',      # 黄色
        }

        self.colorful_scheme = [
            '#4E79A7', '#F28E2B', '#E15759', '#76B7B2',
            '#59A14F', '#EDC948', '#B07AA1', '#FF9DA7'
        ]

    def generate_charts(self, processed_data):
        """
        生成所有7个核心图表

        Args:
            processed_data: 处理后的报告数据

        Returns:
            dict: 图表文件路径列表
        """
        print("\n[数据可视化] 开始生成7个核心图表...")

        chart_paths = {
            'category_distribution': self._generate_category_distribution(processed_data),
            'domestic_international_ratio': self._generate_domestic_international_ratio(processed_data),
            'top_quality_articles': self._generate_top_quality_articles(processed_data),
            'word_cloud': self._generate_word_cloud(processed_data),
            'timeline_distribution': self._generate_timeline_distribution(processed_data),
            'country_distribution': self._generate_country_distribution(processed_data),
            'best_articles_radar': self._generate_best_articles_radar(processed_data),
        }

        print(f"✓ 7个图表生成完成，保存至 {self.output_dir}/")
        return chart_paths

    def _generate_category_distribution(self, data):
        """
        图表1：各栏目文章数量分布（水平柱状图）
        """
        # 提取数据
        categories = list(data['categories'].keys())
        counts = [len(data['categories'][cat]) for cat in categories]

        # 创建DataFrame
        df = pd.DataFrame({
            '栏目': categories,
            '文章数量': counts
        }).sort_values('文章数量', ascending=True)

        # 创建图表
        fig, ax = plt.subplots(figsize=(10, 6))

        # 突出显示重点栏目
        colors = [self.color_scheme['accent'] if cat in ['最新政策速递', '产教融合实践案例']
                 else self.color_scheme['primary'] for cat in df['栏目']]

        bars = ax.barh(df['栏目'], df['文章数量'], color=colors, alpha=0.8)

        # 添加数值标签
        for i, (bar, count) in enumerate(zip(bars, df['文章数量'])):
            width = bar.get_width()
            ax.text(width + 0.3, bar.get_y() + bar.get_height()/2,
                   f'{count}', ha='left', va='center', fontsize=11, fontweight='bold')

        # 设置标题和标签
        ax.set_xlabel('文章数量', fontsize=12, fontweight='bold')
        ax.set_title('各栏目文章数量分布', fontsize=14, fontweight='bold', pad=20)
        ax.set_xlim(0, max(counts) * 1.2)

        # 移除右边框和上边框
        ax.spines['right'].set_visible(False)
        ax.spines['top'].set_visible(False)

        plt.tight_layout()

        # 保存图表
        filepath = os.path.join(self.output_dir, '01_各栏目文章数量分布.png')
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()

        return filepath

    def _generate_domestic_international_ratio(self, data):
        """
        图表2：国内外来源占比（环形图）
        """
        # 统计国内外文章数量
        domestic_count = 0
        international_count = 0

        for articles in data['categories'].values():
            for article in articles:
                if article.get('is_international', False):
                    international_count += 1
                else:
                    domestic_count += 1

        # 创建图表
        fig, ax = plt.subplots(figsize=(8, 8))

        sizes = [domestic_count, international_count]
        labels = ['国内来源', '国际来源']
        colors = [self.color_scheme['success'], self.color_scheme['secondary']]

        # 绘制环形图
        wedges, texts, autotexts = ax.pie(
            sizes,
            labels=labels,
            colors=colors,
            autopct='%1.1f%%',
            startangle=90,
            wedgeprops=dict(width=0.5, edgecolor='white'),
            textprops={'fontsize': 13, 'fontweight': 'bold'}
        )

        # 中心显示总数
        total = sum(sizes)
        ax.text(0, 0, f'总计\n{total}篇', ha='center', va='center',
               fontsize=16, fontweight='bold')

        # 设置标题
        ax.set_title('国内外来源占比', fontsize=14, fontweight='bold', pad=20)

        plt.tight_layout()

        # 保存图表
        filepath = os.path.join(self.output_dir, '02_国内外来源占比.png')
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()

        return filepath

    def _generate_top_quality_articles(self, data):
        """
        图表3：质量评分TOP10文章（水平条形图）
        """
        # 收集所有文章
        all_articles = []
        for category, articles in data['categories'].items():
            all_articles.extend(articles)

        # 按质量评分排序，取TOP10
        sorted_articles = sorted(all_articles, key=lambda x: x.get('quality_score', 0), reverse=True)[:10]

        # 准备数据（截断过长的标题）
        titles = [article['title'][:20] + '...' if len(article['title']) > 20 else article['title']
                 for article in sorted_articles]
        scores = [article.get('quality_score', 0) for article in sorted_articles]

        # 创建图表
        fig, ax = plt.subplots(figsize=(12, 7))

        # 颜色：90分以上用绿色，其他用蓝色
        colors = [self.color_scheme['success'] if score >= 90 else self.color_scheme['primary']
                 for score in scores]

        bars = ax.barh(titles, scores, color=colors, alpha=0.8)

        # 添加评分数值和标签
        for i, (bar, score) in enumerate(zip(bars, scores)):
            width = bar.get_width()
            label = f'{score}分'
            if score >= 90:
                label += ' ⭐推荐'
            ax.text(width + 1, bar.get_y() + bar.get_height()/2,
                   label, ha='left', va='center', fontsize=10, fontweight='bold')

        # 设置标题和标签
        ax.set_xlabel('质量评分', fontsize=12, fontweight='bold')
        ax.set_title('质量评分TOP10文章', fontsize=14, fontweight='bold', pad=20)
        ax.set_xlim(0, 100)

        # 移除右边框和上边框
        ax.spines['right'].set_visible(False)
        ax.spines['top'].set_visible(False)

        plt.tight_layout()

        # 保存图表
        filepath = os.path.join(self.output_dir, '03_质量评分TOP10文章.png')
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()

        return filepath

    def _generate_word_cloud(self, data):
        """
        图表4：本月热词云图（词云）
        """
        # 收集所有文章的摘要内容
        all_text = ''
        for articles in data['categories'].values():
            for article in articles:
                summary = article.get('summary', '')
                all_text += summary + ' '

        # 提取中文关键词
        words = re.findall(r'[\u4e00-\u9fff]{2,}', all_text)
        word_freq = Counter(words)

        # 过滤掉高频但无意义的词
        stop_words = ['该文章', '本文', '该政策', '该案例', '该研究', '该动态', '该模式',
                     '能够', '需要', '应该', '必须', '通过', '实现', '促进', '提供',
                     '一个', '一种', '一些', '这个', '这些', '那些']

        for word in list(word_freq.keys()):
            if word in stop_words:
                del word_freq[word]

        # 取前100个词
        word_freq = dict(word_freq.most_common(100))

        # 创建词云
        wordcloud = WordCloud(
            font_path='C:\\Windows\\Fonts\\msyh.ttc',  # 微软雅黑
            width=800,
            height=600,
            background_color='white',
            colormap='tab10',
            max_words=100,
            min_font_size=12,
            max_font_size=60,
            relative_scaling=0.5
        ).generate_from_frequencies(word_freq)

        # 创建图表
        fig, ax = plt.subplots(figsize=(12, 8))
        ax.imshow(wordcloud, interpolation='bilinear')
        ax.axis('off')
        ax.set_title('本月热词云图', fontsize=14, fontweight='bold', pad=20)

        plt.tight_layout()

        # 保存图表
        filepath = os.path.join(self.output_dir, '04_本月热词云图.png')
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()

        return filepath

    def _generate_timeline_distribution(self, data):
        """
        图表5：文章时间分布（时间线柱状图）
        """
        # 收集所有文章的日期
        dates = []
        for articles in data['categories'].values():
            for article in articles:
                date_str = article.get('publish_date', '')
                if date_str:
                    dates.append(date_str[:10])  # 只取日期部分

        # 统计每日文章数量
        date_counts = Counter(dates)
        sorted_dates = sorted(date_counts.keys())

        # 创建DataFrame
        df = pd.DataFrame({
            '日期': sorted_dates,
            '文章数量': [date_counts[date] for date in sorted_dates]
        })

        # 创建图表
        fig, ax = plt.subplots(figsize=(14, 6))

        bars = ax.bar(df['日期'], df['文章数量'], color=self.color_scheme['primary'], alpha=0.7, width=0.8)

        # 添加数值标签
        for bar, count in zip(bars, df['文章数量']):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                   f'{count}', ha='center', va='bottom', fontsize=9)

        # 标注高峰日
        max_count = df['文章数量'].max()
        peak_dates = df[df['文章数量'] == max_count]['日期'].tolist()
        for date in peak_dates:
            ax.axvline(x=date, color=self.color_scheme['accent'], linestyle='--', alpha=0.5, linewidth=2)
            ax.text(date, max_count * 1.05, '高峰日', ha='center',
                   fontsize=9, color=self.color_scheme['accent'], fontweight='bold')

        # 设置标题和标签
        ax.set_xlabel('日期', fontsize=12, fontweight='bold')
        ax.set_ylabel('文章数量', fontsize=12, fontweight='bold')
        ax.set_title('文章时间分布', fontsize=14, fontweight='bold', pad=20)

        # 旋转x轴标签
        plt.xticks(rotation=45, ha='right')

        # 移除右边框和上边框
        ax.spines['right'].set_visible(False)
        ax.spines['top'].set_visible(False)

        plt.tight_layout()

        # 保存图表
        filepath = os.path.join(self.output_dir, '05_文章时间分布.png')
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()

        return filepath

    def _generate_country_distribution(self, data):
        """
        图表6：国际来源国家分布（水平柱状图）
        """
        # 统计各国家的文章数量
        country_keywords = {
            '德国': ['Germany', 'German', 'Berlin', 'Munich'],
            '英国': ['UK', 'United Kingdom', 'London', 'British'],
            '美国': ['USA', 'United States', 'US', 'American'],
            '澳大利亚': ['Australia', 'Australian'],
            '日本': ['Japan', 'Japanese', 'Tokyo'],
            '芬兰': ['Finland', 'Finnish'],
            '瑞士': ['Switzerland', 'Swiss'],
            '法国': ['France', 'French'],
            '加拿大': ['Canada', 'Canadian']
        }

        country_counts = {country: 0 for country in country_keywords.keys()}

        for articles in data['categories'].values():
            for article in articles:
                source = article.get('source', '')
                for country, keywords in country_keywords.items():
                    if any(keyword in source for keyword in keywords):
                        country_counts[country] += 1
                        break

        # 过滤掉0值
        country_counts = {k: v for k, v in country_counts.items() if v > 0}

        if not country_counts:
            # 如果没有数据，生成一个占位图表
            fig, ax = plt.subplots(figsize=(10, 4))
            ax.text(0.5, 0.5, '本月暂无国际文章数据', ha='center', va='center',
                   fontsize=14, fontweight='bold', color=self.color_scheme['neutral'])
            ax.axis('off')
            ax.set_title('国际来源国家分布', fontsize=14, fontweight='bold', pad=20)
        else:
            # 创建DataFrame
            df = pd.DataFrame({
                '国家': list(country_counts.keys()),
                '文章数量': list(country_counts.values())
            }).sort_values('文章数量', ascending=True)

            # 创建图表
            fig, ax = plt.subplots(figsize=(10, 6))

            # 突出显示重点国家
            highlight_countries = ['德国', '英国', '美国', '澳大利亚', '日本']
            colors = [self.color_scheme['secondary'] if country in highlight_countries
                     else self.color_scheme['neutral'] for country in df['国家']]

            bars = ax.barh(df['国家'], df['文章数量'], color=colors, alpha=0.8)

            # 添加数值标签
            for bar, count in zip(bars, df['文章数量']):
                width = bar.get_width()
                ax.text(width + 0.3, bar.get_y() + bar.get_height()/2,
                       f'{count}', ha='left', va='center', fontsize=11, fontweight='bold')

            # 设置标题和标签
            ax.set_xlabel('文章数量', fontsize=12, fontweight='bold')
            ax.set_title('国际来源国家分布', fontsize=14, fontweight='bold', pad=20)
            ax.set_xlim(0, max(df['文章数量']) * 1.2)

            # 移除右边框和上边框
            ax.spines['right'].set_visible(False)
            ax.spines['top'].set_visible(False)

        plt.tight_layout()

        # 保存图表
        filepath = os.path.join(self.output_dir, '06_国际来源国家分布.png')
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()

        return filepath

    def _generate_best_articles_radar(self, data):
        """
        图表7：好文导读质量分布（雷达图）
        """
        # 获取好文导读的文章
        best_articles = data.get('best_articles', [])
        if not best_articles:
            # 如果没有好文导读，使用所有文章中质量评分最高的5篇
            all_articles = []
            for articles in data['categories'].values():
                all_articles.extend(articles)
            best_articles = sorted(all_articles, key=lambda x: x.get('quality_score', 0), reverse=True)[:5]

        # 维度定义
        dimensions = ['政策性', '实用性', '创新性', '影响力', '时效性']

        # 模拟各维度的得分（基于质量评分和分类）
        scores_list = []
        for article in best_articles:
            base_score = article.get('quality_score', 70)
            category = article.get('category', '')

            # 根据类别调整各维度得分
            policy_score = base_score + 10 if '政策' in category else base_score - 5
            practical_score = base_score + 10 if '案例' in category else base_score - 5
            innovative_score = base_score + 10 if '典型' in category else base_score
            influence_score = base_score + 15 if article.get('is_international', False) else base_score
            timely_score = base_score

            scores = [
                min(100, policy_score),
                min(100, practical_score),
                min(100, innovative_score),
                min(100, influence_score),
                min(100, timely_score)
            ]
            scores_list.append(scores)

        # 计算平均值
        avg_scores = [sum(s) / len(s) for s in zip(*scores_list)]

        # 创建雷达图
        fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(projection='polar'))

        # 角度
        angles = np.linspace(0, 2 * np.pi, len(dimensions), endpoint=False).tolist()
        scores_closed = avg_scores + avg_scores[:1]
        angles_closed = angles + angles[:1]

        # 绘制雷达图
        ax.plot(angles_closed, scores_closed, 'o-', linewidth=2, color=self.color_scheme['primary'])
        ax.fill(angles_closed, scores_closed, alpha=0.25, color=self.color_scheme['primary'])

        # 添加数值标签
        for angle, score in zip(angles_closed, scores_closed):
            ax.text(angle, score + 5, f'{int(score)}', ha='center', va='center',
                   fontsize=10, fontweight='bold')

        # 设置刻度标签
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(dimensions, fontsize=11, fontweight='bold')

        # 设置标题
        ax.set_title('好文导读质量分布', fontsize=14, fontweight='bold', pad=20)
        ax.set_ylim(0, 100)

        # 添加网格
        ax.grid(True, linestyle='--', alpha=0.3)

        plt.tight_layout()

        # 保存图表
        filepath = os.path.join(self.output_dir, '07_好文导读质量分布.png')
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()

        return filepath
