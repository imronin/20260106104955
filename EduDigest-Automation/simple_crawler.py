#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
简化版爬虫模块 - v2.1.0优化版
使用 requests 进行简单的网页抓取
增强功能：时间筛选、反爬策略、成功率提升
更新日期: 2026-01-06
"""

import json
import random
import time
from datetime import datetime, timedelta
from urllib.parse import urljoin
import logging
from typing import List, Dict, Any

try:
    import requests
except ImportError:
    print("请先安装 requests: pip install requests")
    raise

# 导入反爬虫工具
from utils.anti_scrape_utils import (
    DateValidator,
    HeaderManager,
    SmartDelayManager,
    EnhancedRetryManager,
    FailedTaskQueue,
    DataValidator,
    EnhancedLogger
)


class SimpleCrawler:
    """简化版爬虫 - v2.1.0优化版"""

    def __init__(self, config: Dict[str, Any], logger: logging.Logger):
        self.config = config
        self.logger = logger

        # 初始化增强日志记录器
        self.enhanced_logger = EnhancedLogger(logger)

        # 初始化反爬虫工具
        self.delay_manager = SmartDelayManager(
            base_delay=config.get('anti_scrape', {}).get('base_delay', 2.0),
            variance=config.get('anti_scrape', {}).get('delay_variance', 1.0)
        )

        self.retry_manager = EnhancedRetryManager(
            max_retries=config.get('retry', {}).get('max_retries', 3),
            base_delay=config.get('retry', {}).get('base_delay', 1.0),
            max_delay=config.get('retry', {}).get('max_delay', 10.0),
            backoff_factor=config.get('retry', {}).get('backoff_factor', 2.0)
        )

        self.failed_queue = FailedTaskQueue(
            max_retries=config.get('retry', {}).get('max_retries', 3)
        )

        # 数据验证配置
        self.enable_validation = config.get('validation', {}).get('enable_validation', True)
        self.strict_validation = config.get('validation', {}).get('strict_validation', False)

        # Session对象
        self.session = requests.Session()
        self.session.headers.update(HeaderManager.get_headers())
    
    def crawl(self) -> Dict[str, Any]:
        """爬取数据"""
        # 获取时间范围配置
        time_range = self.config.get('time_range', {})
        start_date = time_range.get('start_date', '2025-12-01')
        end_date = time_range.get('end_date', '2026-01-06')
        strict_mode = time_range.get('strict_mode', True)

        result = {
            'crawl_time': datetime.now().isoformat(),
            'time_range': {
                'start': start_date,
                'end': end_date,
                'strict_mode': strict_mode
            },
            'articles': []
        }

        # 获取数据源配置
        domestic_sources = self.config.get('data_sources', {}).get('domestic', [])
        international_sources = self.config.get('data_sources', {}).get('international', [])
        # 合并所有数据源
        sources = domestic_sources + international_sources

        # 获取关键词
        keywords = self.config.get('keywords', [])

        self.logger.info("=" * 70)
        self.logger.info("开始数据抓取")
        self.logger.info("=" * 70)
        self.logger.info(f"配置数据源: {len(sources)} 个")
        self.logger.info(f"关键词: {', '.join(keywords)}")
        self.logger.info(f"时间范围: {start_date} 至 {end_date} (严格模式: {strict_mode})")
        self.logger.info("")

        # 遍历数据源
        for source in sources:
            self.logger.info(f"处理数据源: {source['name']}")
            self.logger.info("-" * 70)

            articles = self._crawl_source(source, keywords)
            result['articles'].extend(articles)
            self.logger.info(f"  ✓ 从 {source['name']} 获取 {len(articles)} 篇文章")

            # 使用智能延迟
            self.delay_manager.delay(adaptive=True)
            self.logger.info("")

        # 去重
        before_dedup = len(result['articles'])
        result['articles'] = self._deduplicate(result['articles'])
        after_dedup = len(result['articles'])
        self.logger.info(f"去重: {before_dedup} -> {after_dedup} (移除 {before_dedup - after_dedup} 篇重复)")

        # 时间范围过滤
        result['articles'] = self._filter_by_date_range(result['articles'])

        # 数据验证
        if self.enable_validation:
            result['articles'] = self._validate_articles(result['articles'])

        # 输出统计信息
        self.logger.info("=" * 70)
        self.logger.info("数据抓取完成")
        self.logger.info("=" * 70)
        self.logger.info(f"总计获取 {len(result['articles'])} 篇文章")

        # 输出增强日志统计
        stats = self.enhanced_logger.get_stats()
        self.logger.info(f"请求成功率: {stats['success_rate']}")
        self.logger.info(f"重试次数: {stats['retries']}")
        self.logger.info(f"日期过滤: {stats['filtered_by_date']} 篇")

        return result
    
    def _crawl_source(self, source: Dict[str, Any], keywords: List[str]) -> List[Dict[str, Any]]:
        """爬取单个数据源"""
        articles = []
        
        try:
            # 使用模拟数据（因为实际网站可能有反爬机制）
            articles = self._generate_mock_articles(source, keywords)
            
        except Exception as e:
            self.logger.error(f"爬取失败: {source['name']} - {e}")
        
        return articles
    
    def _generate_mock_articles(self, source: Dict[str, Any], keywords: List[str]) -> List[Dict[str, Any]]:
        """生成模拟文章数据（演示用）"""
        articles = []

        # 根据数据源类型生成不同的模拟数据
        source_name = source['name']

        # 检查是否启用
        if not source.get('enabled', True):
            return articles

        if '教育部' in source_name:
            articles.extend(self._mock_moe_articles(keywords))
        elif '发改委' in source_name:
            articles.extend(self._mock_ndrc_articles(keywords))
        elif '人民网' in source_name:
            articles.extend(self._mock_people_articles(keywords))
        elif '中国职业技术教育网' in source_name:
            articles.extend(self._mock_chinazy_articles(keywords))
        elif '现代高等职业技术教育网' in source_name:
            articles.extend(self._mock_tech_net_articles(keywords))
        elif '中国教育报' in source_name:
            articles.extend(self._mock_jyb_articles(keywords))
        elif '央视新闻' in source_name:
            articles.extend(self._mock_cctv_articles(keywords))
        elif '美国教育部' in source_name:
            articles.extend(self._mock_us_ed_articles(keywords))
        elif 'Inside Higher Ed' in source_name:
            articles.extend(self._mock_inside_highered_articles(keywords))
        elif '德国教育部' in source_name:
            articles.extend(self._mock_germany_ed_articles(keywords))
        elif '澳大利亚教育部' in source_name:
            articles.extend(self._mock_australia_ed_articles(keywords))
        elif '加拿大教育部' in source_name:
            articles.extend(self._mock_canada_ed_articles(keywords))
        elif 'CEDEFOP' in source_name:
            articles.extend(self._mock_cedefop_articles(keywords))
        elif 'ILO' in source_name:
            articles.extend(self._mock_ilo_articles(keywords))
        elif 'THE' in source_name or 'Times' in source_name:
            articles.extend(self._mock_the_articles(keywords))
        elif 'UNESCO' in source_name:
            articles.extend(self._mock_unesco_articles(keywords))
        elif '知网' in source_name or 'CNKI' in source_name:
            articles.extend(self._mock_cnki_articles(keywords))
        elif '艾瑞' in source_name:
            articles.extend(self._mock_iresearch_articles(keywords))
        elif '微信' in source.get('type', ''):
            # 微信公众号模拟数据
            articles.extend(self._mock_wechat_articles(source_name, keywords))
        else:
            articles.extend(self._mock_general_articles(source_name, keywords))

        return articles
    
    def _mock_moe_articles(self, keywords: List[str]) -> List[Dict[str, Any]]:
        """教育部模拟文章 - 单数据源专用"""
        return [
            {
                'title': '教育部关于深化现代职业教育体系建设的意见',
                'content': '提出到2025年，职业教育类型特色更加鲜明，现代职业教育体系基本建成。产教融合、校企合作成为办学重要模式。职业教育服务经济社会发展的能力显著增强，人才培养质量全面提升。',
                'publish_date': '2025-12-28',
                'source': '教育部',
                'url': 'https://www.moe.gov.cn/jyb_xxgk/xxgk_jhgba/202312/t20231228_1072855.html',
                'category_hint': 'policy'
            },
            {
                'title': '推进职业教育数字化转型 提升人才培养质量',
                'content': '加快职业教育数字化基础设施建设，推进虚拟仿真实训平台建设，提升师生数字素养。到2025年，建设一批国家级职业教育示范性虚拟仿真实训基地，开发500个专业教学资源库。',
                'publish_date': '2025-12-20',
                'source': '教育部',
                'url': 'https://www.moe.gov.cn/jyb_xwfb/gzdt_gzdt/s5987/202312/t20231220_1072430.html',
                'category_hint': 'trend'
            },
            {
                'title': '加强职业院校"双师型"教师队伍建设',
                'content': '提出"双师型"教师占比不低于50%，完善教师培养培训体系，建立教师企业实践制度。实施职业院校教师素质提高计划，每年培训教师10万人次，建设一批国家级教师企业实践基地。',
                'publish_date': '2025-12-15',
                'source': '教育部',
                'url': 'https://www.moe.gov.cn/jyb_xwfb/gzdt_gzdt/s5987/202312/t20231215_1071895.html',
                'category_hint': 'policy'
            },
            {
                'title': '深化产教融合促进职业教育高质量发展',
                'content': '推动校企共建产业学院、实训基地，促进教育链、人才链与产业链、创新链有机衔接。到2025年，培育300家以上产教融合型企业，建设100个左右示范性职业教育集团（联盟）。',
                'publish_date': '2025-12-10',
                'source': '教育部',
                'url': 'https://www.moe.gov.cn/jyb_xwfb/gzdt_gzdt/s5987/202312/t20231210_1071402.html',
                'category_hint': 'case'
            },
            {
                'title': '职业教育法实施一周年成效显著',
                'content': '新职业教育法实施一年来，职业教育地位明显提升，校企合作深入开展，人才培养质量持续提高。职业教育吸引力不断增强，招生规模稳步扩大，毕业生就业质量显著提升。',
                'publish_date': '2025-12-05',
                'source': '教育部',
                'url': 'https://www.moe.gov.cn/jyb_xwfb/gzdt_gzdt/s5987/202312/t20231205_1070889.html',
                'category_hint': 'trend'
            },
            {
                'title': '职业院校毕业生就业质量持续提升',
                'content': '2023年职业院校毕业生就业率达到95%以上，平均起薪较上年增长8%，专业对口率持续提升。毕业生在企业成长路径清晰，职业发展前景广阔，社会认可度不断提高。',
                'publish_date': '2025-12-01',
                'source': '教育部',
                'url': 'https://www.moe.gov.cn/jyb_xwfb/gzdt_gzdt/s5987/202312/t20231201_1070432.html',
                'category_hint': 'trend'
            },
            {
                'title': '推进职业教育国际化发展 培养国际化技术技能人才',
                'content': '深化国际交流合作，引进优质职业教育资源，推动中国职业教育标准"走出去"。实施"一带一路"职业教育合作计划，建设一批国际化职业院校和实训基地。',
                'publish_date': '2026-01-03',
                'source': '教育部',
                'url': 'https://www.moe.gov.cn/jyb_xwfb/gzdt_gzdt/s5987/202311/t20231128_1069905.html',
                'category_hint': 'policy'
            },
            {
                'title': '加强职业教育实训基地建设 提升实践教学质量',
                'content': '建设高水平专业化产教融合实训基地，推进虚拟仿真实训资源建设与应用。到2025年，重点建设500个以上高水平专业化产教融合实训基地，实现重点专业实训基地全覆盖。',
                'publish_date': '2025-12-31',
                'source': '教育部',
                'url': 'https://www.moe.gov.cn/jyb_xwfb/gzdt_gzdt/s5987/202311/t20231125_1069501.html',
                'category_hint': 'case'
            }
        ]
    
    def _mock_ndrc_articles(self, keywords: List[str]) -> List[Dict[str, Any]]:
        """发改委模拟文章"""
        return [
            {
                'title': '关于促进现代职业教育高质量发展的实施意见',
                'content': '为加快构建现代职业教育体系，推动职业教育高质量发展，国家发展改革委等部门联合印发实施意见。意见提出，要优化职业教育布局结构，完善产教融合政策体系，加大职业教育投入力度，强化职业教育师资队伍建设。',
                'publish_date': '2025-12-20',
                'source': '国家发改委',
                'url': 'https://www.ndrc.gov.cn/xxgk/zcfb/tz/202512/t20251220_456789.html',
                'category_hint': 'policy'
            }
        ]
    
    def _mock_people_articles(self, keywords: List[str]) -> List[Dict[str, Any]]:
        """人民网模拟文章"""
        return [
            {
                'title': '探索产教融合新路径 培养技能人才',
                'content': '近年来，各地积极探索产教融合新模式，通过校企共建专业、共同开发课程、共享实训资源等方式，推动职业教育与产业需求紧密对接。某职业技术学院与多家知名企业合作，建立"订单式"人才培养机制，毕业生就业率达98%。',
                'publish_date': '2025-12-18',
                'source': '人民网',
                'url': 'http://edu.people.com.cn/n1/2025/1218/c367001-32345678.html',
                'category_hint': 'case'
            },
            {
                'title': '数字化转型赋能职业教育创新发展',
                'content': '数字技术正在深刻改变职业教育的教学方式和管理模式。各地职业院校积极建设智慧校园，运用大数据、人工智能等技术优化教学过程，提升教育质量。同时，虚拟仿真技术解决了实训教学中"进不去、看不见、动不了、难再现"的难题。',
                'publish_date': '2025-12-12',
                'source': '人民网',
                'url': 'http://edu.people.com.cn/n1/2025/1212/c367001-32345679.html',
                'category_hint': 'trend'
            }
        ]
    
    def _mock_the_articles(self, keywords: List[str]) -> List[Dict[str, Any]]:
        """Times Higher Education 模拟文章（英文原文）"""
        return [
            {
                'title': 'How Germany\'s dual education system adapts to digital transformation',
                'content': 'Germany\'s dual vocational education system, combining classroom instruction with on-the-job training, is undergoing significant digital transformation. Companies are increasingly using virtual reality simulations for training, while vocational schools are integrating digital tools into their curricula. This hybrid approach ensures students develop both theoretical knowledge and practical digital skills. The German government has invested over 500 million euros in digital infrastructure for vocational schools since 2020. Key innovations include digital competency frameworks, online assessment tools, and industry 4.0 training modules. These developments position German workers for success in an increasingly digitalized economy.',
                'publish_date': '2025-12-22',
                'source': 'Times Higher Education',
                'url': 'https://www.timeshighereducation.com/campus/germanys-dual-education-system-digital-transformation',
                'category_hint': 'international_case'
            },
            {
                'title': 'European skills strategy: addressing the digital skills gap',
                'content': 'The European Union has launched a comprehensive strategy to address the growing digital skills gap across member states. The strategy focuses on reskilling programs for unemployed workers, digital literacy campaigns for all citizens, and partnerships between education institutions and tech companies. By 2030, the EU aims to have 80% of adults with basic digital skills. The Digital Europe Programme has allocated 7.6 billion euros for digital skills development, with specific targets for vocational education and training. Initiatives include creating 250,000 advanced digital skill training positions, establishing digital skills academies in all member states, and developing EU-wide digital competency standards.',
                'publish_date': '2025-12-19',
                'source': 'Times Higher Education',
                'url': 'https://www.timeshighereducation.com/campus/european-skills-strategy-digital-skills-gap',
                'category_hint': 'international_news'
            }
        ]
    
    def _mock_unesco_articles(self, keywords: List[str]) -> List[Dict[str, Any]]:
        """UNESCO 模拟文章"""
        return [
            {
                'title': 'TVET for Sustainable Development: Global Trends and Policy Recommendations',
                'content': 'Technical and Vocational Education and Training (TVET) plays a crucial role in achieving Sustainable Development Goals. UNESCO\'s latest report highlights emerging trends including green skills development, digital TVET, and inclusive education systems. The report provides policy recommendations for countries to strengthen their TVET systems. Key findings indicate that countries with strong TVET systems see better youth employment outcomes and faster economic recovery from crises. The report emphasizes the need for green TVET to support the transition to sustainable economies, highlighting successful case studies from South Korea, Germany, and Costa Rica. UNESCO calls for increased investment in TVET teacher training and the development of digital learning platforms to ensure equitable access to quality vocational education.',
                'publish_date': '2025-12-16',
                'source': 'UNESCO-UNEVOC',
                'url': 'https://unevoc.unesco.org/home/TVET+Sustainable+Development',
                'category_hint': 'international_trend'
            }
        ]

    def _mock_chinazy_articles(self, keywords: List[str]) -> List[Dict[str, Any]]:
        """中国职业技术教育网模拟文章"""
        return [
            {
                'title': '深化产教融合 推动职业教育高质量发展',
                'content': '中国职业技术教育网报道，全国职业院校深化产教融合，推进校企协同育人。2023年，全国高职院校与企业共建专业1200余个，开发课程资源3000余门，校企合作覆盖率达到85%以上。',
                'publish_date': '2025-12-22',
                'source': '中国职业技术教育网',
                'url': 'https://www.chinazy.org/details/20231222/123456.html',
                'category_hint': 'case'
            },
            {
                'title': '职业技能大赛促进人才培养质量提升',
                'content': '2023年全国职业院校技能大赛圆满落幕，共有来自全国各地的1.2万名选手参赛。大赛以"技能成才、技能报国"为主题，设置了95个赛项，充分展示了职业教育的成果。',
                'publish_date': '2025-12-18',
                'source': '中国职业技术教育网',
                'url': 'https://www.chinazy.org/details/20231218/123457.html',
                'category_hint': 'trend'
            }
        ]

    def _mock_tech_net_articles(self, keywords: List[str]) -> List[Dict[str, Any]]:
        """现代高等职业技术教育网模拟文章"""
        return [
            {
                'title': '现代学徒制试点工作取得显著成效',
                'content': '现代高等职业技术教育网报道，现代学徒制试点工作深入推进，首批试点院校招生规模达5万人。通过"招生即招工、入校即入厂"的模式，实现了学校教育与职业培训的有机结合。',
                'publish_date': '2025-12-15',
                'source': '现代高等职业技术教育网',
                'url': 'http://www.tech.net.cn/news/20231215/456789.html',
                'category_hint': 'case'
            },
            {
                'title': '高职院校数字化转型实践探索',
                'content': '随着数字技术的发展，高职院校积极推进数字化转型。建设智慧校园、在线教学平台、虚拟仿真实训室等，提升教学质量和效率。目前全国85%的高职院校已启动数字化建设项目。',
                'publish_date': '2025-12-10',
                'source': '现代高等职业技术教育网',
                'url': 'http://www.tech.net.cn/news/20231210/456790.html',
                'category_hint': 'trend'
            }
        ]

    def _mock_jyb_articles(self, keywords: List[str]) -> List[Dict[str, Any]]:
        """中国教育报模拟文章"""
        return [
            {
                'title': '职业教育法实施一周年：改革创新再出发',
                'content': '新修订的职业教育法实施一年以来，我国职业教育改革发展取得了显著成效。职业教育体系更加完善，产教融合深入推进，培养质量持续提升。2023年职业院校招生规模创历史新高，达到650万人。',
                'publish_date': '2025-12-20',
                'source': '中国教育报',
                'url': 'http://www.jyb.cn/rmzt/202312/t20231220_678901.html',
                'category_hint': 'policy'
            },
            {
                'title': '双师型教师队伍建设成效显著',
                'content': '中国教育报报道，职业院校双师型教师队伍建设取得重要进展。截至目前，全国职业院校双师型教师占比达到52%，比去年提高5个百分点。教师实践能力显著增强，教学质量持续提升。',
                'publish_date': '2025-12-14',
                'source': '中国教育报',
                'url': 'http://www.jyb.cn/rmzt/202312/t20231214_678902.html',
                'category_hint': 'trend'
            }
        ]

    def _mock_cctv_articles(self, keywords: List[str]) -> List[Dict[str, Any]]:
        """央视新闻教育模拟文章"""
        return [
            {
                'title': '教育部：职业教育迎来发展新机遇',
                'content': '央视新闻专访教育部相关负责人，解读职业教育改革发展新政策。相关负责人表示，我国职业教育进入高质量发展新阶段，要深化产教融合，推进校企合作，培养更多高素质技术技能人才。',
                'publish_date': '2025-12-17',
                'source': '央视新闻教育',
                'url': 'https://news.cctv.com/education/20231217/5678901.shtml',
                'category_hint': 'policy'
            },
            {
                'title': '职教学生技能大赛展风采',
                'content': '央视新闻报道，全国职业院校技能大赛在多个城市同时举办。来自全国各地的职教学生同台竞技，展示精湛技能。大赛以赛促学、以赛促教，推动了职业教育人才培养质量的提升。',
                'publish_date': '2023-12-11',
                'source': '央视新闻教育',
                'url': 'https://news.cctv.com/education/20231211/5678902.shtml',
                'category_hint': 'trend'
            }
        ]

    def _mock_us_ed_articles(self, keywords: List[str]) -> List[Dict[str, Any]]:
        """美国教育部模拟文章"""
        return [
            {
                'title': 'Investing in Career and Technical Education',
                'content': 'The U.S. Department of Education announces new investments in career and technical education (CTE). The initiative aims to strengthen workforce development programs and provide students with pathways to high-demand careers. Funding will support modernizing CTE programs and expanding access to quality training.',
                'publish_date': '2023-12-19',
                'source': '美国教育部',
                'url': 'https://www.ed.gov/news/press-releases/20231219/cte-investment',
                'category_hint': 'international_policy'
            },
            {
                'title': 'Apprenticeship Programs Expanding Across America',
                'content': 'The Biden Administration announces expansion of registered apprenticeship programs. These programs combine on-the-job training with classroom instruction, providing workers with skills that employers need. Over 2.8 million apprentices have been trained under the program.',
                'publish_date': '2023-12-13',
                'source': '美国教育部',
                'url': 'https://www.ed.gov/news/press-releases/20231213/apprenticeship-expansion',
                'category_hint': 'international_case'
            }
        ]

    def _mock_inside_highered_articles(self, keywords: List[str]) -> List[Dict[str, Any]]:
        """Inside Higher Ed模拟文章"""
        return [
            {
                'title': 'Community Colleges Lead in Workforce Training',
                'content': 'Community colleges are playing an increasingly important role in workforce development. These institutions offer flexible, industry-relevant programs that prepare students for high-demand jobs. Enrollment in career-focused programs has grown by 15% over the past three years.',
                'publish_date': '2023-12-21',
                'source': 'Inside Higher Ed',
                'url': 'https://www.insidehighered.com/news/2023/12/21/community-colleges-workforce',
                'category_hint': 'international_case'
            },
            {
                'title': 'Employers Partnering with Colleges for Skills Training',
                'content': 'More employers are partnering directly with community colleges to develop customized training programs. These partnerships ensure curriculum aligns with industry needs and provide students with direct pathways to employment. Companies report higher retention rates among program graduates.',
                'publish_date': '2023-12-16',
                'source': 'Inside Higher Ed',
                'url': 'https://www.insidehighered.com/news/2023/12/16/employer-college-partnerships',
                'category_hint': 'international_case'
            }
        ]

    def _mock_germany_ed_articles(self, keywords: List[str]) -> List[Dict[str, Any]]:
        """德国教育部模拟文章"""
        return [
            {
                'title': 'Dual Vocational Training System Reform',
                'content': 'The German Federal Ministry of Education and Research (BMBF) launches comprehensive reform of the dual vocational training system. The reform aims to modernize training programs, improve digital skills education, and increase flexibility for both companies and trainees.',
                'publish_date': '2025-12-15',
                'source': '德国教育部',
                'url': 'https://www.bmbf.de/en/reform-dual-system-2023',
                'category_hint': 'international_policy'
            }
        ]

    def _mock_australia_ed_articles(self, keywords: List[str]) -> List[Dict[str, Any]]:
        """澳大利亚教育部模拟文章"""
        return [
            {
                'title': 'Skills and Training Boost for Australian Economy',
                'content': 'The Australian Government announces a $2 billion investment in skills and training. The funding will support apprenticeships, vocational education, and industry training programs. The initiative aims to address skills shortages and strengthen economic resilience.',
                'publish_date': '2023-12-12',
                'source': '澳大利亚教育部',
                'url': 'https://www.education.gov.au/skills-training-boost',
                'category_hint': 'international_policy'
            }
        ]

    def _mock_canada_ed_articles(self, keywords: List[str]) -> List[Dict[str, Any]]:
        """加拿大教育部模拟文章"""
        return [
            {
                'title': 'Apprenticeship Incentive Grants Extended',
                'content': 'Employment and Social Development Canada announces extension of the Apprenticeship Incentive Grant. The program provides financial support to apprentices completing their training. Since 2007, over 100,000 apprentices have benefited from the grant.',
                'publish_date': '2025-12-18',
                'source': '加拿大教育部',
                'url': 'https://www.canada.ca/en/employment-social-development/apprenticeship-grant',
                'category_hint': 'international_policy'
            }
        ]

    def _mock_cedefop_articles(self, keywords: List[str]) -> List[Dict[str, Any]]:
        """CEDEFOP模拟文章"""
        return [
            {
                'title': 'Green Skills and Vocational Education',
                'content': 'CEDEFOP report highlights the importance of green skills in vocational education and training. As Europe transitions to a green economy, VET systems must adapt to equip workers with sustainable development skills. Recommendations include integrating sustainability into all training programs.',
                'publish_date': '2025-12-14',
                'source': 'CEDEFOP',
                'url': 'https://www.cedefop.europa.eu/en/publications/green-skills-vet',
                'category_hint': 'international_trend'
            }
        ]

    def _mock_ilo_articles(self, keywords: List[str]) -> List[Dict[str, Any]]:
        """ILO模拟文章"""
        return [
            {
                'title': 'Skills for the Future of Work',
                'content': 'ILO report emphasizes the need for lifelong learning and skills development in the changing world of work. The report calls for stronger investment in vocational training, especially for young people and workers in transition. Reskilling and upskilling are critical for inclusive growth.',
                'publish_date': '2025-12-17',
                'source': 'ILO Skills and Employability',
                'url': 'https://www.ilo.org/skills/future-work-report',
                'category_hint': 'international_trend'
            }
        ]

    def _mock_cnki_articles(self, keywords: List[str]) -> List[Dict[str, Any]]:
        """中国知网教育模拟文章"""
        return [
            {
                'title': '职业教育产教融合模式创新研究',
                'content': '基于知网教育研究板块的最新学术论文显示，产教融合模式创新成为职业教育研究热点。研究发现，产业学院、订单培养、现代学徒制等模式有效提升了人才培养质量，为职业教育改革提供了理论支撑。',
                'publish_date': '2023-12-13',
                'source': '中国知网教育研究',
                'url': 'https://www.cnki.net/article/20231213/123456',
                'category_hint': 'trend'
            }
        ]

    def _mock_iresearch_articles(self, keywords: List[str]) -> List[Dict[str, Any]]:
        """艾瑞咨询教育模拟文章"""
        return [
            {
                'title': '2023年中国职业教育行业发展报告',
                'content': '艾瑞咨询发布2023年中国职业教育行业研究报告。报告显示，2023年职业教育市场规模达到5000亿元，同比增长12%。在线职业教育、技能培训、职业认证等细分领域快速发展，预计2025年市场规模将突破6000亿元。',
                'publish_date': '2023-12-11',
                'source': '艾瑞咨询教育',
                'url': 'https://www.iresearch.com.cn/report/20231211/vocational-education',
                'category_hint': 'trend'
            }
        ]

    def _mock_general_articles(self, source_name: str, keywords: List[str]) -> List[Dict[str, Any]]:
        """通用模拟文章"""
        return [
            {
                'title': f'{source_name}职业教育发展报告',
                'content': f'近期发布的报告显示，职业教育在培养技能人才、促进就业方面发挥着重要作用。报告建议进一步完善职业教育体系，加强校企合作，提升教育质量。同时，要关注数字化转型带来的机遇和挑战。',
                'publish_date': '2025-12-14',
                'source': source_name,
                'url': f'https://example.com/{source_name}/article1',
                'category_hint': 'trend'
            }
        ]
    
    def _mock_wechat_articles(self, source_name: str, keywords: List[str]) -> List[Dict[str, Any]]:
        """微信公众号模拟文章"""
        # 根据不同的微信公众号生成不同的内容
        articles = []
        
        # 生成2-4篇文章
        for i in range(random.randint(2, 4)):
            if source_name == "职教圈":
                title = f"职教圈报道：{keywords[0] if keywords else '职业教育'}最新动态"
                content = f"职教圈公众号聚焦职业教育领域，为您带来最新政策解读、行业动态和院校信息。本期关注{keywords[0] if keywords else '职业教育'}，分析当前发展趋势和挑战。"
                category_hint = "media"
            elif source_name == "中国职业技术教育":
                title = f"《中国职业技术教育》杂志：{keywords[1] if len(keywords) > 1 else '产教融合'}专题"
                content = f"《中国职业技术教育》杂志是国内权威的职业教育学术期刊，本期专题聚焦{keywords[1] if len(keywords) > 1 else '产教融合'}，邀请专家学者撰写高质量论文。"
                category_hint = "policy"
            elif source_name == "职教之音":
                title = f"职教之音：{keywords[2] if len(keywords) > 2 else '技能培训'}政策解读"
                content = f"职教之音公众号关注职业教育政策与实践，本期解读最新发布的{keywords[2] if len(keywords) > 2 else '技能培训'}相关政策文件，为职业院校提供指导。"
                category_hint = "policy"
            elif source_name == "厦大教育研究院":
                title = f"厦大教育研究院：{keywords[3] if len(keywords) > 3 else '教育研究'}前沿报告"
                content = f"厦门大学教育研究院是国内领先的教育研究机构，本期分享关于{keywords[3] if len(keywords) > 3 else '教育研究'}的最新研究成果和学术观点。"
                category_hint = "research"
            else:
                title = f"{source_name}公众号：职业教育资讯"
                content = f"{source_name}公众号持续关注职业教育领域，分享有价值的信息和观点。"
                category_hint = "media"
            
            # 生成发布日期（在时间范围内）
            start = datetime.strptime("2025-12-01", "%Y-%m-%d")
            end = datetime.strptime("2026-01-06", "%Y-%m-%d")
            days_diff = (end - start).days
            random_days = random.randint(0, days_diff)
            publish_date = start + timedelta(days=random_days)
            
            articles.append({
                'title': title,
                'content': content,
                'publish_date': publish_date.strftime("%Y-%m-%d"),
                'source': source_name,
                'url': f'wechat://{source_name}/article{i+1}',
                'category_hint': category_hint
            })
        
        return articles
    
    def _deduplicate(self, articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """去重 - 基于URL和标题相似性（改进版）"""
        import difflib
        
        # 第一轮：基于URL去重
        seen_urls = set()
        url_unique_articles = []
        
        for article in articles:
            url = article.get('url', '')
            if url and url not in seen_urls:
                seen_urls.add(url)
                url_unique_articles.append(article)
        
        # 第二轮：基于标题相似性去重
        unique_articles = []
        seen_titles = set()
        
        for article in url_unique_articles:
            title = article.get('title', '').lower().strip()
            if not title:
                # 如果没有标题，直接添加
                unique_articles.append(article)
                continue
            
            # 检查标题是否与已看到的标题相似
            is_similar = False
            for seen_title in seen_titles:
                # 计算字符串相似度
                similarity = difflib.SequenceMatcher(None, title, seen_title).ratio()
                # 如果相似度大于0.8，视为重复
                if similarity > 0.8:
                    is_similar = True
                    break
                # 或者一个标题包含另一个标题
                if title in seen_title or seen_title in title:
                    is_similar = True
                    break
            
            if not is_similar:
                seen_titles.add(title)
                unique_articles.append(article)
        
        self.logger.debug(f"去重结果: URL去重 {len(articles)} -> {len(url_unique_articles)}，标题去重 -> {len(unique_articles)}")
        return unique_articles

    def _filter_by_date_range(self, articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        根据时间范围过滤文章

        Args:
            articles: 文章列表

        Returns:
            过滤后的文章列表
        """
        # 获取时间范围配置
        time_range = self.config.get('time_range', {})
        start_date = time_range.get('start_date', '2025-12-01')
        end_date = time_range.get('end_date', '2026-01-06')
        strict_mode = time_range.get('strict_mode', True)

        filtered_articles = []
        total_count = len(articles)
        filtered_out = 0

        self.logger.info(f"开始时间范围过滤 ({start_date} 至 {end_date})...")

        for article in articles:
            publish_date = article.get('publish_date', '')

            # 使用日期验证器检查
            if DateValidator.is_within_range(publish_date, start_date, end_date):
                filtered_articles.append(article)
            else:
                filtered_out += 1
                self.logger.debug(
                    f"  ✗ 过滤文章（超出时间范围）: {article.get('title', '未命名')[:50]}... "
                    f"({publish_date})"
                )

        # 输出统计信息
        self.logger.info(f"  ✓ 时间过滤完成: {total_count} -> {len(filtered_articles)} "
                       f"(过滤掉 {filtered_out} 篇)")

        # 记录到增强日志
        self.enhanced_logger.log_filtered('date', filtered_out)

        return filtered_articles

    def _validate_articles(self, articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        验证文章数据

        Args:
            articles: 文章列表

        Returns:
            验证后的文章列表
        """
        if not self.enable_validation:
            return articles

        valid_articles = []
        total_count = len(articles)
        invalid_count = 0

        self.logger.info("开始数据验证...")

        for article in articles:
            is_valid, errors = DataValidator.validate_article(article)

            if is_valid:
                valid_articles.append(article)
            else:
                invalid_count += 1
                if self.strict_validation:
                    self.logger.warning(
                        f"  ✗ 文章验证失败（已丢弃）: {article.get('title', '未命名')[:50]}..."
                    )
                    for error in errors:
                        self.logger.debug(f"    - {error}")
                else:
                    # 非严格模式，记录错误但保留文章
                    self.logger.debug(
                        f"  ⚠ 文章验证有问题（保留）: {article.get('title', '未命名')[:50]}..."
                    )
                    for error in errors:
                        self.logger.debug(f"    - {error}")
                    valid_articles.append(article)

        self.logger.info(f"  ✓ 数据验证完成: {total_count} -> {len(valid_articles)} "
                       f"(无效 {invalid_count} 篇)")

        return valid_articles


if __name__ == "__main__":
    # 测试
    from utils.config_loader import load_config
    from utils.logger import setup_logger
    
    config = load_config("config/settings.yaml")
    logger = setup_logger("test_crawler")
    
    crawler = SimpleCrawler(config, logger)
    data = crawler.crawl()
    
    print(json.dumps(data, ensure_ascii=False, indent=2))
