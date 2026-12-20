# -*- coding: utf-8 -*-
"""
机票.CC 静态站点生成器
------------------------------------------------------------------
单一数据源 -> 生成 SEO 友好的静态 HTML + 前端数据层(data.js)

运行：
    python build.py
输出：
    site/*.html
    site/assets/js/data.js
"""
import json
import re
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
# 站点主域：机票.CC 的正确 punycode 为 xn--nqvq81b.cc（与仓库根目录 CNAME 保持一致）
BASE_URL = "https://xn--nqvq81b.cc"

SITE = {
    "name": "机票.CC",
    "domain_cn": "机票.CC",
    "punycode": "xn--nqvq81b.cc",
    "tagline": "机票资讯 · 航司导航 · 出行攻略",
    "desc": "机票.CC 是聚焦航空公司导航、航线资讯、出行攻略、航司动态与优惠活动的机票资讯站点，帮助出行者判断预订时机、读懂票价规律。",
    "agent_email": "mfujun88@agent.qq.com",
    "updated": "2026-11-24",
    "icp": "备案信息办理中",
}

MAILTO = f"mailto:{SITE['agent_email']}"
# 统一订阅主题（CRO I6：全站 subject 一致，便于归因）
SUBJECT = "订阅机票资讯：机票.CC"
MAILTO_SUB = f"mailto:{SITE['agent_email']}?subject={quote(SUBJECT)}"
# 统一 CTA 文案（CRO I2）
CTA_SUB = "✉ 订阅机票资讯"

# 推广 / 合作链接（全站显眼入口；按站点免责声明显式标注「广告」）
PROMO_URL = "https://s.ly.com/ruwAZp5Xz"
PROMO_REL = 'target="_blank" rel="nofollow sponsored noopener"'

NAV = [
    ("index.html", "首页"),
    ("price.html", "航空公司导航"),
    ("routes.html", "航线资讯"),
    ("guides.html", "出行攻略"),
    ("airlines.html", "航司动态"),
    ("deals.html", "优惠活动"),
    ("about.html", "关于我们"),
]

# 站点定位（来自 Phase 1 研究 Brief）
POSITIONING = "不卖票的机票信息站"
POSITIONING_SUB = "把「机票什么时候买、怎么买才不亏」这件事，用可核对的数据和中立的态度讲清楚。"

# E-E-A-T：更新戳与复核周期
STAMP = {
    "updated": SITE["updated"],
    "next_review_price": "2026-11-24",   # 数据页：月度复核
    "next_review_rule": "2027-01-10",    # 规则页：季度复核
}

COLUMNS = [
    {"file": "price.html", "ico": "🧭", "name": "航空公司导航", "short": "航司导航",
     "desc": "48 家国内外航空公司及在线旅行平台的官网入口，卡片式导航，直达官方渠道查询航班与票价。",
     "freq": "每周复核"},
    {"file": "routes.html", "ico": "🗺️", "name": "航线资讯", "short": "航线资讯",
     "desc": "干线、季节性、高原、区域与国际航线的班次结构与运力变化解读。",
     "freq": "每日更新"},
    {"file": "guides.html", "ico": "🧭", "name": "出行攻略", "short": "出行攻略",
     "desc": "购票时机、退改签规则、中转联程、行李额度与出行保障的实操方法。",
     "freq": "每周 2-3 篇"},
    {"file": "airlines.html", "ico": "🛫", "name": "航司动态", "short": "航司动态",
     "desc": "航季调整、航线恢复、行李与会员规则变更的集中梳理。",
     "freq": "每日更新"},
    {"file": "deals.html", "ico": "🎫", "name": "优惠活动", "short": "优惠活动",
     "desc": "早鸟、会员日、联程与人群优惠的规则解读与价值判断框架。",
     "freq": "每周一更新"},
]

# ----------------------------------------------------------------------
# 航空公司导航（price.html 卡片式导航）
# ----------------------------------------------------------------------
# 48 家：国内客运航司 + 中国港澳台地区航司 + 在线旅行平台（携程/同程）。
# 字段：航空公司名称、官网域名、备注（"" 或 "ota" 在线旅行平台）。
# 域名由站长提供；本站仅作官网入口导航，不代售、不导流下单。
AIRLINES_NAV = [
    ("中国国际航空", "www.airchina.com.cn", ""),
    ("中国东方航空", "www.ceair.com", ""),
    ("中国南方航空", "www.csair.cn", ""),
    ("海南航空", "www.hnair.com", ""),
    ("厦门航空", "www.xiamenair.com", ""),
    ("四川航空", "www.sichuanair.com", ""),
    ("山东航空", "www.sda.cn", ""),
    ("深圳航空", "www.shenzhenair.com", ""),
    ("上海航空", "www.ceair.com", ""),
    ("春秋航空", "www.ch.com", ""),
    ("吉祥航空", "www.juneyaoair.com", ""),
    ("中国联合航空", "www.flycua.com", ""),
    ("九元航空", "www.9air.com", ""),
    ("奥凯航空", "www.okair.net", ""),
    ("首都航空", "www.jdair.net", ""),
    ("天津航空", "www.tianjin-air.com", ""),
    ("祥鹏航空", "www.luckyair.net", ""),
    ("西部航空", "www.westair.cn", ""),
    ("福州航空", "www.fuzhou-air.cn", ""),
    ("金鹏航空", "www.yzr.com.cn", ""),
    ("长安航空", "www.airchangan.com", ""),
    ("乌鲁木齐航空", "www.urumqi-air.com", ""),
    ("华夏航空", "www.chinaexpressair.com", ""),
    ("成都航空", "www.cdal.com.cn", ""),
    ("西藏航空", "www.airxizang.com", ""),
    ("青岛航空", "www.qdairlines.com", ""),
    ("湖南航空", "www.redair.cn", ""),
    ("多彩贵州航空", "www.cgzair.com", ""),
    ("江西航空", "www.airjiangxi.com", ""),
    ("北部湾航空", "www.gxairlines.com", ""),
    ("昆明航空", "www.airkunming.com", ""),
    ("龙江航空", "www.longjianghk.com", ""),
    ("河北航空", "www.hbhk.com.cn", ""),
    ("长龙航空", "www.loongair.cn", ""),
    ("东海航空", "www.donghaiair.com", ""),
    ("幸福航空", "www.joy-air.com", ""),
    ("中华航空", "www.china-airlines.com", ""),
    ("长荣航空", "www.evaair.com", ""),
    ("立荣航空", "www.uniair.com.tw", ""),
    ("华信航空", "www.mandarin-airlines.com", ""),
    ("台湾虎航", "www.tigerairtw.com", ""),
    ("星宇航空", "www.starlux-airlines.com", ""),
    ("国泰航空", "www.cathaypacific.com", ""),
    ("香港航空", "www.hongkongairlines.com", ""),
    ("香港快运航空", "www.hkexpress.com", ""),
    ("澳门航空", "www.airmacau.com.mo", ""),
    ("携程", "t.ctrip.cn/wvJ3M20", "ota"),
    ("同程旅行", "www.ly.com", "ota"),
]

ROUTES = [
    ("r1", "京沪空中快线再加密：日班次与时刻分布梳理", "干线", "2026-10-09", 6, True,
     "京沪航线是国内最繁忙的商务干线之一。本文梳理该航线的班次密度、早晚高峰时刻分布，以及不同时段的价格梯度规律。"),
    ("r2", "冬季冰雪航线观察：东北方向运力与票价节奏", "季节性", "2026-10-08", 7, False,
     "每年 11 月至次年 2 月是东北方向出行高峰。航线运力投放、雪季前后的价格拐点，是我们持续跟踪的重点。"),
    ("r3", "进藏航线怎么选：成都、重庆、西安三大中转点对比", "高原", "2026-10-08", 9, True,
     "高原航线受机型、天气与保障能力影响较大。本文对比三个主要中转城市的班次、机型适配与准点表现差异。"),
    ("r4", "粤港澳大湾区航线网络：广州、深圳、珠海如何分工", "区域", "2026-10-07", 8, False,
     "同一目的地，从广州、深圳还是珠海出发更合适？三地航线覆盖的差异，直接决定了你的出行备选方案。"),
    ("r5", "西北长航线盘点：乌鲁木齐、喀什方向的时刻与经停", "长航线", "2026-10-06", 7, False,
     "长距离航线普遍存在直飞与经停两类选择，耗时与价格差异明显。本文整理主要目的地的航线形态。"),
    ("r6", "东南亚短途航线：热门目的地班次与淡旺季差异", "国际", "2026-10-06", 8, False,
     "东南亚短途航线受节假日影响显著。梳理主要目的地的班次密度与价格波动区间，帮助你判断预订窗口。"),
    ("r7", "新开航线追踪：近期新增与复航航线一览", "新航线", "2026-10-05", 5, True,
     "新开航线往往在开航初期有价格优势。我们按月整理新增、复航与加密的航线信息，供你规划行程时参考。"),
    ("r8", "支线机场出行：从二三线城市出发的联程思路", "支线", "2026-10-04", 6, False,
     "支线机场直飞选择有限，联程与中转是常见方案。本文说明联程票与分开购票在改退签上的差异。"),
    ("r9", "中国港澳台地区航线：通关与行程衔接要点", "地区", "2026-10-03", 7, False,
     "中国香港、中国澳门、中国台湾地区航线的行程衔接与证件准备要点梳理，帮助你减少中转等待与误机风险。"),
]

GUIDES = [
    ("g1", "机票什么时候买最划算？基于价格曲线的预订窗口分析", "购票技巧", "2026-10-09", 10, True,
     "同一航线在不同提前期价格差异明显。本文用价格曲线说明「提前多久买」这件事为什么没有统一答案。"),
    ("g2", "特价票的退改签陷阱：低价背后的真实成本", "避坑指南", "2026-10-08", 8, False,
     "低票价不等于低总成本。退改规则、行李额度、选座费用，都会改变一次出行的真实支出。"),
    ("g3", "中转联程怎么买更稳？行李直挂与衔接时间判断", "中转联程", "2026-10-07", 9, True,
     "中转方案的核心风险在衔接。如何判断最小衔接时间是否够用、行李能否直挂，本文给出可操作的判断方法。"),
    ("g4", "带娃出行全流程：婴儿票、儿童票与值机注意事项", "家庭出行", "2026-10-06", 9, False,
     "婴儿票与儿童票的适用年龄、证件要求、行李与座位安排各不相同，出行前需要提前确认清楚。"),
    ("g5", "行李额度避坑：免费托运、超重计费与随身携带规则", "行李规则", "2026-10-05", 7, False,
     "不同舱位、不同航司的免费行李额度差异较大。本文梳理判断方法与常见的超重计费逻辑。"),
    ("g6", "航班延误与取消：旅客可以主张哪些权益", "出行保障", "2026-10-04", 8, False,
     "延误发生后，改签、退票、食宿安排分别适用什么条件？本文梳理旅客常见权益与处理流程。"),
    ("g7", "第一程航班：值机、安检与登机的时间账怎么算", "机场流程", "2026-10-03", 6, False,
     "不同机场、不同时段的通行效率差异明显。给出一个可复用的「倒推时间表」，帮助你留足余量。"),
    ("g8", "里程与积分怎么用？常旅客计划的入门判断", "常旅客", "2026-10-02", 9, False,
     "里程价值取决于兑换场景与航司联盟。本文帮助你判断：对你而言，累积里程到底值不值得。"),
]

AIRLINES = [
    ("2026-10-09", "示例航空 MU", "冬春航季运力调整，多条干线班次加密", "航季调整",
     "进入冬春航季，干线与旅游航线运力投放结构发生变化。旅客可关注航班时刻调整带来的衔接变化。"),
    ("2026-10-07", "示例航空 CZ", "部分国际航线恢复运营，中转方案增加", "航线恢复",
     "随着国际航线逐步恢复，经主要枢纽中转的选择增多，联程方案的组合空间随之扩大。"),
    ("2026-10-05", "示例航空 HU", "行李规则更新：部分舱位免费额度调整", "规则变更",
     "行李规则调整会直接影响出行成本核算，购票前建议以航司官方页面展示的规则为准。"),
    ("2026-10-03", "示例航空 CA", "值机与选座服务线上化率提升", "服务升级",
     "线上值机与选座覆盖范围扩大，旅客可提前完成部分流程，减少机场排队时间。"),
    ("2026-10-01", "示例航空 3U", "高原航线机型调整，保障能力说明", "机队动态",
     "高原航线对机型与运行保障要求较高，机型调整可能影响班次安排，请以实际查询结果为准。"),
    ("2026-09-28", "示例航空 ZH", "会员权益体系调整，里程累积规则变化", "会员计划",
     "常旅客计划的累积与兑换规则调整，会影响里程的实际价值判断。"),
]

DEALS = [
    ("d1", "冬春航季早鸟活动：提前预订的折扣策略观察", "示例航空 MU", "早鸟折扣", "2026-11-15", True,
     "早鸟活动通常附带较严格的退改限制。本文说明如何评估「折扣是否值得锁定」。"),
    ("d2", "会员日价格波动观察：固定促销节点的规律", "多家航司", "会员日", "每月循环", False,
     "会员日是价格波动的常见节点。我们按月跟踪主要航司的会员日安排与价格表现。"),
    ("d3", "中转联程组合优惠：联程票与分开购票的价差分析", "示例航空 CZ", "联程优惠", "2026-12-31", False,
     "联程票在行李直挂与改签保障上有优势，价格未必最低。是否需要为保障多付差价，本文给出判断框架。"),
    ("d4", "错峰出行指南：非高峰日期的价格洼地", "全行业", "错峰出行", "长期有效", True,
     "同一航线在周中与周末的价差往往明显。本文说明如何识别错峰窗口。"),
    ("d5", "信用卡与出行权益：积分兑换机票的适用场景", "多家银行", "权益兑换", "长期有效", False,
     "积分兑换机票的价值取决于兑换比例与可用舱位，并非所有场景都划算。"),
    ("d6", "学生与长者优惠：特殊人群购票的证件与限制", "多家航司", "人群优惠", "长期有效", False,
     "特殊人群优惠通常需要满足年龄与证件条件，且退改限制较多，购票前需逐条确认。"),
]

# ----------------------------------------------------------------------
# 文章注册表
# ----------------------------------------------------------------------
# 日更文章在此登记一条即可，其余（文章页 HTML / 所属栏目列表 / sitemap.xml /
# 站内搜索索引）全部由 build.py 自动处理。沿用既有页面模板与样式，不新增设计。
#
# 字段说明：
#   slug            产出 <slug>.html
#   drafts          草稿候选文件名（相对 ../drafts/，按顺序取第一个存在的）
#   column          所属栏目页文件名（决定面包屑与导航高亮、栏目列表归属）
#   column_name     栏目中文名
#   date            文章发布日期
#   review/scope    E-E-A-T 下次复核日期与复核类别
#   keywords        Article JSON-LD 的 keywords
#   cat_label       栏目列表里显示的标签
#   summary         栏目列表里的一句话摘要
#   about_note      文末「关于本文」段落正文
#   head_desc_extra <title> 之外补充进 meta description 的句子
# ----------------------------------------------------------------------
ARTICLES = [
    {
        "slug": "best-time-to-buy",
        "drafts": ["best-time-to-buy-2026-10-10-v2.md", "best-time-to-buy-2026-10-10.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-10",
        "review": STAMP["next_review_rule"],
        "scope": "规则与攻略",
        "title_fallback": "机票什么时候买最便宜",
        "head_desc_extra": "本文按国内/国际、淡旺季、周内与日内时段给出完整时间表，并说明价格规律与避坑要点。",
        "keywords": "机票什么时候买最便宜,机票提前多久买,机票价格规律,国内机票,国际机票",
        "cat_label": "购票技巧",
        "summary": "为什么「提前 30 天」不是一个通用答案。",
        "about_note": "本文为机票.CC「出行攻略」栏目的价格规律专题，文中价格为公开渠道整理的参考区间，"
                      "波动频繁，请以航空公司官方渠道实时公示为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "post-holiday-low-fares",
        "drafts": ["post-holiday-low-fares-2026-10-11.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-10-11",
        "review": STAMP["next_review_price"],
        "scope": "数据",
        "title_fallback": "节后机票价格降三成",
        "meta_title": "节后机票价格降三成：错峰出行低价窗口怎么抓-机票.CC",
        "head_desc_extra": "文中含节后错峰时间结构表、主要客源地低价航线样本、下单前核对清单与错峰购票 FAQ。",
        "keywords": "节后机票价格,错峰出行,低价机票什么时候买,机票淡季,节后特价机票",
        "cat_label": "错峰出行",
        "summary": "平均支付价较十一低三成以上——窗口边界、航线结构与核对清单。",
        "about_note": "本文为机票.CC「优惠活动」栏目的错峰出行专题，文中价格均为公开渠道整理的参考区间，"
                      "标注统计口径与时间范围；价格实时变动，请以航空公司官方渠道实时展示为准。"
                      "本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "winter-schedule-2026",
        "drafts": ["winter-schedule-2026-2026-10-11.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-10-11",
        "review": STAMP["next_review_rule"],
        "scope": "规则与动态",
        "title_fallback": "冬春航季10月25日换季",
        "meta_title": "冬春航季10月25日换季：新开航线与班次调整怎么影响购票-机票.CC",
        "head_desc_extra": "文中含换季机制说明、新开与加密航线方向表、跨航季购票四个实操建议与 FAQ。",
        "keywords": "冬春航季,航班换季,新开航线,航线加密,换季航班时刻",
        "cat_label": "航季换季",
        "summary": "10 月 25 日换季：直飞保留、班次密度与时刻的三重变化怎么应对。",
        "about_note": "本文为机票.CC「航线资讯」栏目的换季专题，文中航线与班次信息整理自公开渠道，"
                      "以各航司最终执行的航班计划为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "flight-vs-train",
        "drafts": ["flight-vs-train-2026-10-11.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-11",
        "review": STAMP["next_review_rule"],
        "scope": "规则与攻略",
        "title_fallback": "机票比高铁便宜时怎么选",
        "meta_title": "机票比高铁便宜时怎么选：一张决策清单算清总成本-机票.CC",
        "head_desc_extra": "文中含五种成本维度对比表、机票占优场景表与下单前六步决策清单。",
        "keywords": "机票比高铁便宜,机票和高铁怎么选,机票总成本,门到门时间,低价机票攻略",
        "cat_label": "比价决策",
        "summary": "裸价便宜不等于总成本便宜：五个维度、六步清单把账算清。",
        "about_note": "本文为机票.CC「出行攻略」栏目的比价决策专题，文中价格均为公开渠道整理的参考区间，"
                      "标注统计口径与时间范围；机票与高铁价格实时变动，请以官方渠道为准。"
                      "本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "winter-airline-capacity",
        "drafts": ["winter-airline-capacity-2026-10-11.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-10-11",
        "review": STAMP["next_review_rule"],
        "scope": "规则与动态",
        "title_fallback": "冬春航季航司运力调整",
        "meta_title": "冬春航季航司运力调整：国际航班增长与购票机会在哪-机票.CC",
        "head_desc_extra": "文中含运力变化类型表、国际航线方向表，以及换季动态转化为购票决策的四条思路。",
        "keywords": "冬春航季运力,航司运力调整,国际航班恢复,国际机票什么时候买,换季购票",
        "cat_label": "航季调整",
        "summary": "国内平稳、国际恢复：运力增量在哪，价格洼地就在哪。",
        "about_note": "本文为机票.CC「航司动态」栏目的换季运力专题，文中运力与航线信息整理自公开渠道并标注时间口径，"
                      "各航司最终执行计划可能调整，请以官方渠道为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "fuel-surcharge",
        "drafts": ["fuel-surcharge-2026-10-10.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-10",
        "review": STAMP["next_review_price"],
        "scope": "数据",
        "title_fallback": "机票燃油附加费上调",
        "meta_title": "机票燃油附加费10月10日起上调：机票预定该提前还是再等-机票.CC",
        "head_desc_extra": "文中含新旧征收标准对照、2026 年内调价轨迹、节后票价区间参考，以及「该提前还是再等」的判断清单。",
        "keywords": "机票燃油附加费上调,机票预定,机票预订什么时候买,燃油附加费怎么算,机建燃油费,节后机票价格",
        "cat_label": "价格解读",
        "summary": "附加费涨 10–20 元，基础票价降数百元——净成本账怎么算？",
        "about_note": "本文为机票.CC「出行攻略」栏目的价格构成解读，文中价格与附加费标准均整理自公开渠道，"
                      "并标注统计口径与时间范围；相关政策随时可能调整，请以航空公司官方渠道与出票页面展示为准。"
                      "本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "airline-membership-promotions-nov-2026",
        "drafts": ["airline-membership-promotions-nov-2026-10-12.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-10-12",
        "review": STAMP["next_review_rule"],
        "scope": "规则与活动",
        "title_fallback": "春秋会员权益调整 + 双 11 机票促销日历",
        "meta_title": "春秋航空会员权益调整 + 双 11 机票促销日历：11 月 4 日起这些购票规则变了-机票.CC",
        "head_desc_extra": "文中含春秋会员权益新旧对照表、双 11 促销航司一览、决策清单与六步净成本核算法。",
        "keywords": "春秋航空会员权益调整,双 11 机票促销,机票优惠活动,11 月机票什么时候买,航司会员折扣",
        "cat_label": "促销日历",
        "summary": "春秋会员权益 11 月 4 日调整，东航/厦航/春秋/深航/吉祥双 11 促销拉开——先搞清规则再下手。",
        "about_note": "本文为机票.CC「优惠活动」栏目的双 11 促销日历专题，文中促销信息整理自公开渠道并标注时间口径；"
                      "各航司活动场次、航线覆盖、退改规则可能随时调整，请以航司或平台活动页实时展示为准。"
                      "本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "ticket-price-composition",
        "drafts": ["ticket-price-composition-2026-10-12.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-12",
        "review": STAMP["next_review_price"],
        "scope": "规则与数据",
        "title_fallback": "一张机票的总价由什么构成",
        "meta_title": "一张机票的总价由什么构成：基础票价、机建、燃油费之外还有什么-机票.CC",
        "head_desc_extra": "文中含机票总价构成表、不同舱位费用对比示例、隐藏成本核算法与下单前六步核对清单及 FAQ。",
        "keywords": "机票总价构成,机建燃油费怎么算,机票票价组成,低价机票行李额,含税总价",
        "cat_label": "价格解读",
        "summary": "基础票价 + 机建 + 燃油 + 可选服务：四件套拆完，才知道省在哪、贵在哪。",
        "about_note": "本文为机票.CC「出行攻略」栏目的总价构成解读，文中价格与收费标准均整理自公开渠道并标注口径，"
                      "实时变动，请以航空公司官方渠道与出票页面展示为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "hainan-routes-october",
        "drafts": ["hainan-routes-october-2026-10-12.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-10-12",
        "review": STAMP["next_review_rule"],
        "scope": "动态与规则",
        "title_fallback": "三亚、博鳌航线密集上新",
        "meta_title": "三亚、博鳌航线密集上新：10月海南进出港航班变化与购票参考-机票.CC",
        "head_desc_extra": "文中含三亚国际复航航线时刻表、博鳌机场新航季航线一览与新开航线购票核对清单及 FAQ。",
        "keywords": "三亚国际航线复航,博鳌机场新航线,海南机票,三亚吉隆坡航线,第五航权航线",
        "cat_label": "航线动态",
        "summary": "三亚国际线复航提速、博鳌冬春航季批量上新：海南进出港的班期时刻怎么用。",
        "about_note": "本文为机票.CC「航线资讯」栏目的海南航线动态专题，文中航线、班期与时刻信息整理自官方与媒体公开渠道，"
                      "以各航司与机场最终执行的航班计划为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "red-eye-early-flights",
        "drafts": ["red-eye-early-flights-2026-10-12.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-12",
        "review": STAMP["next_review_rule"],
        "scope": "规则与攻略",
        "title_fallback": "红眼航班与早晚班机怎么选",
        "meta_title": "红眼航班与早晚班机怎么选：时刻、价格与接驳的取舍清单-机票.CC",
        "head_desc_extra": "文中含四档时刻得失对照表、隐藏成本核算法与买早晚班机前六步核对清单及 FAQ。",
        "keywords": "红眼航班,早晚班机怎么选,红眼航班便宜吗,早班机赶不上,航班时刻选择",
        "cat_label": "时刻选择",
        "summary": "省下的票价里有一部分会转嫁到接驳、酒店与精力上——四档时刻得失一次算清。",
        "about_note": "本文为机票.CC「出行攻略」栏目的时刻选择专题，文中价格倾向与时段划分为公开信息整理的经验参考，"
                      "具体以各航司实时价格与时刻为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "airline-updates-oct-12",
        "drafts": ["airline-updates-oct-12-2026-10-12.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-10-12",
        "review": STAMP["next_review_rule"],
        "scope": "动态与规则",
        "title_fallback": "10月中旬航司新动作",
        "meta_title": "北京大兴直飞天水、青岛-温哥华复航：10月中旬航司新动作与购票参考-机票.CC",
        "head_desc_extra": "文中含 10 月中旬航司新开与复航航线一览、新航线首发期购买思路与核对清单及 FAQ。",
        "keywords": "北京大兴天水直飞,青岛温哥华航线,新航线开通,航司新航线怎么买,冬春航季新航线",
        "cat_label": "新开航线",
        "summary": "大兴-天水直飞、青岛-温哥华复航、柳州澜沧上新：首发期的购票思路与核对清单。",
        "about_note": "本文为机票.CC「航司动态」栏目的新航线动态专题，文中航线与班期信息整理自航司及媒体公开渠道，"
                      "以各航司最终执行的航班计划为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "budget-fare-true-total",
        "drafts": ["budget-fare-true-total-2026-10-13.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-13",
        "review": STAMP["next_review_price"],
        "scope": "数据",
        "title_fallback": "两百多元的机票最后要付多少",
        "meta_title": "两百多元的机票最后要付多少：燃油附加费上调后的捡漏总价账-机票.CC",
        "head_desc_extra": "文中含节后低价航线样本表、机建与燃油附加费两档标准、三档含税总价算账示例与下单前隐性成本清单及 FAQ。",
        "keywords": "两百多元机票,机票含税总价,燃油附加费标准,节后特价机票,捡漏机票怎么算",
        "cat_label": "含税总价",
        "summary": "裸票价之外再加 100–140 元税费：机建与燃油两档标准、三笔总价账与隐性成本一次算清。",
        "about_note": "本文为机票.CC「出行攻略」栏目的含税总价专题，文中价格为公开报道样本整理的参考区间并标注口径，"
                      "实时变动，请以航空公司官方渠道与支付页面实时展示为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "new-international-routes-mid-oct",
        "drafts": ["new-international-routes-mid-oct-2026-10-13.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-10-13",
        "review": STAMP["next_review_rule"],
        "scope": "动态与规则",
        "title_fallback": "近期国际航线上新怎么买",
        "meta_title": "广州直飞亚的斯亚贝巴开航、宁波复航普吉岛：近期国际航线上新怎么买-机票.CC",
        "head_desc_extra": "文中含三条新开复航国际航线的班期时刻表、逐条购票要点与新航线首发期四步购票法及 FAQ。",
        "keywords": "广州亚的斯亚贝巴航线,宁波普吉岛复航,国际新航线怎么买,新航线开航优惠,冬春航季国际航线",
        "cat_label": "国际航线",
        "summary": "亚的斯亚贝巴开航、普吉岛复航、河内—杭州恢复：班期时刻与首发期购票要点。",
        "about_note": "本文为机票.CC「航线资讯」栏目的国际航线动态专题，文中航线、班期与时刻信息整理自航司公告与媒体公开渠道，"
                      "以各航司最终执行的航班计划为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "autumn-break-family-booking",
        "drafts": ["autumn-break-family-booking-2026-10-13.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-13",
        "review": STAMP["next_review_rule"],
        "scope": "规则与攻略",
        "title_fallback": "秋假家庭出游机票怎么买",
        "meta_title": "秋假家庭出游机票怎么买：远期预订量增长四成后的锁票与退改策略-机票.CC",
        "head_desc_extra": "文中含当前窗口三组数据对比、儿童婴儿票价税费表、按行程确定度分档的锁票策略与退改核对清单及 FAQ。",
        "keywords": "秋假机票怎么买,家庭出游机票,儿童机票价格,机票退改规则,远期机票预订",
        "cat_label": "家庭出行",
        "summary": "远期预订量涨四成：按行程确定度分三档锁票，先用舱位差价对冲改期成本。",
        "about_note": "本文为机票.CC「出行攻略」栏目的家庭购票专题，文中数据为公开报道监测口径、票价规则为通行做法整理，"
                      "具体以各航司规则与出票页面展示为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "airlines-winter-season-prep",
        "drafts": ["airlines-winter-season-prep-2026-10-13.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-10-13",
        "review": STAMP["next_review_rule"],
        "scope": "动态与规则",
        "title_fallback": "冬春航季倒计时：航线与产品调整盘点",
        "meta_title": "冬春航季倒计时：乌鲁木齐航空航线新增复航与航司产品上新盘点-机票.CC",
        "head_desc_extra": "文中含换季机制三影响、乌鲁木齐航空 42 条航线布局观察、航司差异化产品选购要点与跨换季购票核对清单及 FAQ。",
        "keywords": "冬春航季换季,乌鲁木齐航空冬航季,航司产品上新,换季机票怎么买,分人群特惠票",
        "cat_label": "换季前瞻",
        "summary": "10 月 25 日换季前一周：航线新增复航、产品上新与跨换季购票的六步核对清单。",
        "about_note": "本文为机票.CC「航司动态」栏目的换季前瞻专题，文中航线计划与产品信息整理自航司公告及媒体公开渠道，"
                      "以各航司最终执行的航班计划与官方公示为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "capital-airlines-transit-perks",
        "drafts": ["capital-airlines-transit-perks-2026-10-14.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-10-14",
        "review": STAMP["next_review_rule"],
        "scope": "权益与规则",
        "title_fallback": "国际中转免费住宿与空铁联运补贴怎么用",
        "meta_title": "国际中转免费住宿与空铁联运补贴：冬春航季中转权益怎么用-机票.CC",
        "head_desc_extra": "文中含三类中转权益适用条件表、联程票与分开购票对比、权益使用五步清单与 FAQ。",
        "keywords": "国际中转免费住宿,空铁联运补贴,机票中转权益,国际联程客票,冬春航季新航线",
        "cat_label": "中转权益",
        "summary": "免费住宿一晚、火车票最高报销 400 元：中转权益的适用条件与操作要点。",
        "about_note": "本文为机票.CC「优惠活动」栏目的中转权益专题，文中权益均为航司公告与媒体公开报道口径，"
                      "不同航线、舱位适用条件不同且可能随航季调整，请以各航司官网、官方客服与出票页面实时展示为准。"
                      "本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "chengdu-tianfu-winter-new-routes",
        "drafts": ["chengdu-tianfu-winter-new-routes-2026-10-14.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-10-14",
        "review": STAMP["next_review_rule"],
        "scope": "动态与规则",
        "title_fallback": "成都天府冬春航季上新怎么买",
        "meta_title": "成都天府冬春航季上新：喀什阿勒泰直飞、柳州邢台新航线怎么买-机票.CC",
        "head_desc_extra": "文中含新开国内航线班期时刻表、国际方向加密解读、新航线首发期四个判断维度与购票核对清单及 FAQ。",
        "keywords": "成都天府新航线,成都飞喀什,成都飞阿勒泰,冬春航季新航线,新航线怎么买",
        "cat_label": "新开航线",
        "summary": "喀什每周三班、阿勒泰天天直飞、伊斯坦布尔天天班：新航线班期时刻与首发期购票法。",
        "about_note": "本文为机票.CC「航线资讯」栏目的新开航线专题，文中航线、班期与时刻信息整理自航司公告及媒体公开渠道，"
                      "以各航司最终执行的航班计划为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "canton-fair-flights-guide",
        "drafts": ["canton-fair-flights-guide-2026-10-14.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-14",
        "review": STAMP["next_review_rule"],
        "scope": "攻略与规则",
        "title_fallback": "广交会期间飞广州怎么买票",
        "meta_title": "广交会期间飞广州怎么买票：商旅错峰、备选机场与通关提速要点-机票.CC",
        "head_desc_extra": "文中含展会期客流结构表、备选机场方案对比、白云机场保障措施盘点与购票核对清单及 FAQ。",
        "keywords": "广交会机票,广交会期间飞广州,展会商旅购票,白云机场广交会,备选机场高铁方案",
        "cat_label": "商旅出行",
        "summary": "10 月 15 日开幕后二十来天：客流高峰结构、错峰买法、备选机场与机场保障一次理清。",
        "about_note": "本文为机票.CC「出行攻略」栏目的展会商旅专题，文中保障措施为机场与媒体公开报道口径，"
                      "可能动态调整，请以白云机场官方渠道实时发布为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "baiyun-three-intl-routes-oct",
        "drafts": ["baiyun-three-intl-routes-oct-2026-10-14.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-10-14",
        "review": STAMP["next_review_rule"],
        "scope": "动态与规则",
        "title_fallback": "白云机场10月新开三条国际航线",
        "meta_title": "广州白云机场10月新开三条国际航线：班期时刻与购票要点-机票.CC",
        "head_desc_extra": "文中含三条新航线班期一览表、经停长沙的非洲航线时刻表、乘坐新开国际航线核对清单与 FAQ。",
        "keywords": "白云机场新航线,广州雅加达航线,海参崴广州航线,广交会国际航线,新航线购票要点",
        "cat_label": "新开航线",
        "summary": "亚的斯亚贝巴、雅加达、海参崴三条新线的班期时刻与开航初期购票要点。",
        "about_note": "本文为机票.CC「航司动态」栏目的新开航线专题，文中航线、班期与时刻信息整理自新华社、广州日报等公开报道，"
                      "以各航司最终执行的航班计划与官方公示为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "flight-booking-tips",
        "drafts": ["flight-booking-tips-2026-10-15.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-15",
        "review": STAMP["next_review_rule"],
        "scope": "规则与攻略",
        "title_fallback": "机票预订技巧",
        "meta_title": "机票预订技巧：从搜索到出票的 9 个关键动作（2026 实用版）-机票.CC",
        "head_desc_extra": "文中含预订全流程对照表、比价要素表、下单核对清单、常见错误对照与 6 条预订 FAQ。",
        "keywords": "机票预订技巧,机票怎么订,订机票流程,机票预订注意事项,机票出票后要做什么,机票比价看什么",
        "cat_label": "购票技巧",
        "summary": "从搜索、比价、下单到出票验票：9 个能直接照做的动作，避开大多数多花的钱。",
        "about_note": "本文为机票.CC「出行攻略」栏目的机票预订流程专题，文中流程与规则为通用科普整理，"
                      "不同航司与渠道存在差异，请以航空公司官方渠道及实际购票页面实时展示为准。"
                      "本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "cheap-flights-how-to",
        "drafts": ["cheap-flights-how-to-2026-10-15.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-15",
        "review": STAMP["next_review_rule"],
        "scope": "规则与攻略",
        "title_fallback": "特价机票怎么买",
        "meta_title": "特价机票怎么买才靠谱？低价舱、促销节奏与捡漏的正确姿势-机票.CC",
        "head_desc_extra": "文中含低价来源对照表、促销节点节奏表、6 个捡漏动作与隐性成本检查清单及 FAQ。",
        "keywords": "特价机票怎么买,特价机票,便宜机票怎么买,机票促销时间,机票捡漏技巧,低价机票靠谱吗",
        "cat_label": "特价票",
        "summary": "低价舱、促销与清仓三类来源怎么分辨，以及 6 个能做成习惯的捡漏动作。",
        "about_note": "本文为机票.CC「出行攻略」栏目的特价机票专题，文中价格为公开渠道整理的参考区间，"
                      "标注统计口径与时间范围；价格实时变动，请以航空公司官方渠道实时展示为准。"
                      "本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "flight-booking-money-saving",
        "drafts": ["flight-booking-money-saving-2026-10-15.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-15",
        "review": STAMP["next_review_rule"],
        "scope": "规则与攻略",
        "title_fallback": "机票省钱攻略",
        "meta_title": "机票省钱攻略：票价之外的 10 个能省环节与核对清单-机票.CC",
        "head_desc_extra": "文中含机票成本构成表、10 个省钱环节清单、伪省钱风险对照表与不同人群省钱重点。",
        "keywords": "机票省钱攻略,买机票怎么省钱,机票省钱技巧,机票附加费用,机票怎么买最划算,机票行李费怎么省",
        "cat_label": "省钱攻略",
        "summary": "把一张票的总成本拆开，逐项优化，通常比单纯比价更见效。",
        "about_note": "本文为机票.CC「出行攻略」栏目的机票省钱专题，文中成本分类与金额为说明结构的示意，"
                      "不构成报价；实际费用因航司、航线与舱位而异，请以官方渠道实时展示为准。"
                      "本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "flight-booking-mistakes",
        "drafts": ["flight-booking-mistakes-2026-10-15.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-15",
        "review": STAMP["next_review_rule"],
        "scope": "规则与攻略",
        "title_fallback": "订机票常见错误与避坑清单",
        "meta_title": "订机票最容易犯的 12 个错误：从姓名拼写到证件有效期-机票.CC",
        "head_desc_extra": "文中含三环节错误对照表、问题处理紧迫度表、逐项核对清单与出错后处理路径及 FAQ。",
        "keywords": "机票预订注意事项,订机票避坑,机票姓名拼错怎么办,重复购票怎么办,机票退改签陷阱,机票核对清单",
        "cat_label": "避坑指南",
        "summary": "姓名、证件、重复下单、退改规则——12 个高频错误与一份能挡掉它们的核对清单。",
        "about_note": "本文为机票.CC「出行攻略」栏目的订票避坑专题，文中规则与提示为公开信息归纳，"
                      "能否处理与处理结果取决于航司规则和票种，请以航空公司官方答复为准。"
                      "本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "round-trip-vs-oneway",
        "drafts": ["round-trip-vs-oneway-2026-10-15.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-15",
        "review": STAMP["next_review_rule"],
        "scope": "规则与攻略",
        "title_fallback": "往返票还是单程票",
        "meta_title": "往返票还是单程票？多段组合购票的决策方法与场景对照-机票.CC",
        "head_desc_extra": "文中含四种票型对照表、场景决策速查表、中转保障差异说明与组合购票核对清单及 FAQ。",
        "keywords": "往返票还是单程票,往返票和单程票哪个便宜,开口票是什么,联程票和分段买区别,机票组合购票,中转机票行李直挂",
        "cat_label": "购票技巧",
        "summary": "单程、往返、开口、联程四种票型怎么选，以及中转时该选联程还是分段买。",
        "about_note": "本文为机票.CC「出行攻略」栏目的票型选择专题，文中票型与规则为通用科普整理，"
                      "是否提供对应票型及具体价格需按航线查询，请以航空公司官方渠道实时展示为准。"
                      "本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "haikou-malaysia-routes",
        "drafts": ["haikou-malaysia-routes-2026-10-16.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-10-16",
        "review": STAMP["next_review_rule"],
        "scope": "航线与动态",
        "title_fallback": "海口往返马来西亚航线加密至一周19班",
        "meta_title": "海口往返马来西亚航线加密至一周19班：古晋槟城复航后的购票要点-机票.CC",
        "head_desc_extra": "文中含复航航线班期时刻表、四航点行程定位表、三种购票思路对照表与下单前核对清单及 FAQ。",
        "keywords": "海口飞马来西亚,海口古晋航线,海口槟城航线,九元航空海口,东南亚机票怎么买,马来西亚航线复航",
        "cat_label": "国际航线",
        "summary": "古晋槟城复航后海口联通马来西亚增至4城：班期、时刻与购票思路拆解。",
        "about_note": "本文为机票.CC「航线资讯」栏目的东南亚航线专题，文中航线、班期与时刻信息整理自公开渠道，"
                      "以航空公司最终执行的航班计划为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "shandong-airlines-winter-31",
        "drafts": ["shandong-airlines-winter-31-2026-10-16.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-10-16",
        "review": STAMP["next_review_rule"],
        "scope": "航线与动态",
        "title_fallback": "山航冬春航季新增加密31条航线",
        "meta_title": "山航冬春航季新增加密31条航线：济青中转升级后的购票要点-机票.CC",
        "head_desc_extra": "文中含航线方向分类表、典型出行场景对照表、换季前后购票时间点表与核对清单及 FAQ。",
        "keywords": "山航冬春航季,山东航空新航线,济南青岛中转,10月25日换季,航线加密,首尔航线加密",
        "cat_label": "航季换季",
        "summary": "31条新增加密航线怎么用：直飞替代、通程中转与换季购票节奏。",
        "about_note": "本文为机票.CC「航司动态」栏目的换季运力专题，文中航线与中转权益信息整理自公开渠道，"
                      "以山东航空官方渠道发布的最终航班计划为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "season-change-ticket-guide",
        "drafts": ["season-change-ticket-guide-2026-10-16.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-16",
        "review": STAMP["next_review_rule"],
        "scope": "规则与攻略",
        "title_fallback": "换季日已出票旅客怎么应对航班时刻变更",
        "meta_title": "10月25日换季日临近：已出票旅客怎么应对航班时刻变更-机票.CC",
        "head_desc_extra": "文中含换季变更类型表、订单风险分级方法、三个核对节点清单与变更处理流程及 FAQ。",
        "keywords": "航班换季时刻变更,航班取消改签,换季机票怎么办,航班时刻变更退票,已出票航班调整",
        "cat_label": "退改指南",
        "summary": "换季变更三类情形、三个核对节点与一套完整的改签退票决策流程。",
        "about_note": "本文为机票.CC「出行攻略」栏目的换季应对专题，文中方法为公开信息归纳整理，"
                      "具体办理标准取决于各航司规则与票种，请以航空公司官方答复为准。"
                      "本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "southeast-asia-nov-fares",
        "drafts": ["southeast-asia-nov-fares-2026-10-16.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-10-16",
        "review": STAMP["next_review_price"],
        "scope": "数据与活动",
        "title_fallback": "11月错峰东南亚价格窗口解读",
        "meta_title": "11月错峰东南亚：航线密集复航后的价格窗口与优惠解读-机票.CC",
        "head_desc_extra": "文中含错峰供需时段表、三类人群购票策略表、促销核对清单与总成本核算思路及 FAQ。",
        "keywords": "11月机票便宜吗,东南亚机票错峰,复航航线促销,双11机票优惠,东南亚淡季机票,错峰出行攻略",
        "cat_label": "错峰出行",
        "summary": "供给增量遇上需求淡季：识别11月东南亚价格窗口的方法与优惠核对清单。",
        "about_note": "本文为机票.CC「优惠活动」栏目的错峰专题，文中价格表现均为定性规律描述，"
                      "票价实时变动，促销规则以各航司官方渠道发布为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "new-routes-before-winter-season",
        "drafts": ["new-routes-before-winter-season-2026-10-17.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-10-17",
        "review": STAMP["next_review_rule"],
        "scope": "航线与动态",
        "title_fallback": "换季前一周新航线密集官宣怎么买",
        "meta_title": "换季前一周新航线密集官宣：南宁盐城、合肥揭阳、郑州喀什直飞怎么买-机票.CC",
        "head_desc_extra": "文中含本轮官宣航线班期时刻表、购票时间点表、经停串联行程适配表与核对清单及 FAQ。",
        "keywords": "南宁盐城航线,合肥揭阳航线,郑州喀什直飞,冬春航季新航线,新航线怎么买,换季新航线",
        "cat_label": "新航线上新",
        "summary": "南宁—盐城、合肥—揭阳、郑州—喀什直飞三案例拆解：班期时刻、购票时间点与班期衔接。",
        "about_note": "本文为机票.CC「航线资讯」栏目的换季新航线专题，文中班期与时刻均整理自航司及地方政府"
                      "公开通稿，属计划安排，以航司官方销售系统为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "chongqing-airlines-winter-renewal",
        "drafts": ["chongqing-airlines-winter-renewal-2026-10-17.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-10-17",
        "review": STAMP["next_review_rule"],
        "scope": "航线与动态",
        "title_fallback": "重庆航空冬春航季焕新62条航线",
        "meta_title": "重庆航空冬春航季焕新62条航线：新开重庆至三明等航线后的购票要点-机票.CC",
        "head_desc_extra": "文中含航线指标解读表、新开航线形态表、新航点接驳表与换季核对清单及 FAQ。",
        "keywords": "重庆航空冬春航季,重庆至三明航线,重庆到芒市复航,经停串联航线,换季购票,重庆航空新航线",
        "cat_label": "航季换季",
        "summary": "62条航线53城的新开、恢复、加密三类调整拆解，附新航点落地接驳思路。",
        "about_note": "本文为机票.CC「航司动态」栏目的换季运力专题，文中航线与班期信息整理自公开报道，"
                      "以重庆航空官方渠道发布的最终航班计划为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "ice-snow-warm-winter-booking",
        "drafts": ["ice-snow-warm-winter-booking-2026-10-17.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-17",
        "review": STAMP["next_review_price"],
        "scope": "规则与攻略",
        "title_fallback": "冰雪游避寒游航班加密后的购票攻略",
        "meta_title": "冰雪游避寒游航班加密：乌鲁木齐哈尔滨三亚航线怎么买更划算-机票.CC",
        "head_desc_extra": "文中含运力增投方向表、冰雪游出行窗口表、避寒方案对比表与决策清单及 FAQ。",
        "keywords": "乌鲁木齐机票,哈尔滨机票什么时候买,三亚机票攻略,避寒游航线,冰雪游航班,冬春航季运力",
        "cat_label": "购票时机",
        "summary": "运力增量方向拆解：冰雪游与避寒游两类目的地的窗口、方案与提前量决策。",
        "about_note": "本文为机票.CC「出行攻略」栏目的冬春出行专题，运力数据为公开报道的计划航班量口径，"
                      "票价实时变动，时段与窗口为定性归纳。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "eastair-air-rail-booking-deal",
        "drafts": ["eastair-air-rail-booking-deal-2026-10-17.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-10-17",
        "review": STAMP["next_review_price"],
        "scope": "数据与活动",
        "title_fallback": "东航空铁联订规则与使用要点",
        "meta_title": "东航空铁联订怎么用：机票火车票一次下单，联订惠价规则与使用要点-机票.CC",
        "head_desc_extra": "文中含联订与分段购票对比表、国内国际场景表、适用人群清单与使用核对要点及 FAQ。",
        "keywords": "空铁联订,空铁联运,东航联订惠价,机票火车票一起买,中转联运产品,空铁组合出行",
        "cat_label": "联运优惠",
        "summary": "一次下单买机票和火车票：联订惠价规则、适用场景与分段购票的对比决策。",
        "about_note": "本文为机票.CC「优惠活动」栏目的联运产品专题，产品规则与覆盖数据整理自公开报道，"
                      "减免幅度为官方公布规则上限，以航司官方渠道实时显示为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "hochiminh-shanghai-daily-flight",
        "drafts": ["hochiminh-shanghai-daily-flight-2026-10-18.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-10-18",
        "review": STAMP["next_review_rule"],
        "scope": "航线与动态",
        "title_fallback": "上海直飞胡志明市每日一班怎么买",
        "meta_title": "上海直飞胡志明市开航：每日一班时刻表与购票要点-机票.CC",
        "head_desc_extra": "文中含航线信息表、促销核对表、换季时间点表、红眼时刻适配分析、下单核对清单与 FAQ。",
        "keywords": "上海直飞胡志明市,胡志明市机票,上海浦东胡志明航线,越南航线,新航线开航,国际直飞怎么买",
        "cat_label": "国际航线上新",
        "summary": "每日直飞新航线拆解：班期时刻、开航促销口径与红眼时刻的适配判断。",
        "about_note": "本文为机票.CC「航线资讯」栏目的国际航线上新专题，航线班期、时刻与促销规则整理自"
                      "中国民航网公开报道，以航司官方销售系统为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "xian-zhanjiang-direct-flight",
        "drafts": ["xian-zhanjiang-direct-flight-2026-10-18.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-10-18",
        "review": STAMP["next_review_rule"],
        "scope": "航线与动态",
        "title_fallback": "东航新开西安至湛江直飞航线购票要点",
        "meta_title": "东航新开西安至湛江直飞航线：10月25日起每日一班，购票要点-机票.CC",
        "head_desc_extra": "文中含去返程时刻表、三个使用场景、购票四要点表、换季窗口建议与下单核对清单及 FAQ。",
        "keywords": "西安到湛江机票,湛江吴川机场,东航新航线,西安湛江直飞,冬春航季新航线,避寒游机票",
        "cat_label": "航季换季",
        "summary": "10月25日起每日一班：时刻形态、避寒与中转三个场景、新航线购票要点与时间窗。",
        "about_note": "本文为机票.CC「航司动态」栏目的换季新航线专题，航班号、班期与时刻整理自西安日报"
                      "公开报道，以东方航空官方渠道为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "stopover-vs-direct-flight",
        "drafts": ["stopover-vs-direct-flight-2026-10-18.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-18",
        "review": STAMP["next_review_rule"],
        "scope": "规则与攻略",
        "title_fallback": "经停航班怎么买值不值",
        "meta_title": "经停航班怎么买：换季新开的经停航线，比直飞慢多久、值不值-机票.CC",
        "head_desc_extra": "文中含直飞经停中转对比表、场景选择表、时刻表解读三细节、下单核对清单与 FAQ。",
        "keywords": "经停航班,经停和直飞区别,经停要下飞机吗,经停航班行李,换季经停航线,经停和中转",
        "cat_label": "购票技巧",
        "summary": "经停航班的运行逻辑与判断框架：覆盖、价格、行李三个维度决定值不值。",
        "about_note": "本文为机票.CC「出行攻略」栏目的购票知识专题，文中航线案例整理自航司及地方媒体"
                      "公开报道，班期时刻以航司官方渠道为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "member-day-calendar-oct",
        "drafts": ["member-day-calendar-oct-2026-10-18.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-10-18",
        "review": STAMP["next_review_price"],
        "scope": "数据与活动",
        "title_fallback": "航司会员日日历与开航特惠核对方法",
        "meta_title": "航司会员日怎么用：换季前后的优惠日历与核对方法-机票.CC",
        "head_desc_extra": "文中含会员日日历表、近期开航特惠口径表、优惠叠加顺序、抢票实务要点与 FAQ。",
        "keywords": "航司会员日,东航会员日,南航会员日,开航特惠,机票优惠叠加,换季促销",
        "cat_label": "会员日",
        "summary": "会员日日历与三组开航特惠口径：叠加顺序、实务要点与下单核对方法。",
        "about_note": "本文为机票.CC「优惠活动」栏目的会员日专题，会员日日期与促销口径整理自公开报道，"
                      "「起价」均为官方公布促销起点价，数量有限、实时变动，以各航司官方渠道为准。"
                      "本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "chengdu-altay-three-daily",
        "drafts": ["chengdu-altay-three-daily-2026-10-19.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-10-19",
        "review": STAMP["next_review_price"],
        "scope": "航线与票价",
        "title_fallback": "成都直飞阿勒泰航线加密后的购票要点",
        "meta_title": "成都直飞阿勒泰航线加密：换季后最多一天三班，购票要点全梳理-机票.CC",
        "head_desc_extra": "文中含三家承运方航线结构表、票价口径说明、班次密度分析、下单核对清单与 FAQ。",
        "keywords": "成都直飞阿勒泰,阿勒泰机票,冬春航季新航线,直飞阿勒泰航班,阿勒泰雪季购票,换季航线加密",
        "cat_label": "新航线",
        "summary": "换季后成都最多一天三班直飞阿勒泰：航线结构、票价区间口径与下单核对要点。",
        "about_note": "本文为机票.CC「航线资讯」栏目的换季新航线专题，航线与票价信息整理自公开报道，"
                      "票价为查询时点样本区间、不含税费、实时变动，以航司官方渠道为准。"
                      "本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "hefei-winter-new-routes",
        "drafts": ["hefei-winter-new-routes-2026-10-19.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-10-19",
        "review": STAMP["next_review_rule"],
        "scope": "航司与航线",
        "title_fallback": "合肥新桥机场冬春航季新航线梳理",
        "meta_title": "合肥新桥机场冬春航季上新：东航新开运城惠州柳州、海航揭阳直飞购票要点-机票.CC",
        "head_desc_extra": "文中含东航安徽航线变化表、合肥—揭阳时刻表、购票要点与截载时间提醒、FAQ。",
        "keywords": "合肥新桥机场,冬春航季新航线,东航合肥航线,海航合肥揭阳,合肥直飞,换季航班计划",
        "cat_label": "航司动态",
        "summary": "东航安徽5机场47条航线的新增与加密、海航合肥—揭阳每日班时刻与购票要点。",
        "about_note": "本文为机票.CC「航司动态」栏目的换季航司盘点专题，班期与时刻整理自公开报道的新航季计划，"
                      "可能动态调整，以航司官方销售系统实时显示为准。"
                      "本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "checkin-cutoff-time-change",
        "drafts": ["checkin-cutoff-time-change-2026-10-19.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-19",
        "review": STAMP["next_review_rule"],
        "scope": "乘机规则",
        "title_fallback": "航班截载时间变化与晚到旅客应对方法",
        "meta_title": "航班截载时间怎么看：咸阳改25分钟、晚到旅客怎么办-机票.CC",
        "head_desc_extra": "文中含截载/登机口/起飞三概念对照表、晚到自救清单、误机处理路径与 FAQ。",
        "keywords": "航班截载时间,值机截止时间,西安咸阳机场值机,晚到旅客,误机怎么办,登机口关闭时间",
        "cat_label": "乘机攻略",
        "summary": "截载时间因机场航司而异且正在变化：三概念对照、自救清单与误机处理路径。",
        "about_note": "本文为机票.CC「出行攻略」栏目的乘机规则专题，截载时间信息整理自公开报道，"
                      "因机场、航司与航班类型而异且可能调整，出行前以官方公示为准。"
                      "本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "airport-promo-fares-guide",
        "drafts": ["airport-promo-fares-guide-2026-10-19.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-10-19",
        "review": STAMP["next_review_price"],
        "scope": "促销与规则",
        "title_fallback": "换季机场特价航线的解读与核对方法",
        "meta_title": "换季机场促销怎么看：特价航线样本解读与下单核对清单-机票.CC",
        "head_desc_extra": "文中含机场公告与航司活动对照表、特价航线样本数据、隐藏成本三笔账、六步核对清单与 FAQ。",
        "keywords": "机场特价机票,换季促销,特价航线,起价什么意思,特价票退改,新航线优惠",
        "cat_label": "促销解读",
        "summary": "机场换季特价公告的读法：两类促销来源、起价口径、隐藏成本与下单核对清单。",
        "about_note": "本文为机票.CC「优惠活动」栏目的促销解读专题，特价口径整理自机场公告等公开渠道，"
                      "「起价」均为公布价格下限，不含税费、数量有限、实时变动，以航司官方渠道为准。"
                      "本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "spring-festival-flight-booking-2027",
        "drafts": ["spring-festival-flight-booking-2027-2026-10-20.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-20",
        "review": STAMP["next_review_rule"],
        "scope": "购票策略",
        "title_fallback": "2027春运机票什么时候买",
        "meta_title": "2027春运机票什么时候买：春节2月6日，三个预订窗口与锁票策略-机票.CC",
        "head_desc_extra": "文中含2027春运关键日期表、U型价格曲线三窗口对照、高峰日替代日对照表、六步核对清单与 FAQ。",
        "keywords": "2027春运机票,春运机票什么时候买,春节机票预订,2027春节是哪天,春运抢票,春节机票价格规律",
        "cat_label": "节假日购票",
        "summary": "2027春节2月6日：U型价格曲线下三个预订窗口、高峰日替代日对照与锁票清单。",
        "about_note": "本文为机票.CC「出行攻略」栏目的春运购票专题，春节日期为公开历法信息，"
                      "放假与春运安排以有关部门公布为准；文中规律整理自历年公开报道，价格实时变动，以官方渠道为准。"
                      "本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "spring-airlines-intl-winter-2026",
        "drafts": ["spring-airlines-intl-winter-2026-2026-10-20.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-10-20",
        "review": STAMP["next_review_rule"],
        "scope": "航线与班期",
        "title_fallback": "春秋航空冬春航季国际线加密",
        "meta_title": "春秋航空冬春航季国际线加密：济州曼谷天天班与12月新航线购票要点-机票.CC",
        "head_desc_extra": "文中含换季后国际班期结构表、12月新开航线时点表、出港点比价对照与三步核对清单、FAQ。",
        "keywords": "春秋航空国际航线,冬春航季国际航班,济州天天班,曼谷直飞,石家庄飞济州,12月新开航线,普吉槟城直飞",
        "cat_label": "国际航线",
        "summary": "换季后济州曼谷胡志明转天天班、12月槟城普吉新线开航与石家庄出港起价的读法。",
        "about_note": "本文为机票.CC「航线资讯」栏目的国际航线换季专题，班期与开航日期整理自公开报道的新航季计划，"
                      "可能动态调整，以航司官方销售系统实时查询为准；「起价」不含税、数量有限。"
                      "本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "tianjin-air-winter-season-2026",
        "drafts": ["tianjin-air-winter-season-2026-2026-10-20.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-10-20",
        "review": STAMP["next_review_rule"],
        "scope": "航司与航线",
        "title_fallback": "天津航空冬春航季新开恢复加密59条航线",
        "meta_title": "天津航空冬春航季新开恢复加密59条航线：通航点扩至115个后的购票要点-机票.CC",
        "head_desc_extra": "文中含59条航线变化总表、出行场景核对表、换季购票时间节奏与四步核对清单、FAQ。",
        "keywords": "天津航空冬春航季,天津航空新航线,安阳丹东通航,天津直飞,支线航线购票,换季航班计划,避寒航线",
        "cat_label": "航司动态",
        "summary": "新开安阳丹东、重开8城、210余条航线115个通航点：航线结构变化与购票核对要点。",
        "about_note": "本文为机票.CC「航司动态」栏目的换季航司盘点专题，航线与通航点信息源自中国民航网2026年10月19日报道，"
                      "以航司官方销售系统实时查询为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "double11-flight-card-2026",
        "drafts": ["double11-flight-card-2026-2026-10-20.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-10-20",
        "review": STAMP["next_review_price"],
        "scope": "促销与规则",
        "title_fallback": "双11机票次卡上新怎么用",
        "meta_title": "双11机票次卡上新怎么用：航司次卡、随心飞与红包返场的规则解读-机票.CC",
        "head_desc_extra": "文中含次卡品类结构表、两类出行者比价演算表、下单前后操作节奏与四条条款核对要点、FAQ。",
        "keywords": "双11机票次卡,机票次卡是什么,随心飞怎么买,双11机票优惠,次卡退改规则,机票券包",
        "cat_label": "促销解读",
        "summary": "次卡三段式权益与两个风险、什么人适合买、与会员日新航线促销怎么搭配比较。",
        "about_note": "本文为机票.CC「优惠活动」栏目的促销规则解读专题，品类与条款信息整理自公开报道，"
                      "各商品价格与规则以活动页实时展示为准，不含任何购买链接。"
                      "本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "fuzhou-air-winter-new-routes",
        "drafts": ["fuzhou-air-winter-new-routes-2026-10-21.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-10-21",
        "review": STAMP["next_review_rule"],
        "scope": "航线与班期",
        "title_fallback": "福州航空冬春航季新开六条航线",
        "meta_title": "福州航空冬春航季新开六条航线：福州直飞哈尔滨复航后怎么买票-机票.CC",
        "head_desc_extra": "文中含六条新开与重开航线结构表、经停与替代方案对照表、冰雪季购票时点判断与下单核对清单、FAQ。",
        "keywords": "福州航空新航线,福州直飞哈尔滨,冬春航季新航线,福州飞长春,经停航班,冰雪机票什么时候买,福州机票",
        "cat_label": "航线扩容",
        "summary": "六条新线打通福建至东北西北走廊、直飞哈尔滨复航与经停结构的读法。",
        "about_note": "本文为机票.CC「航线资讯」栏目的换季航线扩容专题，航线与加密方向整理自东南网2026年10月20日报道，"
                      "班期与时刻以航司官方销售系统实时查询为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "hunan-airlines-winter-11-routes",
        "drafts": ["hunan-airlines-winter-11-routes-2026-10-21.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-10-21",
        "review": STAMP["next_review_rule"],
        "scope": "航司与航线",
        "title_fallback": "湖南航空冬航季新开11条航线",
        "meta_title": "湖南航空冬航季新开11条航线：长沙始发扩容后的购票要点-机票.CC",
        "head_desc_extra": "文中含11条新开航线场景表、冬游方向购票节奏表、初期票价窗口读法与四个核对动作、FAQ。",
        "keywords": "湖南航空新航线,长沙飞海口,长沙飞西双版纳,冬航季机票,新航线初期票价,客舱携宠,爱宠同行",
        "cat_label": "航司动态",
        "summary": "11条新线扩容长沙始发、换季初期价格窗口的读法与客舱携宠服务升级要点。",
        "about_note": "本文为机票.CC「航司动态」栏目的换季航司扩容专题，航线与服务信息整理自华声在线2026年10月20日报道，"
                      "以航司官方销售系统实时查询为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "pet-in-cabin-flight-booking",
        "drafts": ["pet-in-cabin-flight-booking-2026-10-21.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-21",
        "review": STAMP["next_review_rule"],
        "scope": "规则与攻略",
        "title_fallback": "宠物能带上飞机吗",
        "meta_title": "宠物能带上飞机吗：客舱携宠服务的购票流程与核对清单-机票.CC",
        "head_desc_extra": "文中含客舱携宠与有氧托运对比表、五步申请流程、常见误区清单与携宠购票FAQ。",
        "keywords": "宠物能带上飞机吗,客舱携宠,宠物托运机票,带宠物坐飞机流程,宠物乘机证明,爱宠同行,宠物航空箱要求",
        "cat_label": "特殊出行",
        "summary": "客舱携宠与有氧托运两条路径的选择、五步申请流程与下单前核对清单。",
        "about_note": "本文为机票.CC「出行攻略」栏目的携宠出行专题，服务信息引自公开报道，"
                      "各航司宠物运输政策差异较大且可能调整，请以拟乘航司官方公示为准。"
                      "本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "winter-season-new-route-promo",
        "drafts": ["winter-season-new-route-promo-2026-10-21.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-10-21",
        "review": STAMP["next_review_price"],
        "scope": "促销与规律",
        "title_fallback": "换季首周机票怎么捡漏",
        "meta_title": "换季首周机票怎么捡漏：新航线促销价的规律与核对清单-机票.CC",
        "head_desc_extra": "文中含换季时间节点与市场特征表、三类促销形态解读、四步比价节奏与下单前核对清单、FAQ。",
        "keywords": "换季机票捡漏,新航线促销价,冬春航季机票优惠,11月机票什么时候买,低价机票规律,机票促销怎么核对",
        "cat_label": "促销规律",
        "summary": "新航线头几周的促销规律、三类促销形态的核对方法与11月比价节奏。",
        "about_note": "本文为机票.CC「优惠活动」栏目的换季促销规律专题，航季数据与促销提示整理自财联社、川观新闻等公开报道，"
                      "不提供任何精确票价，实际价格以官方渠道实时查询为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "ruili-air-31-routes-winter",
        "drafts": ["ruili-air-31-routes-winter-2026-10-22.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-10-22",
        "review": STAMP["next_review_rule"],
        "scope": "航线与班期",
        "title_fallback": "苏南瑞丽航空冬春航季新开复飞31条航线",
        "meta_title": "苏南瑞丽航空冬春航季新开复飞31条航线：南京直飞昆明开航后的购票要点-机票.CC",
        "head_desc_extra": "文中含31条新开复飞航线方向结构表、购票决策对照表、云南与国际方向购票要点与下单前核对清单、FAQ。",
        "keywords": "苏南瑞丽航空,南京直飞昆明,冬春航季新航线,昆明西双版纳航线,泰国航线复飞,江苏航线,云南机票什么时候买",
        "cat_label": "航线扩容",
        "summary": "新开14条复飞17条、南京—昆明每日一班的读法与长三角云南方向的购票要点。",
        "about_note": "本文为机票.CC「航线资讯」栏目的换季航线扩容专题，航线与班期信息整理自中国民航网2026年10月21日报道，"
                      "以航司官方销售系统实时查询为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "china-southern-shanghai-winter-season",
        "drafts": ["china-southern-shanghai-winter-season-2026-10-22.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-10-22",
        "review": STAMP["next_review_rule"],
        "scope": "航司与航线",
        "title_fallback": "南航上海冬春航季优化多条航线",
        "meta_title": "南航上海冬春航季优化多条航线：浦东新开佳木斯、直飞乌鲁木齐每日一班的购票要点-机票.CC",
        "head_desc_extra": "文中含航线调整类型表、乌鲁木齐冰雪季预订节奏表、佳木斯新航线替代方案与下单前核对清单、FAQ。",
        "keywords": "南航上海航线,浦东直飞乌鲁木齐,浦东飞佳木斯,冬春航季上海,宽体机航班,C909机型,上海机票",
        "cat_label": "航司动态",
        "summary": "新开浦东—佳木斯、每日一班直飞乌鲁木齐与宽体机投放对上海始发出行的影响。",
        "about_note": "本文为机票.CC「航司动态」栏目的换季航司调整专题，航班计划与时刻整理自中国民航网2026年10月21日报道，"
                      "以航司官方销售系统实时查询为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "same-route-multiple-flights-choose",
        "drafts": ["same-route-multiple-flights-choose-2026-10-22.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-22",
        "review": STAMP["next_review_rule"],
        "scope": "规则与攻略",
        "title_fallback": "同一航线一天七八班怎么选",
        "meta_title": "同一航线一天七八班怎么选：换季后快线航班挑选的决策方法-机票.CC",
        "head_desc_extra": "文中含武汉换季航班密度表、快线四维度挑选对照表、新开航线班期匹配方法与下单前核对清单、FAQ。",
        "keywords": "快线航班怎么选,同一航线多班次,武汉成都快线,红眼航班选择,新开航线班期,换季航班挑选,机型宽体机",
        "cat_label": "选航班",
        "summary": "高密度快线与新开航线并存时的挑选框架：时刻、机型、退改、价格的优先级。",
        "about_note": "本文为机票.CC「出行攻略」栏目的选航班方法专题，武汉方向航班数据整理自长江日报2026年10月21日报道，"
                      "方法部分为本站通用建议。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "linyi-air-rail-joint-deals",
        "drafts": ["linyi-air-rail-joint-deals-2026-10-22.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-10-22",
        "review": STAMP["next_review_price"],
        "scope": "促销与规律",
        "title_fallback": "空铁联运机票怎么买",
        "meta_title": "空铁联运机票怎么买：临沂换季推介会上的组合产品与使用要点-机票.CC",
        "head_desc_extra": "文中含临沂新航线与联运产品一览表、空铁联运与自拼两段对比表、联运产品核对清单与FAQ。",
        "keywords": "空铁联运,临沂机票,临沂直飞衢州,临沂飞泉州,机票加高铁,空铁联程,组合产品怎么买,经临飞沂畅转",
        "cat_label": "联运产品",
        "summary": "临沂—衢州—义乌空铁联运的读法、联运产品与自拼两段的差异及购买核对清单。",
        "about_note": "本文为机票.CC「优惠活动」栏目的空铁联运专题，航线与产品信息整理自琅琊新闻网2026年10月21日报道，"
                      "具体产品与价格以航司及渠道实时公示为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "hainan-airlines-northeast-new-routes",
        "drafts": ["hainan-airlines-northeast-new-routes-2026-10-23.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-10-23",
        "review": STAMP["next_review_rule"],
        "scope": "航线与购票",
        "title_fallback": "海南航空东北冬春航季新增8条航线",
        "meta_title": "海南航空东北冬春航季新增8条航线：哈尔滨长春沈阳大连新航线怎么买-机票.CC",
        "head_desc_extra": "文中含新增8条航线一览表、三步比价清单、中转产品权益核对与冬季乘机注意事项、FAQ。",
        "keywords": "海南航空冬春航季,哈尔滨新航线,长春直飞宁波,长春直飞深圳,沈阳直飞武汉,东北冰雪游机票,新航线怎么买",
        "cat_label": "新航线",
        "summary": "海航围绕哈尔滨长春沈阳大连四大枢纽新增8条直飞航线，附航线清单与国际串联线购票方法。",
        "about_note": "本文为机票.CC「航线资讯」栏目的东北新航线专题，航线与运力信息整理自中国航空新闻网2026年10月22日报道，"
                      "班期时刻与票价以航司官方渠道实时查询为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "changan-airlines-winter-new-routes",
        "drafts": ["changan-airlines-winter-new-routes-2026-10-23.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-10-23",
        "review": STAMP["next_review_rule"],
        "scope": "航线与规则",
        "title_fallback": "长安航空冬春航季新开西安—荔波—珠海等航线",
        "meta_title": "长安航空冬春航季新开西安—荔波—珠海等航线：覆盖41城后的购票要点-机票.CC",
        "head_desc_extra": "文中含新开恢复延续航线一览表、9H6017/9H6018时刻解读、换季核对清单与文旅经停线比价方法、FAQ。",
        "keywords": "长安航空冬春航季,西安荔波珠海航线,西安井冈山三亚,经停串联航线,独飞航段,换季核对,文旅航线怎么买",
        "cat_label": "换季上新",
        "summary": "长安航空换季新开西安—荔波—珠海等航线并覆盖41城，附时刻解读、独飞航段买法与换季核对清单。",
        "about_note": "本文为机票.CC「航司动态」栏目的长安航空换季专题，航线与时刻信息整理自中国民航网2026年10月21日报道，"
                      "班期时刻可能调整，以航司官方渠道实时查询为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "elderly-passenger-flight-booking-guide",
        "drafts": ["elderly-passenger-flight-booking-guide-2026-10-23.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-23",
        "review": STAMP["next_review_rule"],
        "scope": "规则与攻略",
        "title_fallback": "老年旅客坐飞机怎么买票",
        "meta_title": "老年旅客坐飞机怎么买票：机场爱心服务与首次乘机操作指南-机票.CC",
        "head_desc_extra": "文中含机场老年服务一览表、购票核对清单、特殊服务申请渠道对照表与家人代订避坑要点、FAQ。",
        "keywords": "老年人坐飞机,老人买机票,机场爱心服务,轮椅服务申请,家人代订机票,首次乘机指南,老年旅客乘机",
        "cat_label": "特殊旅客",
        "summary": "替长辈买票与自己首次乘机的完整流程：机场爱心服务、购票核对、特殊服务申请与行当天安排。",
        "about_note": "本文为机票.CC「出行攻略」栏目的老年旅客乘机专题，机场服务案例整理自每日商报2026年10月21日报道，"
                      "各机场与航司服务细则以其官方公布为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "huaxia-airlines-winter-fare-products",
        "drafts": ["huaxia-airlines-winter-fare-products-2026-10-23.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-10-23",
        "review": STAMP["next_review_price"],
        "scope": "促销与规律",
        "title_fallback": "华夏航空冬春航季航线产品怎么看",
        "meta_title": "华夏航空冬春航季航线产品怎么看：参考价区间与配额规则解读-机票.CC",
        "head_desc_extra": "文中含新增加密航线一览表、参考价三档口径表、配额规则四条判断与下单核对清单、FAQ。",
        "keywords": "华夏航空冬春航季,航线产品参考价,每班配额,重庆新航线,促销票规则,换季促销,限量舱位怎么买",
        "cat_label": "航线产品",
        "summary": "华夏航空换季新增11条航线并推出配额型航线产品，附参考价口径、规则解读与下单核对清单。",
        "about_note": "本文为机票.CC「优惠活动」栏目的航线产品解读，航线与参考价信息整理自上游新闻2026年10月22日报道，"
                      "参考价为报道整理的特定时点口径，以航司官方小程序实时查询为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "shenzhen-ulaanbaatar-new-route",
        "drafts": ["shenzhen-ulaanbaatar-new-route-2026-10-24.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-10-24",
        "review": STAMP["next_review_rule"],
        "scope": "航线与购票",
        "title_fallback": "深圳直飞乌兰巴托航线开通",
        "meta_title": "深圳直飞乌兰巴托航线开通：每周一班新国际线怎么买-机票.CC",
        "head_desc_extra": "文中含航班时刻表、新开国际航线票价规律、深夜凌晨时刻核对清单与三步比价方法、FAQ。",
        "keywords": "深圳直飞乌兰巴托,乌兰巴托航线,深圳国际新航线,匈奴航空,每周一班国际线,新航线怎么买,深夜航班注意事项",
        "cat_label": "国际上新",
        "summary": "深圳直飞乌兰巴托国际航线10月22日开通，每周一班，附时刻解读、新航线票价规律与凌晨航班核对清单。",
        "about_note": "本文为机票.CC「航线资讯」栏目的深圳国际新航线专题，航班号、班期与时刻信息整理自深圳新闻网2026年10月23日报道，"
                      "班期时刻可能调整，以航司官方渠道实时查询为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "air-china-winter-season-15-shuttle",
        "drafts": ["air-china-winter-season-15-shuttle-2026-10-24.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-10-24",
        "review": STAMP["next_review_rule"],
        "scope": "航线与规则",
        "title_fallback": "国航冬春航季计划执行457条航线",
        "meta_title": "国航冬春航季计划执行457条航线：快线扩至15条后的购票要点-机票.CC",
        "head_desc_extra": "文中含运力数据盘点表、新开加密航线分类表、快线买法三个判断与换季首周核对动作、FAQ。",
        "keywords": "国航冬春航季,国航快线,成都双流广州快线,北京大兴新航线,阿勒泰直飞,冰岛极光航线,C919执飞航线,换季购票",
        "cat_label": "换季上新",
        "summary": "国航新航季457条航线、日均1782班，快线扩至15条，附新开加密航线清单与快线购票判断方法。",
        "about_note": "本文为机票.CC「航司动态」栏目的国航换季专题，航线与运力数据整理自中国民航网2026年10月23日报道，"
                      "航线清单为报道所列口径，以航司官方渠道实时查询为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "first-flight-service-standard-guide",
        "drafts": ["first-flight-service-standard-guide-2026-10-24.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-24",
        "review": STAMP["next_review_rule"],
        "scope": "规则与攻略",
        "title_fallback": "第一次坐飞机怎么申请首乘服务",
        "meta_title": "第一次坐飞机怎么申请首乘服务：民航首乘服务新标准要点解读-机票.CC",
        "head_desc_extra": "文中含首乘服务适用范围表、线上线下预约渠道对照表、六步乘机流程清单与特殊旅客服务衔接要点、FAQ。",
        "keywords": "首乘服务,第一次坐飞机,民航首乘服务标准,首乘服务预约,首次乘机旅客服务要求,MH/T 1090-2026,机场首乘柜台",
        "cat_label": "首乘指南",
        "summary": "民航首乘服务行业标准10月起实施，附首乘旅客适用范围、预约渠道对照与从购票到登机的流程清单。",
        "about_note": "本文为机票.CC「出行攻略」栏目的首乘服务专题，标准要点整理自中国民航网2026年10月19日报道，"
                      "各机场与航司执行细则以其官方公布为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "migratory-bird-winter-fares-window",
        "drafts": ["migratory-bird-winter-fares-window-2026-10-24.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-10-24",
        "review": STAMP["next_review_price"],
        "scope": "促销与规律",
        "title_fallback": "候鸟游机票预订量同比增长三成",
        "meta_title": "候鸟游机票预订量同比增长三成：避寒旅居低价窗口怎么抓-机票.CC",
        "head_desc_extra": "文中含预订数据口径表、旅居城市样本价对比、低价窗口三个规律与下单核对清单、FAQ。",
        "keywords": "候鸟游机票,避寒机票,旅居城市机票,西双版纳机票,柳州珠海机票,错峰避寒,换季低价窗口",
        "cat_label": "错峰窗口",
        "summary": "候鸟游预订量同比增三成，热门城市价格坚挺而新晋旅居城市仍有低价票，附窗口规律与核对清单。",
        "about_note": "本文为机票.CC「优惠活动」栏目的候鸟游购票解读，预订数据与样本价整理自新黄河2026年10月23日报道援引的平台数据，"
                      "均为特定时点口径，票价实时变动。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "harbin-kamchatka-new-route",
        "drafts": ["harbin-kamchatka-new-route-2026-10-25.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-10-25",
        "review": STAMP["next_review_rule"],
        "scope": "航线信息",
        "title_fallback": "哈尔滨直飞堪察加航线开通",
        "meta_title": "哈尔滨直飞堪察加航线开通：国内首条直飞定期航线怎么买-机票.CC",
        "head_desc_extra": "文中含航线基本信息表、每周一班航线的票价规律、转机衔接方案对比、新开国际线购票清单与FAQ。",
        "keywords": "哈尔滨直飞堪察加,堪察加彼得罗巴甫洛夫斯克,伊尔航空,新开国际航线,俄罗斯远东机票,每周一班航班怎么买,哈尔滨对俄航线",
        "cat_label": "国际新航线",
        "summary": "国内首条直飞堪察加边疆区的定期客运航线开航，每周一班，附票价规律与转机衔接判断。",
        "about_note": "本文为机票.CC「航线资讯」栏目的国际新航线专题，航线信息整理自央视新闻客户端、环球网2026年10月24日报道，"
                      "班期与时刻以承运方及售票系统实时显示为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "chengdu-air-winter-36-new-routes",
        "drafts": ["chengdu-air-winter-36-new-routes-2026-10-25.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-10-25",
        "review": STAMP["next_review_rule"],
        "scope": "航司计划",
        "title_fallback": "成都航空冬春航季新开36条航线",
        "meta_title": "成都航空冬春航季新开36条航线：冰雪游暖冬线怎么买-机票.CC",
        "head_desc_extra": "文中含新航季成都市场数据表、36条新开航线冰雪与暖冬清单、双流与天府两场分工对照表、购票核对清单与FAQ。",
        "keywords": "成都航空冬春航季,成都新开航线,成都直飞哈尔滨,成都天府新航线,冰雪游机票,暖冬机票,成都双流天府怎么选",
        "cat_label": "换季计划",
        "summary": "换季首日成都航空新开36条航线，冰雪与暖冬两条主线并进，附两场分工与购票判断。",
        "about_note": "本文为机票.CC「航司动态」栏目的换季航线专题，航线清单与市场数据整理自成都发布、红星新闻网2026年10月24日报道"
                      "及航旅纵横、去哪儿平台公开口径，班期与票价以航司官方渠道实时查询为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "route-review-policy-fare-impact",
        "drafts": ["route-review-policy-fare-impact-2026-10-25.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-25",
        "review": STAMP["next_review_rule"],
        "scope": "规则与攻略",
        "title_fallback": "国内航线航班评审新规实施",
        "meta_title": "国内航线航班评审新规实施：热门航线特价机票会变少吗-机票.CC",
        "head_desc_extra": "文中含新规要点与影响对照表、换季首月运力与预订数据表、四类航线的差异化购票策略、换季后核对清单与FAQ。",
        "keywords": "国内航线航班评审优化措施,热门航线特价机票,民航局新规,换季购票,承运人数量上限,支线航线培育期,机票会涨价吗",
        "cat_label": "规则解读",
        "summary": "《国内航线航班评审优化措施》随换季实施，把政策要点翻译成四类航线的购票判断。",
        "about_note": "本文为机票.CC「出行攻略」栏目的政策解读专题，政策要点整理自民航局2026年10月8日印发的《国内航线航班评审优化措施》"
                      "及央视新闻、中国航空新闻网公开报道，执行细则以民航局官方公布为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "transfer-connection-time-guide",
        "drafts": ["transfer-connection-time-guide-2026-10-25.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-10-25",
        "review": STAMP["next_review_rule"],
        "scope": "规则与攻略",
        "title_fallback": "中转机票怎么买才不误机",
        "meta_title": "中转机票怎么买才不误机：换季后衔接时间怎么留-机票.CC",
        "head_desc_extra": "文中含四类中转的责任划分对照表、主要机场最短衔接时间(MCT)数据表、中转购票七步核对清单与FAQ。",
        "keywords": "中转机票,最短衔接时间,MCT,行李直挂,联程机票,换季转机,中转误机怎么办,通程航班",
        "cat_label": "中转攻略",
        "summary": "换季后时刻大调整，MCT是底线不是目标——四类中转的责任划分与衔接时间留法。",
        "about_note": "本文为机票.CC「优惠活动」栏目的中转购票专题，MCT与中转服务数据整理自中国民航报2026年10月23日报道、"
                      "经济参考报2026年10月19日报道及机场官方公告，具体服务以承运方与机场实时公布为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "iceland-direct-route",
        "drafts": ["iceland-direct-route-2026-10-26.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-10-26",
        "review": STAMP["next_review_rule"],
        "scope": "航线信息",
        "title_fallback": "北京直飞冰岛航线今日首航",
        "meta_title": "北京直飞冰岛航线首航：去雷克雅未克怎么买票-机票.CC",
        "head_desc_extra": "文中含班期时刻表、经停与中转方案对照表、票价区间样本、签证要点、七项核对清单与FAQ。",
        "keywords": "北京直飞冰岛,冰岛机票,雷克雅未克机票,国航CA807,哥本哈根经停,第五航权,申根签证,极光季机票,凯夫拉维克机场",
        "cat_label": "国际新航线",
        "summary": "中国大陆首条直飞冰岛的定期客运航线开航，经停不换机、行李直挂，附班期、票价水位与签证要点。",
        "about_note": "本文为机票.CC「航线资讯」栏目的国际新航线专题，航线与班期信息整理自中国民航网、中国交通新闻网2026年10月25日报道及澎湃新闻2026年10月26日报道，"
                      "票价样本来自公开售票平台查询，均为特定日期口径且实时变动。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "tibet-airlines-winter-routes",
        "drafts": ["tibet-airlines-winter-routes-2026-10-26.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-10-26",
        "review": STAMP["next_review_rule"],
        "scope": "航司计划",
        "title_fallback": "西藏航空冬春航季布局115条航线",
        "meta_title": "西藏航空冬春航季115条航线：拉萨新航线与次卡怎么买-机票.CC",
        "head_desc_extra": "文中含航季规模表、新航线清单、次卡适用性表、高高原航线要点、六项核对清单与FAQ。",
        "keywords": "西藏航空冬春航季,拉萨新航线,冬日暖阳次卡,高高原机场,林芝航线,成都双流天府,冬游西藏机票",
        "cat_label": "换季计划",
        "summary": "115条航线、70个航点、新增三个支线航点，附新航线清单、次卡算账与高高原购票要点。",
        "about_note": "本文为机票.CC「航司动态」栏目的换季计划专题，航线清单、次卡价格与餐食安排整理自西藏航空2026年10月25日发布的换季信息（经腾讯网转载），"
                      "班期与产品规则以承运方官方渠道实时公布为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "winter-airport-arrival-time",
        "drafts": ["winter-airport-arrival-time-2026-10-26.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-26",
        "review": STAMP["next_review_rule"],
        "scope": "规则与攻略",
        "title_fallback": "换季后坐飞机该提前多久到机场",
        "meta_title": "换季后提前多久到机场：早高峰除冰大雾三种场景-机票.CC",
        "head_desc_extra": "文中含值机截载与关舱门时间节点表、不同机场早高峰到场时间表、四种天气影响与到场策略表、六步检查清单与FAQ。",
        "keywords": "提前多久到机场,换季后乘机,值机截载时间,冬季航班除冰,大雾航班延误,早高峰机场,晚到机场怎么办",
        "cat_label": "乘机实操",
        "summary": "早高峰再加30分钟、雪天除冰排队、大雾先查动态——三种场景的到场时间账。",
        "about_note": "本文为机票.CC「出行攻略」栏目的乘机实操专题，专家提示整理自北京商报2026年10月25日报道，"
                      "值机与截载时间数据来自盐城南洋国际机场、海口美兰国际机场冬春航季公告，各机场标准存在差异。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "shuang11-flight-pass",
        "drafts": ["shuang11-flight-pass-2026-10-26.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-10-26",
        "review": STAMP["next_review_price"],
        "scope": "数据",
        "title_fallback": "双11随心飞与机票卡集中开兑",
        "meta_title": "双11随心飞与机票卡开兑：卡费兑换费税费三笔账-机票.CC",
        "head_desc_extra": "文中含五款产品规则对照表、卡费摊销表、阶梯兑换价拆解、单段真实成本对照表、四条硬规则、适配人群表与六问核对清单。",
        "keywords": "双11机票卡,随心飞,长龙畅飞卡,海航飞飞乐,机票次卡怎么算,兑换费阶梯,机建燃油,随心飞能累积里程吗",
        "cat_label": "票卡算账",
        "summary": "卡费只是入场券：把卡费摊销、兑换费阶梯、税费三笔加完，才知道该不该买。",
        "about_note": "本文为机票.CC「优惠活动」栏目的票卡算账专题，产品价格与规则整理自2026年10月公开报道及产品页，单段成本为本文按公开规则测算，"
                      "不构成购买建议；产品条款随时调整，请以官方页面为准。本站不销售机票、不参与任何交易环节，文中不含推广链接。",
    },
    {
        "slug": "oct27-new-stopover-routes",
        "drafts": ["oct27-new-stopover-routes-2026-10-27.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-10-27",
        "review": STAMP["next_review_rule"],
        "scope": "航线信息",
        "title_fallback": "10月27日多条经停新航线同日开航",
        "meta_title": "10月27日经停新航线同日开航：乌鲁木齐、南通出发怎么买-机票.CC",
        "head_desc_extra": "文中含三条新线班期时刻对照表、经停与直飞适配情形表、开航初期票价口径拆解、六项下单核对清单与FAQ。",
        "keywords": "10月27日新航线,天津航空乌鲁木齐航线,南通赣州湛江航线,经停航班,GS7585,DZ6329,开航初期票价,经停和直飞区别",
        "cat_label": "新航线",
        "summary": "乌鲁木齐至厦门、大连与南通至湛江三条经停新线同日开航，附班期时刻、票价口径与经停线下单核对清单。",
        "about_note": "本文为机票.CC「航线资讯」栏目的换季新航线专题，航线与班期信息整理自中国日报网新疆频道、中国新闻网2026年10月12日至16日报道及南通发布2026年10月13日报道，"
                      "票价为开航初期挂牌样本、不含税、实时变动。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "west-air-chongqing-winter-routes",
        "drafts": ["west-air-chongqing-winter-routes-2026-10-27.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-10-27",
        "review": STAMP["next_review_rule"],
        "scope": "航司计划",
        "title_fallback": "西部航空重庆新开两条独飞航线",
        "meta_title": "西部航空重庆新开独飞航线：经池州飞大连、经固原飞沈阳怎么买-机票.CC",
        "head_desc_extra": "文中含三条新线航班时刻表、独飞航线购票三要点、换季重庆市场格局对照表、五项下单核对清单与FAQ。",
        "keywords": "西部航空新航线,重庆飞大连,重庆飞沈阳,池州九华山机场,固原六盘山机场,PN6507,PN6357,低成本航空行李额,重庆冬春航季",
        "cat_label": "换季计划",
        "summary": "西部航空在重庆新开两条独飞经停线并新增池州、固原航点，附航班时刻、独飞线购票要点与低价舱位算账方法。",
        "about_note": "本文为机票.CC「航司动态」栏目的换季计划专题，航线与班期信息整理自重庆日报、重庆广电第1眼新闻2026年10月25日报道，"
                      "航班时刻为报道口径、可能微调。本站不销售机票、不参与任何交易环节，与文中提及的航司无合作关系。",
    },
    {
        "slug": "flight-cancel-sms-scam-guide",
        "drafts": ["flight-cancel-sms-scam-guide-2026-10-27.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-27",
        "review": STAMP["next_review_rule"],
        "scope": "购票安全",
        "title_fallback": "收到航班取消短信怎么办",
        "meta_title": "收到航班取消短信怎么办：换季退改签诈骗识别与核实流程-机票.CC",
        "head_desc_extra": "文中含真通知与诈骗对照表、四步官方核实流程、真实退改三个注意点、12321与12326渠道说明与FAQ。",
        "keywords": "航班取消短信,退改签诈骗,冒充航司客服,屏幕共享诈骗,保证金诈骗,12326民航投诉,非自愿退改,换季航班变动",
        "cat_label": "购票安全",
        "summary": "换季首周航班变动与退改签诈骗叠加，用一张对照表分清真通知与假通知，附四步官方核实流程。",
        "about_note": "本文为机票.CC「出行攻略」栏目的购票安全专题，诈骗手法与防范提示整理自公安部防范电信网络诈骗安全提示（2026年10月3日发布，新华社等转载），"
                      "换季航班变动提醒整理自央视新闻等2026年10月公开报道。本站不销售机票、不参与任何交易环节，本文为一般性防骗信息整理。",
    },
    {
        "slug": "late-oct-offpeak-fare-samples",
        "drafts": ["late-oct-offpeak-fare-samples-2026-10-27.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-10-27",
        "review": STAMP["next_review_price"],
        "scope": "数据",
        "title_fallback": "10月末错峰机票怎么挑",
        "meta_title": "10月末错峰机票怎么挑：官网优惠价样本解读与核对方法-机票.CC",
        "head_desc_extra": "文中含官网挂价样本表、起价到真实支出的三笔账、换季初期友好窗口成因、六项下单核对清单与FAQ。",
        "keywords": "10月末机票,错峰出行,官网特价机票,换季机票折扣,11月机票便宜,机票起价怎么算,燃油附加费,低价舱位行李额",
        "cat_label": "错峰窗口",
        "summary": "换季初期叠加平季需求，多条国内航线挂出友好水位：教你读「起」价、算税费、核对舱位与行李再下单。",
        "about_note": "本文为机票.CC「优惠活动」栏目的错峰窗口专题，官网挂价样本查询自某大型航司官网优惠机票专区（2026年10月26日，不含税、实时变动），"
                      "「换季初期折扣力度可观」表述引自央视新闻2026年10月24日报道。本站不销售机票、不参与任何交易环节，文中不含导流或合作链接，不构成购票建议。",
    },
    {
        "slug": "qingdao-vientiane-new-route",
        "drafts": ["qingdao-vientiane-new-route-2026-10-28.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-10-28",
        "review": STAMP["next_review_rule"],
        "scope": "航线信息",
        "title_fallback": "青岛直飞万象航线开通",
        "meta_title": "青岛直飞万象航线开通：经停西双版纳、行李直挂怎么买-机票.CC",
        "head_desc_extra": "文中含班期与经停安排表、三种用法对照表、行李直挂与中转差异、行前清单与FAQ。",
        "keywords": "青岛万象航线,青岛航空,西双版纳经停,青岛飞老挝,行李直挂,经停航班,万象机票,中老航线,塔銮节",
        "cat_label": "新航线",
        "summary": "青岛—西双版纳—万象国际经停航线10月27日启航，每周三班、行李直挂，附三种用法与下单核对要点。",
        "about_note": "本文为机票.CC「航线资讯」栏目的新航线专题，航线开通、班期、经停时长与行李直挂信息整理自《中国民航报》中国民航网、齐鲁网·闪电新闻2026年10月27日报道，"
                      "航班号与具体时刻报道未载，请以青岛航空官方渠道为准。本站不销售机票、不参与任何交易环节，与文中提及航司机场无合作关系。",
    },
    {
        "slug": "winter-season-service-upgrades",
        "drafts": ["winter-season-service-upgrades-2026-10-28.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-10-28",
        "review": STAMP["next_review_rule"],
        "scope": "服务与产品",
        "title_fallback": "新航季航司服务上新：机上免费上网、快线时刻与宠物进客舱",
        "meta_title": "新航季航司服务上新：机上免费上网、快线时刻与宠物进客舱-机票.CC",
        "head_desc_extra": "文中含机上互联服务说明、干线班次密度表、自动值机适用边界、换季购票核对清单与FAQ。",
        "keywords": "机上免费上网,国航WiFi,东航空中快线,京沪快线班次,南航大兴航班,自动值机,宠物进客舱,冬春航季服务",
        "cat_label": "服务升级",
        "summary": "冬春航季航司服务集中上新：机上免费上网扩容、快线班次加密、自动值机提速、宠物进客舱陆续上线，附购票核对要点。",
        "about_note": "本文为机票.CC「航司动态」栏目的服务升级专题，服务信息整理自新华社2026年10月26日报道及《北京青年报》2026年10月26日报道（千龙网转载），"
                      "班次与服务条款为报道口径的新航季计划，实际执行以航司官方渠道为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "boarding-cutoff-time-adjustments",
        "drafts": ["boarding-cutoff-time-adjustments-2026-10-28.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-28",
        "review": STAMP["next_review_rule"],
        "scope": "乘机流程",
        "title_fallback": "航班截载时间调整后怎么赶飞机",
        "meta_title": "航班截载时间调整：贵阳30分钟、济南25分钟放宽怎么看-机票.CC",
        "head_desc_extra": "文中含截载/登机口/起飞三节点对照表、三地截载调整对照表、放宽适用边界、赶飞机时间清单与FAQ。",
        "keywords": "航班截载时间,贵阳机场值机截止,海航济南航班,起飞前30分钟值机,登机口关闭时间,无托运行李,赶飞机时间,自助值机",
        "cat_label": "乘机流程",
        "summary": "贵阳截载缩至起飞前30分钟、海航济南航班对轻装旅客放宽至25分钟：分清三个时间节点，按行李与人群规划到港时间。",
        "about_note": "本文为机票.CC「出行攻略」栏目的乘机流程专题，贵阳机场调整整理自贵州双龙航空港经济区官网2026年10月27日发布，"
                      "海航济南出港航班调整整理自海南航空官网2026年10月27日公告，咸阳机场调整为2026年10月公开报道。各机场截载时间存在差异且可能继续调整，请以官方公示为准。"
                      "本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "guangzhou-air-rail-transfer-perks",
        "drafts": ["guangzhou-air-rail-transfer-perks-2026-10-28.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-10-28",
        "review": STAMP["next_review_price"],
        "scope": "联运权益",
        "title_fallback": "买机票送城际乘车码与机场巴士：广州空铁联运权益怎么用",
        "meta_title": "买机票送城际乘车码与机场巴士：广州空铁联运权益怎么用-机票.CC",
        "head_desc_extra": "文中含三类接驳权益对照表、城际乘车码领取步骤、权益价值算账思路、下单核对清单与FAQ。",
        "keywords": "空铁联运,广东城际乘车码,机场巴士免费,白云机场接驳,南航空巴联运,国航空巴联运,指定舱位,广州进出港权益",
        "cat_label": "联运权益",
        "summary": "白云机场新航季接驳权益盘点：指定舱位机票赠广东城际乘车码与免费机场巴士，附适用范围与核对清单。",
        "about_note": "本文为机票.CC「优惠活动」栏目的联运权益专题，权益内容整理自广州广播电视台「花城+」2026年10月26日报道，"
                      "权益适用舱位、覆盖范围与领取方式以南方航空、中国东方航空、中国国际航空官方渠道实时公示为准，本文不构成购买建议。"
                      "本站不销售机票、不参与任何交易环节，文中不含导流或合作链接。",
    },
    {
        "slug": "balikun-beijing-new-route",
        "drafts": ["balikun-beijing-new-route-2026-10-29.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-10-29",
        "review": STAMP["next_review_rule"],
        "scope": "航线信息",
        "title_fallback": "巴里坤直飞北京航线开通",
        "meta_title": "巴里坤直飞北京航线开通：草原小城进京的购票要点-机票.CC",
        "head_desc_extra": "文中含班期与飞行时长表、新旧出行方案对比、支线新线购票三要点、换季背景与行前清单、FAQ。",
        "keywords": "巴里坤直飞北京,巴里坤北京航班,北京大兴巴里坤,中国联合航空,巴里坤大河机场,新疆支线航线,东天山航线,换季新航线",
        "cat_label": "新航线",
        "summary": "巴里坤—北京大兴航线10月27日首航，中国联合航空执飞、每周二四六、单程约3.5小时，附班期、适用人群与行前核对要点。",
        "about_note": "本文为机票.CC「航线资讯」栏目的新航线专题，航线开通、首航航班号、班期与飞行时长整理自巴里坤哈萨克自治县政府网2026年10月28日发布的报道（首航时间为10月27日），"
                      "回程航班号、具体时刻与机型以中国联合航空官方渠道为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "china-southern-intl-winter-expansion",
        "drafts": ["china-southern-intl-winter-expansion-2026-10-29.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-10-29",
        "review": STAMP["next_review_rule"],
        "scope": "国际航线",
        "title_fallback": "南航冬春航季国际航线扩容",
        "meta_title": "南航冬春航季国际航线扩容：济州、德里与澳新加密怎么买-机票.CC",
        "head_desc_extra": "文中含推介会要点速览表、济州新线购票节奏、澳新与南亚加密影响、广州国际线比价五要点、FAQ。",
        "keywords": "南航冬春航季,南航国际航线,广州济州航线,广州德里复航,广州亚的斯亚贝巴,南航澳新加密,广州温哥华,换季国际线",
        "cat_label": "国际航线",
        "summary": "南航冬春航季国际航线推介会盘点：济州即将开通、德里9月复航、澳新与温哥华加密，附购票比价与核对要点。",
        "about_note": "本文为机票.CC「航司动态」栏目的国际航线专题，航线开通与加密信息整理自南方+客户端（南方报业传媒集团）2026年10月28日报道，引自南方航空2026年冬春航季国际航线推介会。"
                      "「即将开通」「加密」为报道转述的计划口径，实际执行日期、班期、机型与票价以南方航空官方渠道实时公示为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "dalian-flight-booking-window",
        "drafts": ["dalian-flight-booking-window-2026-10-29.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-29",
        "review": STAMP["next_review_rule"],
        "scope": "购票时机",
        "title_fallback": "去大连的机票怎么买最划算",
        "meta_title": "去大连的机票怎么买最划算：低价窗口与购票时机-机票.CC",
        "head_desc_extra": "文中含当月低价样本表、季节与星期规律表、提前量与刷票时点、时段成本分析与下单核对清单、FAQ。",
        "keywords": "大连机票,北京飞大连,大连机票便宜,大连机票会员日,大连低价机票,错峰大连,同程低价日历,大连机票什么时候买",
        "cat_label": "购票时机",
        "summary": "以10月末北京—大连实测低价样本为切口，拆解大连航线的季节与星期规律、提前购票时点与下单核对清单。",
        "about_note": "本文为机票.CC「出行攻略」栏目的购票时机专题，航班票价样本、折扣与购票时机建议整理自新浪旅游2026年10月27日报道（数据源自报道援引的同程低价日历及同程国内机票，查询口径为2026年10月28日至29日）。"
                      "燃油附加费标准引自国内航线2026年10月10日起执行的公开标准。样本价均为特定日期特定舱位口径、实时变动，请以查询当日官方与平台公示为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "nanchang-flight-subsidy-deals",
        "drafts": ["nanchang-flight-subsidy-deals-2026-10-29.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-10-29",
        "review": STAMP["next_review_price"],
        "scope": "机票补贴",
        "title_fallback": "南昌出港机票补贴活动上线",
        "meta_title": "南昌出港机票补贴活动上线：28条特价航线与立减50元怎么用-机票.CC",
        "head_desc_extra": "文中含活动规则速览表、样本票价表、补贴三步核对、适用人群与下单清单、FAQ。",
        "keywords": "南昌机票补贴,南昌出港特价,江西航空特价,红途有约飞昌实惠,南昌机场立减50,南昌淮安机票,南昌西安机票,机票补贴活动",
        "cat_label": "机票补贴",
        "summary": "同程旅行联合江西航空、南昌昌北机场推出「红途有约·飞昌实惠」：28条南昌出港往返特价、区间200—510元、每人立减50元，活动至11月30日。",
        "about_note": "本文为机票.CC「优惠活动」栏目的机票补贴专题，活动规则、补贴内容与样本票价整理自《中国民航报》、中国民航网2026年10月27日报道，信息源自同程旅行2026年10月26日活动发布及江西航空、南昌昌北国际机场合作口径。"
                      "特价舱位数量有限、先到先得，活动细则与票价实时变动，请以活动页面、江西航空及南昌昌北国际机场官方公示为准。本站不销售机票、不参与任何交易环节，文中不含导流或合作链接。",
    },
    {
        "slug": "winter-season-route-network",
        "drafts": ["winter-season-route-network-2026-10-31.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-10-31",
        "review": STAMP["next_review_rule"],
        "scope": "航线网络",
        "title_fallback": "2026冬春航季航线大调整",
        "meta_title": "2026冬春航季航线大调整：288条新航线上线后怎么买机票-机票.CC",
        "head_desc_extra": "文中含新航季总量结构表、国内新开航线方向表、国际航线区域增长表、北京两场对照表、避寒冰雪预订增速表、换季购票核对清单与FAQ。",
        "keywords": "冬春航季航线,2026冬春航季,冬春航季新开航线,冬春航季航班计划,换季航线调整,冬春航季避寒游,冬春航季冰雪游,288条新航线",
        "cat_label": "航线盘点",
        "summary": "2026/27冬春航季154天、216家航司每周11.6万班、新开288条国内航线、17国航班量增幅超40%：一张表看懂南北两旺与购票要点。",
        "about_note": "本文为机票.CC「航线资讯」栏目的航季航线盘点专题，航班计划、运力与预订量数据整理自中国民航网2026年10月24日报道、央视网转载新华社2026年10月25/26日报道、中国经济网2026年10月30日报道（记者吉亚矫）及航旅纵横、去哪儿平台新航季首月统计口径。"
                      "班次与运力为计划口径，实际执行与价格会随运行调整与市场变化，请以航司官方渠道实时公示为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "c919-flight-network-expansion",
        "drafts": ["c919-flight-network-expansion-2026-10-31.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-10-31",
        "review": STAMP["next_review_rule"],
        "scope": "国产民机",
        "title_fallback": "东航C919航线增至20条",
        "meta_title": "东航C919航线增至20条：18个航点覆盖哪些城市、怎么买-机票.CC",
        "head_desc_extra": "文中含C919运力结构表、18航点覆盖表、同航线多班次挑选方法、C919优享产品规则表、国航C919/C909支线组合与乘机核对清单、FAQ。",
        "keywords": "C919航线,东航C919,C919执飞航线,C919优享,C919航点,国产大飞机,C909支线,C919怎么买票",
        "cat_label": "国产民机",
        "summary": "东航17架C919冬春航季执飞20条航线、16城18航点，新开浦东广州/浦东大兴/西安重庆、11-15起虹桥郑州：购票核对与C919优享权益解读。",
        "about_note": "本文为机票.CC「航司动态」栏目的国产民机专题，C919航线网络与「C919优享」产品规则整理自中国民航网《第18个航点！东航C919将新开「上海虹桥—郑州」》2026年10月30日报道（记者钱擘）及东航官方公众号活动资讯（活动期即日起至2026-12-31），"
                      "国航国产民机安排整理自国务院国资委网站2026年10月29日报道。机型安排与活动规则会随运行调整，请以航司官方渠道实时公示为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "small-city-flight-booking-boom",
        "drafts": ["small-city-flight-booking-boom-2026-10-31.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-10-31",
        "review": STAMP["next_review_rule"],
        "scope": "购票时机",
        "title_fallback": "小城机票预订暴涨200%",
        "meta_title": "小城机票预订暴涨200%：冬春航季错峰捡漏窗口怎么抓-机票.CC",
        "head_desc_extra": "文中含小城预订量对照表、300元档在售航线样本表、错峰捡漏时间窗口表、小城vs大城市取舍框架、换季捡漏核对清单与FAQ。",
        "keywords": "小城机票预订,小城机票暴涨,错峰机票捡漏,换季机票折扣,小城直飞航线,支线机场航线,县域机场直飞,冬春航季错峰",
        "cat_label": "购票时机",
        "summary": "新航季首月文山芒市梅州等小城机票预订量同比增2倍，换季初期300元档在售航线清单、支线直飞核对步骤与小城vs大城市取舍框架。",
        "about_note": "本文为机票.CC「出行攻略」栏目的购票时机专题，预订量与票价样本整理自山东财经网2026年10月27日报道、中国蓝新闻2026年10月28日报道及去哪儿平台数据（票价为10月下旬至11月上旬特定日期裸票价口径），"
                      "换季初期窗口期判断引自去哪儿大数据研究院研究员石珂公开表述。小城直飞航线增多与支线机场航线培育保护政策相关。票价实时变动，请以查询当日官方与平台公示为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "south-airlines-senior-fares",
        "drafts": ["south-airlines-senior-fares-2026-10-31.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-10-31",
        "review": STAMP["next_review_price"],
        "scope": "长者优惠",
        "title_fallback": "南航长者惠游活动怎么参加",
        "meta_title": "南航长者惠游活动怎么参加：280元礼包与候鸟长者规则解读-机票.CC",
        "head_desc_extra": "文中含长者惠游两类产品规则对照表、候鸟长者适用航线示例表、场景判断框架、给长辈订票前核对清单与FAQ。",
        "keywords": "南航长者惠游,南航老年机票优惠,南航候鸟长者,南航长者旅居探亲,南航280元礼包,南航50岁机票优惠,南航60岁机票优惠",
        "cat_label": "长者优惠",
        "summary": "南航长者惠游即日起至12-31：280元礼包每日10点开抢，候鸟长者50岁+单程回程85折、旅居探亲60岁+停留15-180天，附产品对照与退改提示。",
        "about_note": "本文为机票.CC「优惠活动」栏目的长者优惠专题，活动规则整理自南方航空官方公众号「长者惠游」活动发布（航旅纵横转载），含礼包权益、候鸟长者与长者旅居探亲两类产品的适用人群、日期、停留期与退改条款。"
                      "活动名额有限、派完即止，产品细则与票价实时变动，请以南方航空官方渠道与活动页面实时公示为准。本站不销售机票、不参与任何交易环节，文中不含导流或合作链接。",
    },
    {
        "slug": "winter-international-routes-new",
        "drafts": ["winter-international-routes-new-2026-11-02.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-11-02",
        "review": STAMP["next_review_rule"],
        "scope": "国际航线",
        "title_fallback": "冬春航季国际航线悄悄上新",
        "meta_title": "冬春航季国际航线悄悄上新：冰岛、非洲、土耳其多点上新后怎么买-机票.CC",
        "head_desc_extra": "文中含新航季国际航线总量表、重点新开复航航线一览、三条新直飞购票要点、新航点票价判断三层与 FAQ。",
        "keywords": "冬春航季国际航线,国际航线新开,国航冰岛航线,厦航亚的斯亚贝巴,土耳其航空伊斯坦布尔,深圳悉尼,国际机票怎么买,换季国际线",
        "cat_label": "国际航线",
        "summary": "216 家航司、每周 11.6 万班、新增 8 个国际通航点：国航冰岛、厦航非洲、土航伊斯坦布尔上新后，新航点机票怎么买更划算。",
        "about_note": "本文为机票.CC「航线资讯」栏目的国际航线专题，航线、班期、机型与开航时间整理自中国民航报 / 中国民航网《2026 冬春航季，这些国际航线悄悄上新了》（2026 年 10 月底刊发，记者王亚玲，内容参考各航司、机场官网及官方公众号）。"
                      "班期与开航时间为已公布计划口径，实际执行可能调整，请以航空公司官方渠道实时公示为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "spring-airlines-member-upgrade",
        "drafts": ["spring-airlines-member-upgrade-2026-11-02.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-11-02",
        "review": STAMP["next_review_rule"],
        "scope": "会员与行李",
        "title_fallback": "春秋航空会员权益升级",
        "meta_title": "春秋航空会员权益升级：无门槛券折上折与行李产品怎么用-机票.CC",
        "head_desc_extra": "文中含会员无门槛券规则表、三类行李产品对照表、折上折总成本算法、适用人群与注册避坑清单、FAQ。",
        "keywords": "春秋航空会员权益,春秋航空无门槛券,春秋航空折上折,春秋航空行李额,春秋航空会员,低成本航空怎么买,机票优惠券",
        "cat_label": "会员权益",
        "summary": "春秋航空冬春升级会员权益：免费注册领无门槛券、优惠票价上可折上折，线上提前买行李最低 5 折，三类行李产品怎么选。",
        "about_note": "本文为机票.CC「航司动态」栏目的会员与行李专题，会员无门槛券、折上折与行李产品规则整理自中国民航网《成都冬春航季焕新 春秋航空新增成都—喀什航线》（2026-10-27，记者郝蒙）及春秋航空冬春季航线推介会公开信息，粤东方向会员升级表述引自南方+（2026-11-01）。"
                      "优惠力度与行李规则为航司已公布口径，可能随活动调整，请以春秋航空官方渠道与出票页展示为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "when-to-book-flight-three-windows",
        "drafts": ["when-to-book-flight-three-windows-2026-11-02.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-11-02",
        "review": STAMP["next_review_rule"],
        "scope": "购票时机",
        "title_fallback": "机票什么时候订最划算",
        "meta_title": "机票什么时候订最划算：换季、元旦、春运三层窗口按顺序订更省-机票.CC",
        "head_desc_extra": "文中含换季初期折扣窗口表、元旦两侧价格对照表、春运首轮舱锁定策略、三层顺序逻辑与下单前核对清单、FAQ。",
        "keywords": "机票什么时候订最划算,机票提前多久买,换季机票折扣,元旦机票,春运机票什么时候买,机票预订窗口,冬春航季购票",
        "cat_label": "购票时机",
        "summary": "11 月到春节前有三层购票窗口：先吃换季红利、再锁春运首轮舱、最后靠日期错峰，顺序反了省钱余地会收窄。",
        "about_note": "本文为机票.CC「出行攻略」栏目的购票时机专题，三层窗口与「先换季、再春运、最后错峰」的顺序逻辑整理自搜狐网《机票什么时候订最划算：换季、元旦、春运三层窗口，按顺序订更省钱》（2026 年 10 月底）及同程旅行相关出行权益说明；冬春航季时间范围与航线航班评审优化措施引自中国民航网、新华社公开报道。"
                      "2027 年春节为 2 月 6 日（正月初一），具体放假与春运起止以官方公布为准。价格区间与窗口期为公开整理与通用规律，实际票价以官方渠道为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "china-southern-snow-tour",
        "drafts": ["china-southern-snow-tour-2026-11-02.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-11-02",
        "review": STAMP["next_review_price"],
        "scope": "冰雪游优惠",
        "title_fallback": "南航汕头冰雪游专享优惠",
        "meta_title": "南航汕头冰雪游专享优惠11月上线：揭阳义乌始发北上的购票要点-机票.CC",
        "head_desc_extra": "文中含活动规则速览表、门票凭证触发方式、潮汕—北方冰雪航线网络表、适用人群判断与参与前核对清单、FAQ。",
        "keywords": "南航汕头冰雪游,南航冰雪游优惠,揭阳潮汕机票,义乌机票,哈尔滨冰雪大世界机票,南航会员,冰雪游机票优惠",
        "cat_label": "冰雪游优惠",
        "summary": "南航 2026 汕头冰雪游专享 11-1 至 2027-3-31：揭阳潮汕/义乌始发飞哈尔滨等五城，上传冰雪大世界或雪场凭证享机票优惠与行李权益。",
        "about_note": "本文为机票.CC「优惠活动」栏目的冰雪游优惠专题，活动规则、适用始发地与目的地、门票凭证触发方式与行李权益整理自南方+《2026 冬春航季开启，粤东空中版图扩容》（2026-11-01）。"
                      "优惠力度、适用舱位与认证方式以南方航空官方活动页实时展示为准，活动名额与细则可能调整，请以官方渠道公示为准。本站不销售机票、不参与任何交易环节，本文不含导流或合作链接。",
    },
    {
        "slug": "chengdu-intl-routes-new",
        "drafts": ["chengdu-intl-routes-new-2026-11-03.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-11-03",
        "review": STAMP["next_review_rule"],
        "scope": "动态与规则",
        "title_fallback": "成都国际航线上新怎么买",
        "meta_title": "成都国际航线密集上新：新西伯利亚首航、伊斯坦布尔11月开航后怎么买-机票.CC",
        "head_desc_extra": "文中含成都国际航线上新总量表、重点新开复航航线班期时刻、三条长线购票对比与新航点首发期四步核对清单及 FAQ。",
        "keywords": "成都国际航线,成都飞伊斯坦布尔,成都飞奥克兰,新西伯利亚首航,冬春航季国际航线,成都天府新航线",
        "cat_label": "国际航线",
        "summary": "成都直飞国际及地区航线增至约89条：新西伯利亚10-27首航、伊斯坦布尔11-11开航、奥克兰12-03复航，首发期购票要点与核对清单。",
        "about_note": "本文为机票.CC「航线资讯」栏目的国际航线动态专题，文中航线、班期与开航信息整理自成都发布、红星新闻等公开报道及航司官方公告，"
                      "以各航司最终执行的航班计划为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "beibuwan-airlines-11-routes",
        "drafts": ["beibuwan-airlines-11-routes-2026-11-03.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-11-03",
        "review": STAMP["next_review_rule"],
        "scope": "动态与规则",
        "title_fallback": "北部湾航空新增11条航线怎么买",
        "meta_title": "北部湾航空冬春航季新增11条航线：南宁济南海口三枢纽怎么买更顺-机票.CC",
        "head_desc_extra": "文中含北部湾本轮上新总量表、南宁枢纽新线班期、济南海口双辅基地织密、经停线购票要点与核对清单及 FAQ。",
        "keywords": "北部湾航空新航线,南宁新航线,济南新航线,海口新航线,经停航线怎么买,冬春航季新航线",
        "cat_label": "新开航线",
        "summary": "北部湾航空冬春航季新增11条航线（南宁5、济南4、海口2）：南宁经中部支点衔接乌鲁木齐，济南飞滇西北，海口出岛新通道。",
        "about_note": "本文为机票.CC「航线资讯」栏目的新开航线专题，文中航线、航班号、班期与特惠起价信息整理自搜狐等公开报道及北部湾航空官方公告，"
                      "均为计划口径，以航司最终执行的航班计划与官方公示为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "zhejiang-offpeak-fare-drop",
        "drafts": ["zhejiang-offpeak-fare-drop-2026-11-03.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-11-03",
        "review": STAMP["next_review_price"],
        "scope": "淡季错峰",
        "title_fallback": "浙江淡季错峰机票跳水怎么买",
        "meta_title": "浙江淡季错峰机票跳水15%至30%：杭州出发200元起怎么买才不亏-机票.CC",
        "head_desc_extra": "文中含浙江错峰降价口径表、杭州出发低价样本、济州釜山班次加密、低价票四步核对清单与适用人群判断及 FAQ。",
        "keywords": "浙江错峰机票,杭州特价机票,杭州飞哈尔滨机票,淡季机票,冬春航季特价,济州釜山机票",
        "cat_label": "淡季错峰",
        "summary": "浙江机酒较9、10月回落15%—30%，杭州出发部分单程不含机建燃油约200元起：低价样本、班次加密与低价票四步核对。",
        "about_note": "本文为机票.CC「优惠活动」栏目的淡季错峰专题，文中价格与班次信息整理自潮新闻等公开报道及杭州、宁波、温州机场公开信息，"
                      "均为样本口径且波动频繁，以航空公司及官方售票渠道实时公示为准。本站不销售机票、不参与任何交易环节，本文不含导流或合作链接。",
    },
    {
        "slug": "winter-flight-baggage-guide",
        "drafts": ["winter-flight-baggage-guide-2026-11-03.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-11-03",
        "review": STAMP["next_review_rule"],
        "scope": "规则与攻略",
        "title_fallback": "冬季行李额度怎么算进总价",
        "meta_title": "买机票时怎么把行李额度算进总价：冬季厚衣物与滑雪装备托运要点-机票.CC",
        "head_desc_extra": "文中含冬季行李类型表、滑雪装备托运四步、厚衣物随身重量账、含行李总价决策清单与出行核对清单及 FAQ。",
        "keywords": "冬季机票行李,滑雪装备托运,机票含税总价,低成本机票行李,托运行李额度,冬季出行攻略",
        "cat_label": "行李规则",
        "summary": "冬季雪具、厚衣物让免费额度吃紧：滑雪板按运动器材计费，部分特价票不含托运，下单前用含行李的总成本比价。",
        "about_note": "本文为机票.CC「出行攻略」栏目的行李规则专题，文中行李额度与特殊行李（滑雪装备等运动器材）规则整理自各航空公司官网公开条款及民航旅客行李运输相关规定，"
                      "属通用性说明，不针对具体航司做负面断言。实际规则与费率以航空公司及官方售票渠道实时公示为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "fuel-surcharge-nov5",
        "drafts": ["fuel-surcharge-nov5-2026-11-04.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-11-04",
        "review": STAMP["next_review_price"],
        "scope": "价格解读",
        "title_fallback": "11月5日起燃油附加费上调",
        "meta_title": "国内航线燃油附加费11月5日起上调至80/140元：购票该提前还是再等-机票.CC",
        "head_desc_extra": "文中含调整前后对照表、特殊群体减半免收表、11月5日前出票不退不补规则、提前买判断六步清单与 FAQ。",
        "keywords": "机票燃油附加费上调,11月5日燃油附加费,国内机票燃油费,机票总价,提前买机票",
        "cat_label": "价格解读",
        "summary": "11月5日起国内航线燃油附加费上调至80/140元：谁减半免收、5日前出票不退不补、该提前买还是再等等。",
        "about_note": "本文为机票.CC「出行攻略」栏目的价格解读专题，文中燃油附加费调整标准与特殊群体减半、免收规则整理自九元航空等航司官网公告及媒体公开报道（2026-11-02 前后），"
                      "以「原始出票日期为准、不退不补」的规则亦出自同期公告。燃油附加费随航油价格联动，后续可能再调整，请以航空公司官方渠道与出票页面实时展示为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "yinchuan-airport-winter-routes",
        "drafts": ["yinchuan-airport-winter-routes-2026-11-04.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-11-04",
        "review": STAMP["next_review_rule"],
        "scope": "动态与规则",
        "title_fallback": "银川机场冬春航季航线扩容",
        "meta_title": "银川机场冬春航季航线扩容：银川—阿勒泰凭登机牌免费滑雪、乌航经停海口怎么买-机票.CC",
        "head_desc_extra": "文中含两条新线班期对照表、免费滑雪权益说明、乌航经停海口开航优惠样本、组合玩法与购票核对清单及 FAQ。",
        "keywords": "银川机场航线,银川阿勒泰机票,乌鲁木齐银川海口,冬春航季航线,免费滑雪机票",
        "cat_label": "航线动态",
        "summary": "银川—阿勒泰凭登机牌免费滑雪、乌航经停海口11月1日开航：班期、优惠样本与组合玩法一次说清。",
        "about_note": "本文为机票.CC「航线资讯」栏目的银川航线动态专题，文中航线、班期、开航时间与免费滑雪权益整理自中国新闻网、人民网新疆频道等媒体公开报道（2026-11-01 至 11-03）。航班计划、班期与惠民活动可能随运行调整，请以航空公司官方渠道实时公示为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "donghai-air-winter-7-routes",
        "drafts": ["donghai-air-winter-7-routes-2026-11-04.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-11-04",
        "review": STAMP["next_review_rule"],
        "scope": "动态与规则",
        "title_fallback": "东海航空冬春航季新增7条航线",
        "meta_title": "东海航空冬春航季新增7条航线：深圳珠海中转枢纽与支线加密怎么买-机票.CC",
        "head_desc_extra": "文中含新增恢复航线结构表、深圳经停华北东北线、珠海中转网、汉中南通支线串飞与购票核对清单及 FAQ。",
        "keywords": "东海航空新航线,冬春航季航线,深圳珠海中转,支线航线,经停航班",
        "cat_label": "新开航线",
        "summary": "东海航空新航季运营56条航线、新增7条：深圳珠海中转枢纽、汉中南通支线串飞怎么买更顺。",
        "about_note": "本文为机票.CC「航司动态」栏目的新航线动态专题，文中航线、班期与运力数据整理自中国民航网/《中国民航报》报道（2026-11-03）。计划开航日期与最终班期可能调整，请以航空公司官方渠道实时公示为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "shuang11-flight-deals",
        "drafts": ["shuang11-flight-deals-2026-11-04.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-11-04",
        "review": STAMP["next_review_price"],
        "scope": "规则与活动",
        "title_fallback": "双11机票促销怎么挑",
        "meta_title": "双11机票促销怎么挑：酷航新加坡1099起、东航国际次卡99元起的规则与避坑-机票.CC",
        "head_desc_extra": "文中含酷航双11时间窗与价格层级表、东航国际次卡18档票面价表、共同坑与六步避坑清单及 FAQ。",
        "keywords": "双11机票促销,酷航双11,东航国际次卡,机票次卡,机票优惠活动",
        "cat_label": "双11促销",
        "summary": "酷航双11新加坡1099起、东航国际次卡99元起：起价背后的税费行李账与六步避坑清单。",
        "about_note": "本文为机票.CC「优惠活动」栏目的双11促销解读专题，文中酷航双11促销购票期、价格分层与东航国际往返次卡档位、退改规则整理自腾讯搜索/腾讯新闻及航司相关推广公开信息（2026-11-03 前后）。所有「起」价与票面价均为促销样本，数量有限、随日期与航线浮动，且国际线需另付机建燃油与税费。活动规则可能随时调整，请以航司或平台活动页实时公示为准。本站不销售机票、不参与任何交易环节、不为任何平台导流。",
    },
    {
        "slug": "nanning-haiphong-route",
        "drafts": ["nanning-haiphong-route-2026-11-05.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-11-05",
        "review": STAMP["next_review_rule"],
        "scope": "动态与规则",
        "title_fallback": "南宁直飞海防航线怎么买",
        "meta_title": "南宁直飞越南海防航线11月10日开通：班次时刻与购票要点-机票.CC",
        "head_desc_extra": "文中含南宁—海防航班号班期时刻表、经南宁中转衔接、海防慢1小时时差提醒、购票核对清单与 FAQ。",
        "keywords": "南宁飞海防,南宁海防直飞,南宁越南海防航线,北部湾航空新航线,东盟航线,冬春航季新航线",
        "cat_label": "新开航线",
        "summary": "南宁—海防直飞11月10日开通（北部湾航空 GX8989/GX8990，每周二六）：班期时刻、含税比价、经南宁中转衔接与购票核对清单。",
        "about_note": "本文为机票.CC「航线资讯」栏目的新开航线专题，文中南宁—海防直飞航线开通信息、航班号、班期与时刻整理自南宁市融媒体中心等公开报道（2026-11-04 前后）及北部湾航空相关公告。时刻为北京时间，越南海防当地慢1小时，航班计划口径可能随运行调整，请以北部湾航空官方渠道实时公示为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "foreign-carriers-china-nov-routes",
        "drafts": ["foreign-carriers-china-nov-routes-2026-11-05.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-11-05",
        "review": STAMP["next_review_rule"],
        "scope": "动态与规则",
        "title_fallback": "外航11月密集上新中国航线",
        "meta_title": "外航11月密集上新中国航线：土耳其航空成都开航、卡塔尔南美新线怎么买-机票.CC",
        "head_desc_extra": "文中含土航成都天府—伊斯坦布尔班期机型表、卡塔尔等外航新线对照、外航加码逻辑、含税比价避坑与购票清单及 FAQ。",
        "keywords": "外航中国新航线,土耳其航空成都,伊斯坦布尔成都航线,卡塔尔航空南美,冬春航季外航,国际航线",
        "cat_label": "国际航司",
        "summary": "外航11月密集上新中国航线：土航成都天府—伊斯坦布尔11-11开航（每周3班787-9）、卡塔尔南美新线、阿斯塔纳东京线怎么买。",
        "about_note": "本文为机票.CC「航司动态」栏目的国际航司专题，文中土耳其航空、卡塔尔航空、巴拿马航空、阿斯塔纳航空11月新开与恢复航线信息整理自中国航空新闻网（2026-11-04）等公开报道及航司公告。航班时刻、班期、机型与可售日期均为计划口径，可能随运行调整，请以各航空公司官方渠道实时公示为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "low-fare-refund-change-rules",
        "drafts": ["low-fare-refund-change-rules-2026-11-05.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-11-05",
        "review": STAMP["next_review_rule"],
        "scope": "规则与攻略",
        "title_fallback": "特价机票退改规则怎么看",
        "meta_title": "特价机票的退改规则怎么看：不同舱位退改费与省钱判断-机票.CC",
        "head_desc_extra": "文中含四类票退改差异表、特价票费率档位、东航免费退改参照、按行程确定性选舱与下单前核对清单及 FAQ。",
        "keywords": "特价机票退改,机票退改规则,特价票退票费,机票退改费,低成本航空退改,怎么看退改",
        "cat_label": "退改规则",
        "summary": "特价机票退改规则怎么看：全价/折扣/特价/裸票四类退改差异、常见费率档位、东航免费退改参照与按行程选舱。",
        "about_note": "本文为机票.CC「出行攻略」栏目的退改规则专题，文中低成本航司特价舱退改费率、东航与上海航空免费退改新规整理自新浪旅游等公开报道（2026-11-04 前后）及航司官方公告；退改规则明示要求依据《公共航空运输旅客服务管理规定》。文中费率为公开报道样本与通用说明，不针对具体航司做负面断言，具体退改比例与适用舱位以购票页与航司官方规则为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "chengdu-departure-low-fares",
        "drafts": ["chengdu-departure-low-fares-2026-11-05.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-11-05",
        "review": STAMP["next_review_price"],
        "scope": "淡季错峰",
        "title_fallback": "成都出发机票低价窗口",
        "meta_title": "成都出发机票最低200元：秋假叠加双11的低价窗口怎么抓-机票.CC",
        "head_desc_extra": "文中含成都出发低价样本表、低价成因、仍在低价区间的航线、低价票避坑与双11叠加策略及 FAQ。",
        "keywords": "成都出发机票,成都特价机票,成都飞昆明机票,成都机票200元,双11机票,冬春航季特价",
        "cat_label": "淡季错峰",
        "summary": "成都出发机票最低200元：秋假叠加双11的低价窗口怎么抓，成都飞昆明丽江200元、京沪穗飞成都400元样本与避坑。",
        "about_note": "本文为机票.CC「优惠活动」栏目的淡季错峰专题，文中成都出发低价机票样本（成都飞昆明/丽江约200元、飞拉萨/杭州/青岛约300元、京沪穗飞成都约400元）与成都市场运力调整整理自成都日报等公开报道（2026-11-01 前后）及航司公告。以上均为不含税费的裸票面价样本，区间口径，不承诺长期稳定；机建燃油、行李与退改规则以航空公司及官方售票渠道实时公示为准。本站不销售机票、不参与任何交易环节，本文不含导流或合作链接。",
    },
    {
        "slug": "capital-airlines-winter-new-routes",
        "drafts": ["capital-airlines-winter-new-routes-2026-11-06.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-11-06",
        "review": STAMP["next_review_rule"],
        "scope": "规则与动态",
        "title_fallback": "首都航空冬春航季新航线布局",
        "meta_title": "首都航空冬春航季新航线布局：杭州多地新开与杭州—温哥华复航怎么买-机票.CC",
        "head_desc_extra": "文中含华东片区新开航线表、国际线复航要点、经停线挑选与退改要点、四步下单清单与 FAQ。",
        "keywords": "首都航空冬春航季,首都航空新航线,杭州温哥华复航,首都航空经停航线,首都航空购票",
        "cat_label": "航司航线",
        "summary": "首都航空冬春航季新航线布局：杭州多地新开、杭州—青岛—温哥华复航，经停线怎么选、退改怎么看的购票要点。",
        "about_note": "本文为机票.CC「航司动态」栏目的航司航线专题，文中首都航空2026/2027冬春航季新开、恢复与加密航线信息整理自中国交通报微信公众号（2026-10-25）冬春航季航线梳理及首都航空相关公告；杭州—青岛—温哥华复航信息同步引自上述公开报道。航班号、班期、经停站与可售日期均为计划口径，可能随运行调整，请以首都航空官方渠道实时公示为准。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "double11-special-fares",
        "drafts": ["double11-special-fares-2026-11-06.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-11-06",
        "review": STAMP["next_review_price"],
        "scope": "规则与活动",
        "title_fallback": "2026双11机票特价清单",
        "meta_title": "2026双11机票特价清单：亚航200元秒杀、深航280元起、携程膨胀券怎么抢-机票.CC",
        "head_desc_extra": "文中含双11促销时间轴表、亚航/深航/携程三类玩法拆解、特价票避坑清单与谁适合冲的 FAQ。",
        "keywords": "双11机票特价,亚航200元秒杀,深航280元特价,携程膨胀券,双11机票秒杀,机票满减券",
        "cat_label": "双11特价",
        "summary": "2026双11机票特价清单：亚航200元出境秒杀、深航280元起闪促、携程膨胀券与周末飞/早鸟飞券的抢购时间、规则与避坑要点。",
        "about_note": "本文为机票.CC「优惠活动」栏目的双11特价专题，文中亚航200元出境特价、深航280元起闪促、携程双11机票膨胀券/周末飞/早鸟飞等活动时间、价格与规则综合携程、亚洲航空、深圳航空等活动页公开信息及公开报道（2026-11 前后）整理。文中价格均为活动页公开标价且不含税（除注明含税外），为样本口径；库存、可用期与退改规则以平台与航司实时页面为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节，本文不含导流或合作链接。",
    },
    {
        "slug": "foreign-carriers-nov-new-lines",
        "drafts": ["foreign-carriers-nov-new-lines-2026-11-06.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-11-06",
        "review": STAMP["next_review_rule"],
        "scope": "规则与动态",
        "title_fallback": "外航11月再添中国相关新线",
        "meta_title": "外航11月再添中国相关新线：新西兰航空基督城新线、靛蓝非洲线、约旦安曼—北京怎么衔接-机票.CC",
        "head_desc_extra": "文中含新西兰航空新线班期机型表、靛蓝东非线与约旦安曼—北京开航信息、外航新线对中国旅客的衔接逻辑、比价清单与 FAQ。",
        "keywords": "外航中国新航线,新西兰航空基督城东京,靛蓝航空非洲航线,约旦皇家航空安曼北京,国际中转衔接,冬春航季外航",
        "cat_label": "国际航司",
        "summary": "外航11月再添中国相关新线：新西兰航空基督城—东京/珀斯、靛蓝航空非洲线、约旦皇家航空安曼—北京，怎么衔接更顺。",
        "about_note": "本文为机票.CC「航司动态」栏目的国际航司专题，文中新西兰航空基督城—东京成田/珀斯新线、靛蓝航空孟买—达累斯萨拉姆、约旦皇家航空安曼—北京等开航信息综合中国航空新闻网、腾讯新闻等公开报道（2026-11-04 前后）及各航司公告整理。外航冬春洲际运力布局、代码共享与枢纽衔接逻辑综合公开报道与航司公告，属计划口径。文中航班号、班期、机型与开航日期以各航司官方渠道实时公示为准，计划口径可能随运行调整。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "harbin-yiwu-jieyang-route",
        "drafts": ["harbin-yiwu-jieyang-route-2026-11-06.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-11-06",
        "review": STAMP["next_review_rule"],
        "scope": "航线与动态",
        "title_fallback": "南航哈尔滨—义乌—揭阳航线首航",
        "meta_title": "南航哈尔滨—义乌—揭阳航线11月6日首航：冰雪通道怎么买更顺-机票.CC",
        "head_desc_extra": "文中含班期经停航段表、经停 vs 直飞对比、到手总价估算、行李与退改要点、四步下单清单与 FAQ。",
        "keywords": "南航哈尔滨义乌揭阳,哈尔滨揭阳航线,经停航班怎么买,冰雪航线,南航冬春新航线,哈尔滨义乌",
        "cat_label": "新航线首航",
        "summary": "南航哈尔滨—义乌—揭阳航线11月6日首航：班期、经停逻辑、到手总价与退改要点，冰雪通道怎么买更顺。",
        "about_note": "本文为机票.CC「航线资讯」栏目的新航线首航专题，文中哈尔滨—义乌—揭阳新航线班期、航班号与南航黑龙江冬春运力数据整理自中国交通报微信公众号（2026-10-25）航线列表、哈尔滨新闻网（my399，2026-10-23）南航黑龙江分公司换季通报等公开报道及南航公告；票价区间为航司公布的换季特惠起价样本，不含机建燃油，随舱位与日期浮动，不承诺长期稳定。航班时刻、班期、经停时长与可售日期均为计划口径，可能随运行调整，请以南方航空官方渠道实时公示为准。本站不销售机票、不参与任何交易环节，本文不含导流或合作链接。",
    },
    {
        "slug": "nanjing-anshan-route",
        "drafts": ["nanjing-anshan-route-2026-11-07.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-11-07",
        "review": STAMP["next_review_rule"],
        "scope": "航线与动态",
        "title_fallback": "吉祥航空南京鞍山直飞开航",
        "meta_title": "吉祥航空南京—鞍山直飞11月19日开航：华东直奔钢都冰雪怎么买-机票.CC",
        "head_desc_extra": "文中含航班时刻表、直飞 vs 中转对比、到手总价估算、四步下单清单与 FAQ。",
        "keywords": "南京鞍山直飞,吉祥航空南京鞍山,HO1799 HO1800,南京鞍山航线,鞍山机票,冬春航季新航线",
        "cat_label": "新航线开航",
        "summary": "吉祥航空南京—鞍山直飞11月19日开航：班期时刻、到手总价与购票要点，华东直奔钢都冰雪怎么买更稳。",
        "about_note": "本文为机票.CC「航线资讯」栏目的新航线开航专题，文中南京—鞍山直飞航线开航时间、航班号HO1799/HO1800、班期与时刻整理自南京日报/江宁发布（2026-11-02）吉祥航空相关报道及吉祥航空公开信息；到手总价中的机建燃油按国内航线现行标准估算。开航特惠起价为航司换季/开航促销样本口径，不含机建燃油，随舱位与日期浮动，不承诺长期稳定。航班时刻、班期、可售日期均为计划口径，可能随运行调整，请以吉祥航空官方渠道实时公示为准。本站不销售机票、不参与任何交易环节。"
    },
    {
        "slug": "turkish-istanbul-chengdu-route",
        "drafts": ["turkish-istanbul-chengdu-route-2026-11-07.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-11-07",
        "review": STAMP["next_review_rule"],
        "scope": "规则与动态",
        "title_fallback": "土耳其航空成都天府新航线",
        "meta_title": "土耳其航空11月11日新开伊斯坦布尔—成都天府：星空联盟宽体怎么衔接-机票.CC",
        "head_desc_extra": "文中含班期机型表、土航中国四城矩阵、洲际票价区间、中转衔接逻辑、四步清单与 FAQ。",
        "keywords": "土耳其航空成都天府,伊斯坦布尔成都直飞,土航中国航线,波音787-9成都,成都欧洲中转,冬春国际新线",
        "cat_label": "国际新航线",
        "summary": "土耳其航空11月11日新开伊斯坦布尔—成都天府：班期机型、中国矩阵与经伊斯坦布尔中转衔接的比价要点。",
        "about_note": "本文为机票.CC「航司动态」栏目的国际航司专题，文中土耳其航空伊斯坦布尔—成都天府开航时间、机型波音787-9、班期与土航中国大陆航点信息，综合中国航空新闻网（2026-11-04）冬春国际航线报道、土耳其航空公告及公开报道整理。洲际票价区间为公开促销样本口径，不含税，随季节、提前购票天数与汇率浮动，不承诺长期稳定。航班号、时刻、班期与可售日期均为计划口径，可能随运行调整，请以土耳其航空官方渠道实时公示为准。本站不销售机票、不参与任何交易环节。"
    },
    {
        "slug": "flight-blind-box-card-guide",
        "drafts": ["flight-blind-box-card-guide-2026-11-07.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-11-07",
        "review": STAMP["next_review_rule"],
        "scope": "攻略与规则",
        "title_fallback": "机票盲盒与次卡值不值得买",
        "meta_title": "机票盲盒和次卡值不值得买：规则边界与适合人群-机票.CC",
        "head_desc_extra": "文中含盲盒/次卡/畅飞券对比表、可用率算账法、四步判断清单、避坑重点与 FAQ。",
        "keywords": "机票盲盒,飞行次卡,畅飞券,机票盲盒值不值,机票促销避坑,双11机票盲盒",
        "cat_label": "促销避坑",
        "summary": "机票盲盒、次卡、畅飞券的规则边界与适合人群：用可用率算账，和航司会员日特价怎么比才不踩坑。",
        "about_note": "本文为机票.CC「出行攻略」栏目的促销避坑专题，文中机票盲盒、次卡、畅飞券的定价区间与规则特征，综合双11前后各平台活动页公开信息及公开报道（2026-11 前后）整理；航司会员日日期参考各航司公开公告与行业公开整理。文中价格为活动页公开标价样本口径，不含税，随平台与活动规则浮动，不承诺长期稳定。具体退改、兑换、退款以各产品页面规则为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节。"
    },
    {
        "slug": "urumqi-airlines-winter-open-deal",
        "drafts": ["urumqi-airlines-winter-open-deal-2026-11-07.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-11-07",
        "review": STAMP["next_review_price"],
        "scope": "规则与活动",
        "title_fallback": "乌鲁木齐航空开航优惠",
        "meta_title": "乌鲁木齐航空乌鲁木齐—银川—海口开航优惠：冰雪与暖冬300元起怎么抢-机票.CC",
        "head_desc_extra": "文中含开航优惠价格表、班期时刻表、会员日叠加、四步抢购清单与 FAQ。",
        "keywords": "乌鲁木齐航空开航优惠,乌鲁木齐银川海口,乌航特价,海口银川300元,冬春航季特价,银川机票",
        "cat_label": "开航特价",
        "summary": "乌鲁木齐航空乌鲁木齐—银川—海口11月1日开航优惠：海口—银川300元起等价格口径、会员日叠加与退改要点。",
        "about_note": "本文为机票.CC「优惠活动」栏目的开航特价专题，文中乌鲁木齐—银川—海口航线开航时间、航班号UQ3520/UQ3519、班期与时刻、开航优惠起价整理自人民网新疆频道（2026-11-01）乌鲁木齐航空相关报道及乌航公告；会员日下浮信息同步引自上述报道。价格为开航优惠样本口径，不含机建燃油与税费，随舱位与日期浮动，不承诺长期稳定。航班时刻、班期、经停时长与可售日期均为计划口径，可能随运行调整，请以乌鲁木齐航空官方渠道实时公示为准。本站不销售机票、不参与任何交易环节。"
    },
    {
        "slug": "xiamen-addis-ababa-route",
        "drafts": ["xiamen-addis-ababa-route-2026-11-08.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-11-08",
        "review": STAMP["next_review_rule"],
        "scope": "航线与动态",
        "title_fallback": "厦门直飞非洲航线开航",
        "meta_title": "厦门直飞非洲航线11月28日开航：厦航首条非洲线怎么买-机票.CC",
        "head_desc_extra": "文中含航班基本信息表、新航季国际通航点背景、经亚的斯亚贝巴中转逻辑、四步下单清单与 FAQ。",
        "keywords": "厦门直飞非洲,厦门亚的斯亚贝巴,厦航非洲航线,MF807 MF808,福建首条直飞非洲,冬春国际新线",
        "cat_label": "新航线开航",
        "summary": "厦门航空11月28日开通厦门—亚的斯亚贝巴：福建首条直飞非洲线，班期机型、中转衔接与购票要点。",
        "about_note": "本文为机票.CC「航线资讯」栏目的新航线开航专题，文中厦门—亚的斯亚贝巴航线开航时间、航班号MF807/MF808、班期与机型整理自中国民用航空局2026年10月24日新航季说明、厦门航空相关开航公告及公开媒体报道；到手总价中的机建燃油按国内/国际航线现行标准估算。开航特惠起价为航司换季/开航促销样本口径，不含机建燃油与税费，随舱位与日期浮动，不承诺长期稳定。航班时刻、班期、可售日期均为计划口径，可能随运行调整，请以厦门航空官方渠道实时公示为准。本站不销售机票、不参与任何交易环节。"
    },
    {
        "slug": "refund-change-reform-2026",
        "drafts": ["refund-change-reform-2026-2026-11-08.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-11-08",
        "review": STAMP["next_review_rule"],
        "scope": "规则与动态",
        "title_fallback": "机票退改签整改",
        "meta_title": "机票退改签整改来了：10家航司5家OTA需在12月10日前完成-机票.CC",
        "head_desc_extra": "文中含整改五大方向表、行业先行动作、购票保护四步清单与 FAQ。",
        "keywords": "机票退改签整改,退改签阶梯费率,特价票退改,机票退改新规,航司退改规则,12月10日整改",
        "cat_label": "规则变更",
        "summary": "京津冀消协11月6日约谈10家航司5家OTA，12月10日前完成退改签整改：阶梯费率、特价票可退、退票费不高于票价。",
        "about_note": "本文为机票.CC「航司动态」栏目的规则变更专题，文中京津冀三地消协约谈与整改要求整理自中工网（2026-11-06）报道，行业背景引中国航空运输协会相关公开信息、东方航空2026年8月退改规则调整公告及公开媒体报道。退改费率、适用舱位与执行时间以各航空公司及售票平台官方渠道最终公示为准。文中提及的具体整改企业名单以消协通报为准，不对任何单一航司作负面断言。本站不销售机票、不参与任何交易环节。"
    },
    {
        "slug": "flight-price-alert-guide",
        "drafts": ["flight-price-alert-guide-2026-11-08.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-11-08",
        "review": STAMP["next_review_rule"],
        "scope": "攻略与工具",
        "title_fallback": "机票降价提醒怎么用",
        "meta_title": "机票降价提醒怎么用：设置预警与比价买到更低价的实操方法-机票.CC",
        "head_desc_extra": "文中含比价口径表、降价提醒设置五步、含税总价核对清单与 FAQ。",
        "keywords": "机票降价提醒,机票价格预警,机票比价,含税总价,机票什么时候买便宜,机票监控工具",
        "cat_label": "购票技巧",
        "summary": "机票降价提醒怎么设置、比价为什么看含税总价、一天里有没有捡漏时段，以及收到提醒后该不该下手的判断清单。",
        "about_note": "本文为机票.CC「出行攻略」栏目的购票技巧专题，文中方法整理自公开报道中关于机票比价、价格监控与购票时机的通用建议（2026年11月前后），并结合本站既有购票攻略综合而成。机票价格实时变动、平台规则各异，文中时段规律为经验性观察而非稳定承诺，请以各平台与航空公司官方渠道实际展示为准。本站不销售机票、不参与任何交易环节。"
    },
    {
        "slug": "triple-airline-double11-cards",
        "drafts": ["triple-airline-double11-cards-2026-11-08.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-11-08",
        "review": STAMP["next_review_price"],
        "scope": "规则与活动",
        "title_fallback": "三大航双11机票次卡",
        "meta_title": "三大航双11机票次卡横向对比：国航南航东航怎么选才不亏-机票.CC",
        "head_desc_extra": "文中含国航/南航/东航次卡对比表、单段成本算法、四步核对清单与 FAQ。",
        "keywords": "双11机票次卡,国航国际次卡,南航国际次卡,东航国际次卡,三大航双11,机票次卡怎么选",
        "cat_label": "双11次卡",
        "summary": "国航、南航、东航双11国际次卡横向对比：票面价、税费、覆盖方向与兑换限制，用单段成本算清值不值得囤。",
        "about_note": "本文为机票.CC「优惠活动」栏目的双11次卡解读专题，文中三大航次卡价格梯度、税费样本与兑换规则，整理自2026年双11前后飞猪、携程等平台活动页公开信息及公开媒体报道（2026年11月前后）。文中价格为活动页公开标价样本口径，不含税，随平台与活动规则浮动，不承诺长期稳定；具体退改、兑换、退款以各产品页面规则为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节。"
    },

    {
        "slug": "zhanjiang-wuchuan-winter-routes",
        "drafts": ["zhanjiang-wuchuan-winter-routes-2026-11-09.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-11-09",
        "review": STAMP["next_review_rule"],
        "scope": "航线与动态",
        "title_fallback": "湛江吴川机场冬春航季航线",
        "meta_title": "湛江吴川机场冬春航季航线推介会：39条航线与300元起特价怎么买-机票.CC",
        "head_desc_extra": "文中含湛江冬春航季航线数量与通航城市、300/400/500元三档起售价表、枢纽加密班次表、周边机场比价与下单清单及 FAQ。",
        "keywords": "湛江吴川机场,湛江机票,湛江冬春航季,湛江300元机票,湛江北京航班,粤西机票",
        "cat_label": "机场航线",
        "summary": "湛江吴川机场冬春航季运营39条航线、39座城市，多条湛江出发航线起售价压到300/400/500元三档，枢纽班次同步加密。",
        "about_note": "本文为机票.CC「航线资讯」栏目的机场航线专题，文中航线数量、通航城市、合作航司与各档起售价区间，整理自湛江吴川国际机场2026-2027冬春航季航线推介会公开报道（南方+、湛江机场公司，2026-11-05）等公开渠道，均标注时间口径；文中“起售价不高于300/400/500元”为机场与航司活动样本口径，不含机建燃油与税费，随舱位与日期浮动，不承诺长期稳定。航班时刻、班期、可售日期均为计划口径，可能随运行调整，请以航空公司官方渠道实时公示为准。本站不销售机票、不参与任何交易环节。"
    },
    {
        "slug": "spring-airlines-winter-phase2",
        "drafts": ["spring-airlines-winter-phase2-2026-11-09.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-11-09",
        "review": STAMP["next_review_rule"],
        "scope": "航线与动态",
        "title_fallback": "春秋航空冬春航季第二期",
        "meta_title": "春秋航空冬春航季第二期新开复飞加密：冰雪避寒海岛三线怎么买-机票.CC",
        "head_desc_extra": "文中含春秋冬春第二期冰雪/避寒/海岛三线航线表、低成本承运低价票注意事项、购票要点清单与 FAQ。",
        "keywords": "春秋航空冬春航季,春秋航空新航线,冰雪游机票,避寒机票,海岛机票,春秋航空航线计划",
        "cat_label": "航季航线",
        "summary": "春秋航空冬春航季第二期新开复飞加密，冰雪、避寒、海岛三线成网：成都阿勒泰天天班、上海三亚天天班、宁波普吉等。",
        "about_note": "本文为机票.CC「航司动态」栏目的航季航线专题，文中新开、复飞、加密航线与班期信息，整理自春秋航空官网《2026-2027冬春航季换季新开复飞及加密航线第二期》公告（2026-10-28）等公开渠道，均标注时间口径；文中班期、航班号与可售日期为计划口径，可能随运行调整。机票价格实时变动，请以春秋航空官方渠道实时公示为准。文中提及的具体产品与低价起价以航司活动页为准，不对任何单一航司作负面断言。本站不销售机票、不参与任何交易环节。"
    },
    {
        "slug": "family-child-flight-booking-guide",
        "drafts": ["family-child-flight-booking-guide-2026-11-09.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-11-09",
        "review": STAMP["next_review_rule"],
        "scope": "攻略与规则",
        "title_fallback": "寒假家庭出游机票怎么买",
        "meta_title": "寒假家庭出游机票怎么买：儿童票、亲子权益与行李额度决策清单-机票.CC",
        "head_desc_extra": "文中含儿童票计算方式表、寒假提前订票节奏、亲子权益与行李额度要点、带娃选座值机与下单清单及 FAQ。",
        "keywords": "寒假家庭出游机票,儿童机票怎么算,亲子机票优惠,家庭出游行李,寒假机票提前多久买,带娃坐飞机",
        "cat_label": "家庭出行",
        "summary": "寒假家庭出游机票怎么买：儿童票未必比成人折扣票便宜、亲子券先领后用、行李回程要预留，附下单前核对清单。",
        "about_note": "本文为机票.CC「出行攻略」栏目的家庭出行专题，文中儿童票计算、亲子权益与行李额度等方法，综合自公开报道中关于寒假、春节家庭出游订票与平台亲子权益的通用建议（2026年11月前后），并结合本站既有购票攻略整理；文中权益数额、适用航线与有效期随活动页面变化，请以各平台与航空公司官方渠道实际展示为准。机票价格实时变动，请以官方渠道为准。本站不销售机票、不参与任何交易环节。"
    },
    {
        "slug": "double11-flight-snapshot-2026",
        "drafts": ["double11-flight-snapshot-2026-11-09.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-11-09",
        "review": STAMP["next_review_price"],
        "scope": "规则与活动",
        "title_fallback": "双11机票抢购倒计时",
        "meta_title": "双11机票抢购倒计时：11月9-11日航司限时促销日历与下单核对清单-机票.CC",
        "head_desc_extra": "文中含双11机票抢购时间节点、春秋低至个位数起价与东航会员日直减、厦航吉祥深航动作、双11与日常打折票区别及核对清单与 FAQ。",
        "keywords": "双11机票,双11机票抢购,春秋航空9元机票,东航双11直减,机票促销日历,双11机票怎么买",
        "cat_label": "双11抢购",
        "summary": "双11机票抢购倒计时：11月9-11日航司限时抢购、东航11.11会员直减、厦航吉祥深航优惠券，附下单核对清单。",
        "about_note": "本文为机票.CC「优惠活动」栏目的双11抢购解读专题，文中抢购时间、折扣比例、起价与产品信息，整理自携程、飞猪等平台双11机票活动页公开信息及公开媒体报道（2026年11月前后），均标注时间口径；文中起价为活动样本口径，不含机建燃油与税费，随平台与活动规则浮动，不承诺长期稳定。具体退改、兑换、退款以各产品页面规则为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节。"
    },

    {
        "slug": "lishui-through-checkin-shenzhen",
        "drafts": ["lishui-through-checkin-shenzhen-2026-11-10.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-11-10",
        "review": STAMP["next_review_rule"],
        "scope": "航线与动态",
        "title_fallback": "丽水机场经深圳国际通程中转",
        "meta_title": "丽水机场国际通程中转：支线小城联程票怎么一票到底-机票.CC",
        "head_desc_extra": "文中含丽水机场五地中转点、通程联程票与自己拼票的对照、证件与衔接时间清单、四步办理流程与常见问题。",
        "keywords": "丽水机场国际通程中转,通程航班一票到底,联程机票行李直挂,支线机场中转,国际中转证件",
        "cat_label": "支线通程",
        "summary": "支线小城出发，国际联程票怎么买才一票到底：先判断是不是通程票，再核对证件与衔接时间。",
        "about_note": "本文为机票.CC「航线资讯」栏目的支线通程专题，文中丽水机场新增经深圳国际通程业务、五地中转点、四步办理流程与累计服务数据，整理自丽水机场公开信息及腾讯新闻、丽水网等公开报道（2026-11-09）；「累计保障国际通程旅客8564人次、衔接超37个境外目的地」为机场公布的累计口径、截至报道时点。通程航班定义参考民航局《国内通程航班管理办法》及中国民航网相关解读，证件与衔接时间说明参考中国民航网国际中转服务科普。航班计划、通程可用组合、证件与过境签要求均为计划口径，可能随运行调整，请以承运航司、机场及目的地官方渠道最新公布为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供价格与购票链接。",
    },
    {
        "slug": "shenzhen-airlines-winter-2026",
        "drafts": ["shenzhen-airlines-winter-2026-2026-11-10.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-11-10",
        "review": STAMP["next_review_rule"],
        "scope": "航线与动态",
        "title_fallback": "深圳航空冬春航季新增加密航线",
        "meta_title": "深圳航空冬春航季新增加密航线与悉尼直飞怎么选-机票.CC",
        "head_desc_extra": "文中含国内新开加密航线表、深圳直飞悉尼班期与双时区时刻表、国际航线表、换季后核对清单与常见问题。",
        "keywords": "深圳航空冬春航季,深圳直飞悉尼,新增加密航线,航班换季核对,国内支线新航线",
        "cat_label": "换季选线",
        "summary": "同一份航季计划对两个人意思不同：要去澳洲的人看直飞，在支线小城的人看多了哪些中转选择。",
        "about_note": "本文为机票.CC「航司动态」栏目的换季选线专题，文中深圳航空2026冬春航季国内新开与加密航线、国际新开与加密航线、深圳往返悉尼班期机型与时刻，整理自深圳航空公告、民用航空网及中国民航报系航季汇总公开报道（2026年10月至11月）；「预计新航季国际航班数量同比增长近10%」为计划口径的预计值、以官方公告为准。航班号、班期、时刻、执飞机型与配套服务（免费中转住宿、专享权益、空巴联运）均为计划信息，适用条件与覆盖范围可能调整，请以承运航司及机场官方渠道最新公布为准。文中不对任何单一航司或平台作负面断言，不提供价格与购票入口。本站不销售机票、不参与任何交易环节。",
    },
    {
        "slug": "winter-weather-flight-disruption",
        "drafts": ["winter-weather-flight-disruption-2026-11-10.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-11-10",
        "review": STAMP["next_review_rule"],
        "scope": "攻略与规则",
        "title_fallback": "冬季雨雪航班延误怎么办",
        "meta_title": "冬季雨雪航班延误怎么办：购票留冗余与全流程处置清单-机票.CC",
        "head_desc_extra": "文中含购票阶段冗余设计、延误后食宿责任四类情形、冬季行前三张对照表，不正常航班五步处置清单与常见问题。",
        "keywords": "冬季航班延误,雨雪天气出行,航班正常管理规定,非自愿退改,航班延误证明",
        "cat_label": "延误处置",
        "summary": "手册管的是行业侧的保障流程，旅客侧能做的是买票时留冗余、延误后会按顺序处置。",
        "about_note": "本文为机票.CC「出行攻略」栏目的冬季不正常航班处置专题，文中民航局首次印发冬季运行保障工作手册、四阶段17项工作流程及2026年12月至2027年2月全国航班正常率不低于88%的目标，整理自中国民航报、中国民航网公开报道（2026-11-09至11-10），88%为通知目标值、非已实现结果；旅客权利、食宿责任四类情形、信息通告时限与机上延误处置，依据中国民用航空局官网「不正常航班」专题及《航班正常管理规定》相关条款；冬季行前准备与防诈骗提示参考中国民航网、中国民航报科普内容。具体服务与退改以承运航司运输总条件、客票使用条件及现场公告为准。本文不指导规避监管与退改规则，不对任何单一航司或平台作负面断言。本站不销售机票、不参与任何交易环节、不为票务机构导流。",
    },
    {
        "slug": "tianjin-air-intl-earlybird",
        "drafts": ["tianjin-air-intl-earlybird-2026-11-10.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-11-10",
        "review": STAMP["next_review_price"],
        "scope": "规则与活动",
        "title_fallback": "国际早鸟票怎么买",
        "meta_title": "国际早鸟票怎么买：7条国际线的下浮区间与缺口程-机票.CC",
        "head_desc_extra": "文中含7条优惠航线、单程往返与缺口程行程结构、留学生行李权益三张对照表，缺口程订法清单与常见问题。",
        "keywords": "国际早鸟票,天津航空国际特惠,票价下浮区间,缺口程机票,留学生额外行李",
        "cat_label": "早鸟规则",
        "summary": "不催单，只把下浮口径、缺口程怎么用与留学生行李权益的适用条件讲清楚。",
        "about_note": "本文为机票.CC「优惠活动」栏目的早鸟票规则解读专题，文中购票时间、7条优惠航线、8%至10%的下浮幅度区间、行程结构与留学生额外行李权益，整理自中国日报网天津频道（2026-11-09）、北方网及津云（2026-11-06）与天津航空公告等公开渠道；下浮幅度8%至10%为官方公布口径的区间值，指相对某一基准票价的比例，并非最终支付价，具体规则以购票页面及政策文件为准；购票时间「即日起至2026-11-21」仅为事实陈述。缺口程与早鸟票通用注意事项参考公开的行程结构科普与第三方购票窗口资料，属行业普遍规律，与本政策的8%至10%下浮无关。航线、舱位、权益与渠道以承运航司官方渠道最新公布为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不报价、不比价、不承诺任何价格或权益结果。",
    },
    {
        "slug": "turkish-air-chengdu-istanbul-1111",
        "drafts": ["turkish-air-chengdu-istanbul-1111-2026-11-11.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-11-11",
        "review": STAMP["next_review_rule"],
        "scope": "航线与动态",
        "title_fallback": "土耳其航空成都天府—伊斯坦布尔开航",
        "meta_title": "土耳其航空成都天府—伊斯坦布尔开航：成都直飞伊斯坦布尔机票怎么买-机票.CC",
        "head_desc_extra": "文中含土航开航班期机型、成都直飞伊斯坦布尔双航司格局、首航票价口径说明、土耳其免签与购票核对清单。",
        "keywords": "土耳其航空成都直飞伊斯坦布尔,成都天府伊斯坦布尔航线,成都飞伊斯坦布尔机票,土航787-9开航,土耳其免签",
        "cat_label": "新航线",
        "summary": "土航开通成都天府—伊斯坦布尔直飞后成都直飞土耳其实现天天有直飞，首航票价口径需按时间核对。",
        "about_note": "本文为机票.CC「航线资讯」栏目的航线动态专题，文中土航2026-11-11开通成都天府—伊斯坦布尔直飞、每周3班787-9执飞、中国大陆航点增至4个、与川航合计每周7-10班天天直飞、首航单边含税约2500元等，整理自中国航空新闻网（2026-11-04）、人民网四川频道（2026-07-26）的公开报道及成都发布、红星新闻2026年10月公开口径；首航票价2500元为2026年7月报道口径，非当前票价。土耳其自2026-01-02起对持普通护照的中国公民免签为公开政策信息。班期、票价、时刻等动态信息可能随航司调整而变化，订票前请以土耳其航空官网实时查询为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不报价、不比价。",
    },
    {
        "slug": "sun-phuquoc-shanghai-hanoi",
        "drafts": ["sun-phuquoc-shanghai-hanoi-2026-11-11.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-11-11",
        "review": STAMP["next_review_price"],
        "scope": "规则与活动",
        "title_fallback": "太阳富国航空上海—河内开航八折购票指南",
        "meta_title": "上海到河内机票怎么订：开航八折购票指南与红眼时刻表-机票.CC",
        "head_desc_extra": "文中含上海—河内每日1班时刻表、八折基础票价口径、eSIM领取条件、下单核对清单与常见问题。",
        "keywords": "上海到河内机票,太阳富国航空开航,上海河内八折机票,红眼航班时刻表,越南航线开航",
        "cat_label": "开航促销",
        "summary": "太阳富国航空开航上海—河内每日1班，基础票价八折不含税费，出票窗口仅一个月。",
        "about_note": "本文为机票.CC「优惠活动」栏目的开航促销专题，文中太阳富国航空2026-11-27开通上海—河内每日直飞、空客A321neo执飞、基础票价八折（不含税费）、2026-10-31至11-30出票窗口、深夜到凌晨时刻表、符合条件旅客可领5GB eSIM等，整理自中国航空新闻网（2026-11-04）公开报道与太阳富国航空官网促销页口径；航司官网促销页显示该航线11月26日起投入运营，与媒体报道的11月27日存在一天差异，以航司官方渠道实际查询为准。八折为基础票价口径，不含机建燃油与税费，实际支付以出票时显示的含税总价为准。时刻、促销规则、eSIM与会员权益等动态信息可能随航司调整而变化，请以承运航司官方渠道最新公布为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不承诺任何价格结果。",
    },
    {
        "slug": "nov-ski-trip-flights",
        "drafts": ["nov-ski-trip-flights-2026-11-11.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-11-11",
        "review": STAMP["next_review_rule"],
        "scope": "攻略与规则",
        "title_fallback": "11月滑雪游机票怎么买最划算",
        "meta_title": "11月滑雪游机票怎么买最划算：张家口阿勒泰预订量大增后怎么订-机票.CC",
        "head_desc_extra": "文中含张家口阿勒泰预订量同比数据、雪季三个价格窗口、长途与短途目的地策略、雪具托运与带娃核对清单。",
        "keywords": "滑雪机票怎么买,张家口机票预订量,阿勒泰机票,雪季机票价格窗口,雪具托运规则",
        "cat_label": "雪季攻略",
        "summary": "滑雪游预订量同比大增不等于票价大涨，雪季机票按价格窗口和目的地类型分策略订。",
        "about_note": "本文为机票.CC「出行攻略」栏目的雪季购票攻略专题，文中张家口机票预订量同比约+270%、阿勒泰约+50%、11月国内航线机票预订量超1864万张、新航季首月沈阳大连约+20%等数据，整理自重庆日报/潮新闻2026-11-05关于航旅纵横大数据的报道、中国民航网相关报道、经济日报2026-10-30冰雪游目的地报道与央视新闻机票捡漏窗口报道；预订量为报道时点口径，反映需求热度而非价格信号，票价与班次以实时查询和航司官方公布为准。雪具托运按超规行李口径核对、儿童票按年龄或身高口径执行为通用规则，具体以承运航司运输总条件为准。本文不指导规避监管与退改规则，不对任何单一航司或平台作负面断言。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不报价、不承诺任何价格结果。",
    },
    {
        "slug": "southern-airlines-winter-warm-flights",
        "drafts": ["southern-airlines-winter-warm-flights-2026-11-11.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-11-11",
        "review": STAMP["next_review_rule"],
        "scope": "航线与动态",
        "title_fallback": "长者机票冬春航季南下过冬订票指南",
        "meta_title": "长者机票怎么买最划算：冬春航季南下过冬订票指南-机票.CC",
        "head_desc_extra": "文中含冬春航季避寒航线格局、南航候鸟长者产品航线与客座率口径、长者订票通用省钱点与南下时间节奏清单。",
        "keywords": "长者机票怎么买,冬春航季避寒航线,南航候鸟长者产品,南下过冬机票,昆明三亚海口机票",
        "cat_label": "航司专题",
        "summary": "长者南下过冬机票的答案不在找最便宜的一张票，而在行程稳、退改松、服务配套齐。",
        "about_note": "本文为机票.CC「航司动态」栏目的航司专题，文中2026冬春航季整体规模（216家航司每周约11.6万班、34家航司新开288条国内航线）、昆明三亚海口位列国内热门目的地前十、惠州揭阳预订量同比约+30%等，整理自经济日报2026-10-30冬春航季报道与航旅纵横新航季首月数据；南航「候鸟长者产品」覆盖长春、北京大兴、哈尔滨、沈阳飞三亚海口航线、预计11月客座率超80%为航司口径（客座率表述另见央视新闻相关报道），产品条款以中国南方航空官网最新公布为准。客座率等预计值不代表实际销售情况，长者票价产品以航司官方公布为准。本文不指导规避监管与退改规则，不对任何单一航司或平台作负面断言。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不报价、不承诺任何价格结果。",
    },
    {
        "slug": "shaoyang-wugang-shanghai-kunming-route",
        "drafts": ["shaoyang-wugang-shanghai-kunming-route-2026-11-12.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-11-12",
        "review": STAMP["next_review_rule"],
        "scope": "航线与动态",
        "title_fallback": "邵阳武冈机场开通上海浦东=邵阳=昆明航线",
        "meta_title": "邵阳武冈机场11月17日开通上海浦东=邵阳=昆明航线：经停航线机票怎么买-机票.CC",
        "head_desc_extra": "文中含上海浦东=邵阳=昆明每周3班时刻表、通航前4班230元与常规350元裸票价口径、经停航线行李与分段核对清单。",
        "keywords": "邵阳武冈机场新航线,上海浦东邵阳昆明航线,邵阳新航线机票,经停航线怎么买,上海航空737-800",
        "cat_label": "新航线",
        "summary": "邵阳武冈机场11月17日开通上海浦东=邵阳=昆明经停航线，通航前4班特价低至230元为裸票价口径。",
        "about_note": "本文为机票.CC「航线资讯」栏目的航线动态专题，文中邵阳武冈机场2026-11-17开通上海浦东=邵阳=昆明经停航线、上海航空737-800执飞每周二四六3班、通航前4班特价低至230元、常规特价低至350元、经停邵阳约50分钟、执行时间2026-11-17至2027-2-28等，整理自新湖南/湖南日报2026年11月公开报道；230元与350元均为不含税及民航发展基金的裸票价口径，特价票数量有限先买先得，最终以查询价格为准。时刻表执行时间与正式时刻以航空公司发布为准。班期、票价、行李政策等动态信息可能随航司调整而变化，订票前请以上海航空官方渠道实时查询为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不报价、不比价、不承诺任何价格结果。",
    },
    {
        "slug": "spring-airlines-shenyang-new-4-routes",
        "drafts": ["spring-airlines-shenyang-new-4-routes-2026-11-12.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-11-12",
        "review": STAMP["next_review_rule"],
        "scope": "航线与动态",
        "title_fallback": "春秋航空沈阳冬春航季新开4条航线",
        "meta_title": "春秋航空沈阳冬春航季新开4条航线：经停航线行李额度与购票要点-机票.CC",
        "head_desc_extra": "文中含沈阳新开4条经停航线航点表、周232班与4.3万座运力口径、行李额度线上购买方法与GP政府采购机票业务说明。",
        "keywords": "春秋航空沈阳新航线,春秋航空冬春航季,沈阳经张家口深圳,沈阳经扬州泉州,春秋航空行李额度",
        "cat_label": "航司专题",
        "summary": "春秋航空沈阳冬春航季新开4条经停航线5个航点，周计划进出港232班，行李额度线上提前购买更灵活。",
        "about_note": "本文为机票.CC「航司动态」栏目的航司专题，文中2026冬春航季春秋航空沈阳新开沈阳经张家口至深圳、经扬州至泉州、经石家庄至嘉峪关、经菏泽至厦门4条经停航线及5个航点、周计划进出港航班232班、周往返座位量超4.3万座、行李额度线上提前购买、GP政府采购机票业务覆盖所有航线等，整理自辽宁省人民政府/新华网沈阳2026-11-05公开报道；232班与4.3万座为周计划口径，不代表每天每条线都有班。班期、时刻、票价、行李政策、GP业务规则等动态信息可能随航司调整而变化，订票前请以春秋航空官方渠道实时查询为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不报价、不比价、不承诺任何价格结果。",
    },
    {
        "slug": "winter-season-fare-drop-window",
        "drafts": ["winter-season-fare-drop-window-2026-11-12.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-11-12",
        "review": STAMP["next_review_price"],
        "scope": "数据与活动",
        "title_fallback": "冬春航季换季初期机票价格大跳水",
        "meta_title": "冬春航季换季初期机票价格大跳水：捡漏窗口怎么抓-机票.CC",
        "head_desc_extra": "文中含换季捡漏窗口逻辑、主要客源地降价样本区间表、冰雪航线与儿童票预订量数据口径、下单核对清单与常见误区。",
        "keywords": "冬春航季机票降价,换季机票捡漏,特价机票捡漏窗口,机票大跳水,冰雪航线预订量",
        "cat_label": "错峰捡漏",
        "summary": "换季初期是航司集中释放低价票的窗口期，但降幅是相对比例、价格实时浮动、特价票数量有限。",
        "about_note": "本文为机票.CC「优惠活动」栏目的错峰捡漏专题，文中冬春航季持续至2027-3-27、换季初期为低价票窗口期、珠海飞宁波低至约200元、深圳至宁波南京重庆杭州约200元上下、南京至大连厦门贵阳福州西安约200元左右等价位，整理自央视新闻2026年11月、澎湃新闻、丹阳新闻网2026-11-10公开报道及携程App、去哪儿App订票平台查询样本；2000公里以上长途冰雪航线11月至春节前预订量同比增长2倍、12岁及以下儿童机票预订量同比上涨91%为央视新闻2026年11月报道口径。文中所列价位均为媒体报道时点的裸票价样本，不含机建燃油及税费，特价票数量有限、价格实时浮动，最终以订票平台实时查询及确认支付时的实际价格为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不报价、不比价、不承诺任何价格结果。",
    },
    {
        "slug": "children-flight-ticket-booking-guide",
        "drafts": ["children-flight-ticket-booking-guide-2026-11-12.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-11-12",
        "review": STAMP["next_review_rule"],
        "scope": "攻略与规则",
        "title_fallback": "儿童机票怎么买",
        "meta_title": "儿童机票怎么买：儿童票年龄身高口径与换季带娃出行购票攻略-机票.CC",
        "head_desc_extra": "文中含儿童票年龄身高口径对照表、儿童票与成人票价格差异、换季带娃购票策略与带娃乘机核对清单。",
        "keywords": "儿童机票怎么买,儿童票年龄身高口径,婴儿票儿童票价格,换季带娃出行,儿童乘机证件",
        "cat_label": "带娃出行",
        "summary": "儿童票按年龄或身高口径执行，与成人票有价格差异，换季带娃出行要核对口径、行李、退改与证件。",
        "about_note": "本文为机票.CC「出行攻略」栏目的带娃出行购票攻略专题，文中12岁及以下儿童机票预订量同比上涨91%为央视新闻2026年11月报道口径，反映需求热度而非价格信号；儿童票年龄身高口径（婴儿票约全价10%、儿童票约全价50%）、价格差异、行李额度、证件要求等均以承运航司运输总条件最新公布为准，不同航司口径存在差异，订票前请向承运航司核实。本文不指导规避监管与退改规则，不对任何单一航司或平台作负面断言。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不报价、不承诺任何价格结果。",
    },
    {
        "slug": "hefei-winter-89-routes",
        "drafts": ["hefei-winter-89-routes-2026-11-13.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-11-13",
        "review": STAMP["next_review_rule"],
        "scope": "航线与动态",
        "title_fallback": "合肥新桥机场冬春航季89条航线怎么买",
        "meta_title": "合肥新桥机场冬春航季89条航线怎么买：合肥机票新增航点与国际港澳线路核对要点-机票.CC",
        "head_desc_extra": "文中含新增五个航点出行场景对照表、国际及地区线路班次口径差异说明、含税总价构成与换季后六步核对清单。",
        "keywords": "合肥机票,合肥新桥机场冬春航季,合肥新增航点,合肥到中国香港航班,合肥机场国际航线",
        "cat_label": "机场航季",
        "summary": "89条客运航线与64个航点是航季计划口径，买合肥机票要按日期核对新增航点与港澳线路班次。",
        "about_note": "本文为机票.CC「航线资讯」栏目的机场航季专题，文中30家航司、89条客运航线、64个航点、新增遵义新舟／西昌／延安／惠州／通辽航点、加密冰雪与度假方向、国际及地区线路覆盖首尔／新加坡／中国香港／中国澳门、香港快运加密后每周8班等，整理自新华网安徽频道2026-11-12《合肥机场2026年冬航季新增航班、加密航线》（记者周勇）；航季执行区间2026-10-25至2027-3-27。关于香港至合肥往返航线12月3日开航的另一表述来自11月中旬行业资讯汇总，两种口径差异已在正文注明。以上均为航季计划口径，班期、时刻、票价、行李与退改规则可能随航司调整而变化，订票前请以承运航司官方渠道实时查询为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不报价、不比价、不承诺任何价格结果。",
    },
    {
        "slug": "tianjin-air-autumn-break-group",
        "drafts": ["tianjin-air-autumn-break-group-2026-11-13.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-11-13",
        "review": STAMP["next_review_price"],
        "scope": "航司与规则",
        "title_fallback": "天津航空秋假出行服务怎么买",
        "meta_title": "天津航空秋假出行服务怎么买：同行拼团机票优惠与同时退改规则核对要点-机票.CC",
        "head_desc_extra": "文中含秋假优惠航线方向表、同行拼团五条适用条件与同时退改条款、折扣与单独退票成本的算账框架及下单核对清单。",
        "keywords": "秋假机票,天津航空秋假出行,同行拼团购票优惠,部分航线200元起,同时退改规则",
        "cat_label": "航司专题",
        "summary": "3至6人同行可享5%至8%优惠，但同行须同时退改、单独退票收取100%手续费，读清条款再下单。",
        "about_note": "本文为机票.CC「航司动态」栏目的航司专题，文中来津研学直飞城市、部分航线优惠目的地、天津出港优惠方向、呼和浩特至海拉尔等部分航线票价200元起、3至6人同行经海南航空App实名认证购天津航空部分国内自营航班指定舱位享5%至8%优惠、适用航班日期即日起至2026-11-30、同行须同时办理退票改签且单独退票收取100%退票手续费等，整理自北方网津云新闻2026-11-12《天津航空推出秋假出行服务 研学与错峰游航线选择增加》（记者刘畅）。200元起为报道时点的部分航线起价样本，通常不含民航发展基金与燃油附加费、对应指定日期与有限配额，不代表长期稳定价格；航班范围、舱位、优惠幅度、适用日期与退改条款均可能调整，请以海南航空App及天津航空官方渠道实时公示为准。本文只作规则解读，不指导规避监管与退改规则，不对任何单一航司或平台作负面断言。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流。",
    },
    {
        "slug": "miles-award-ticket-value",
        "drafts": ["miles-award-ticket-value-2026-11-13.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-11-13",
        "review": STAMP["next_review_rule"],
        "scope": "攻略与规则",
        "title_fallback": "积分兑换机票怎么算才划算",
        "meta_title": "积分兑换机票怎么算才划算：里程折扣兑换、次卡与现金票的总价对照-机票.CC",
        "head_desc_extra": "文中含积分价值换算公式、三类购票方式总价对照表、兑换所需积分与税费核对项及六步操作清单。",
        "keywords": "积分兑换机票,里程兑换机票怎么算,积分6.6折兑换,机票次卡单段成本,积分票退改规则",
        "cat_label": "购票技巧",
        "summary": "积分打折改的是所需里程而非票价，用折后积分乘以每积分价值，再与同日现金含税总价比较。",
        "about_note": "本文为机票.CC「出行攻略」栏目的购票技巧专题，文中11-13上午10点起东航、上航实际承运全部国内航线（不含中国港澳台地区）开放积分6.6折兑换、适用航班日期至2026-12-31、覆盖上海至青岛／厦门／北京／三亚等航线、最高可省超6000点积分，以及带标签国内部分航线至高直减11%、「行享东方」次卡新增澳大利亚航线最低800元起、上海迪士尼机景套餐人均575元起等，整理自《中国民航报》、中国民航网2026-11-11《东方航空「11.11」大促 多重福利助力年末出行》（记者钱擘）。「起」「至高」「最高」类表述对应指定产品、指定日期与有限名额，不代表长期稳定价格；兑换所需积分、可兑航班、税费、退改与里程累积规则以航司常旅客计划条款及官方渠道实时公示为准。文中价值换算为不含具体报价的方法框架，P、M、v均为示意变量，不构成价格承诺或比价结论。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流。",
    },
    {
        "slug": "yunnan-air-travel-coupon",
        "drafts": ["yunnan-air-travel-coupon-2026-11-13.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-11-13",
        "review": STAMP["next_review_price"],
        "scope": "数据与活动",
        "title_fallback": "云闪付航旅消费券怎么用",
        "meta_title": "云闪付航旅消费券怎么用：入滇机票满减与昆明中转权益购票要点-机票.CC",
        "head_desc_extra": "文中含消费券适用条件与满减档位表、领券支付四步流程、昆明中转与空铁联运权益对照及下单核对要点。",
        "keywords": "航旅消费券,云闪付机票满减,入滇机票优惠,昆明中转免费接驳,东航祥鹏直销渠道",
        "cat_label": "惠民活动",
        "summary": "消费券限定云闪付领取、东航祥鹏直销渠道购入滇机票并云闪付支付，满减要按含税总价算。",
        "about_note": "本文为机票.CC「优惠活动」栏目的惠民活动专题，文中云闪付航旅专项消费券活动期即日起至2026-12-31、通过东航与祥鹏官方直销渠道购入滇机票并云闪付支付享单笔实付满500元立减60元与满1000元立减100元、每人最多两次且每单限一张、39号专属安检通道、13个城市空铁免费接驳、中转超6小时免费城市观光、隔夜中转休息与免费中转酒店、祥鹏「海天无限」一次值机行李直挂、东航「云南区域通」省内灵活改起降点、藏航冬日次卡昆明飞拉萨529元起与飞昌都729元起及昆明机场换季后新增航点等，整理自云南网2026-11-12社会频道与文旅频道两篇公开报道。两篇报道对活动日期分别记为11-11启幕与11-12举行推介会，差异已在正文注明；「起」类价格均为特定时点的产品起价样本，不含机建燃油费或税费、对应指定日期与有限名额，不代表长期稳定价格。所有权益的适用条件、班期、票价、行李与退改规则均可能调整，请以云闪付活动页面、航司官方渠道与机场公告为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不报价、不比价、不承诺任何价格结果。",
    },
    {
        "slug": "anyang-new-stopover-route",
        "drafts": ["anyang-new-stopover-route-2026-11-15.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-11-15",
        "review": STAMP["next_review_rule"],
        "scope": "航线与动态",
        "title_fallback": "安阳新增航点后机票怎么买",
        "meta_title": "安阳新增航点后机票怎么买：乌鲁木齐=安阳=厦门经停航线的分段购票要点-机票.CC",
        "head_desc_extra": "文中含航班时刻与经停结构表、三类行程核对表、含税总价构成表及六步核对清单。",
        "keywords": "安阳机票,乌鲁木齐安阳厦门航线,安阳新增航点,经停航班机票怎么买,分段购票",
        "cat_label": "经停航线",
        "summary": "这条经停航线每周一三五日执飞，买安阳机票要按航段核对班期、过站与含税总价。",
        "about_note": "本文为机票.CC「航线资讯」栏目的经停航线专题，文中2026冬春航季开通乌鲁木齐=安阳=厦门航线、同步新增安阳航点、由一家承运人独家执飞、空客A320执飞、班期每周一三五日、去程GS7461（08:05乌鲁木齐出港、11:50抵达安阳经停、12:35起飞、14:55抵达厦门）、回程GS7462（15:55厦门出港、18:25安阳经停、19:10起飞、23:45抵达乌鲁木齐）、乌鲁木齐至安阳单程500元起与乌鲁木齐至厦门段单程800元起（均不含税、以实际查询为准）等，整理自中新网新疆2026-11-14《天津航空乌鲁木齐安阳厦门航线进入冬春出行黄金期 助力区域互联互通》（记者姚天莉）。以上均为航季计划口径与报道时点样本，起价对应指定日期与有限舱位，不含民航发展基金与燃油附加费，不代表长期稳定价格；班期、时刻、经停过站流程、票价、行李与退改规则均可能调整，请以承运航司官方渠道实时公示为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不报价、不比价、不承诺任何价格结果，不指导规避监管与退改规则，不对任何航司或平台作负面断言。",
    },
    {
        "slug": "hainan-air-changsha-11-roundtrips",
        "drafts": ["hainan-air-changsha-11-roundtrips-2026-11-15.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-11-15",
        "review": STAMP["next_review_price"],
        "scope": "航司与规则",
        "title_fallback": "海南航空长沙冬春航季加密11对往返航班",
        "meta_title": "海南航空长沙冬春航季加密11对往返航班：快线与秋假加班运力怎么挑-机票.CC",
        "head_desc_extra": "文中含加密结构口径表、四类航班挑选对照表、含税总价四维比较及六步核对清单。",
        "keywords": "长沙机票,海南航空长沙加密,冬春航季加班航班,长沙北京快线,秋假机票",
        "cat_label": "航司专题",
        "summary": "本轮累计新增11对往返、22个架次是阶段性加班口径，买长沙机票要按日期逐班核对。",
        "about_note": "本文为机票.CC「航司动态」栏目的航司专题，文中2026—2027冬春航季海南航空升级湖南地区航线网络、长沙—北京精品快线与长沙—海口自贸港快线保持高频并覆盖早中晚时段、长沙—伦敦洲际航线常态化执飞、开通长沙至昆明／兰州／南京／宁波／太原／乌鲁木齐／大连等往返航线且每日或隔日执飞、针对秋假客流分批加密西安／海口／三亚／宁波／浦东等航点、高峰周长沙出港新增8对往返航班16个架次、本轮累计新增11对往返航班22个架次等，整理自湖南日报2026-11-14《新增11对往返航班，海南航空加密长沙多条热门航线》（新浪网转载）。以上均为航季计划与阶段性加班投放口径，不等于每日固定新增班次，也不代表票价必然下降；班期、时刻、机型、票价、行李与退改规则均可能调整，请以承运航司官方渠道实时公示为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不报价、不比价、不承诺任何价格结果，不对任何航司或平台作负面断言。",
    },
    {
        "slug": "wrong-purchase-refund-cooling-off",
        "drafts": ["wrong-purchase-refund-cooling-off-2026-11-15.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-11-15",
        "review": STAMP["next_review_rule"],
        "scope": "攻略与规则",
        "title_fallback": "买错机票能不能免费退",
        "meta_title": "买错机票能不能免费退：退票冷静期与退改费率公示怎么核对-机票.CC",
        "head_desc_extra": "文中含退票费用三层原因表、免费退改窗口对照表、支付前公示核对表及六步处理流程。",
        "keywords": "买错机票,误购机票退票,退票冷静期,退改费率公示,机票退改规则",
        "cat_label": "购票技巧",
        "summary": "能否免费退取决于票种、时点与渠道，部分航司试点错购短时免费退，适用范围有限。",
        "about_note": "本文为机票.CC「出行攻略」栏目的购票技巧专题，涉及《公共航空运输旅客服务管理规定》关于以显著方式告知退票规则的要求、受访律师关于支付前主动展示与醒目提示的意见、受访法学专家关于退票费法律性质属违约金且应与实际损失挂钩的观点、中国航空运输协会牵头制定机票退改专项团体标准并计划强化支付前费率公示的进展，以及部分承运人试点购票后2小时内错购免费退票、对起飞前30天以上国内客票开放免费退改等做法，整理自央广网2026-11-13《啄木鸟消费观察》相关报道及凤凰网转载。文中对具体企业、个案与金额均作通用化处理，不点名断言任何航司或平台的负面事实；上述窗口为部分承运人的试点做法且常限定实际承运的国内运输，团体标准尚在制定，均不构成全行业统一规则，具体以承运航司官方渠道、出票页面公示及主管部门正式文本为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不报价、不比价、不承诺任何退款结果，不指导规避监管与退改规则。",
    },
    {
        "slug": "foshan-family-ticket-package",
        "drafts": ["foshan-family-ticket-package-2026-11-15.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-11-15",
        "review": STAMP["next_review_price"],
        "scope": "数据与活动",
        "title_fallback": "佛山机场家庭套票怎么买",
        "meta_title": "佛山机场家庭套票怎么买：人均价格区间、适用航线与同行退改要点-机票.CC",
        "head_desc_extra": "文中含三档组合人均区间表、八条适用条件核对表、同行退改对照表及六步核对清单。",
        "keywords": "佛山机场家庭套票,家庭套票机票,佛山机场机票,同行退改规则,人均票价区间",
        "cat_label": "惠民活动",
        "summary": "套票按同行人数打包定价，人均区间之外更要核对全单一起退改与适龄儿童要求。",
        "about_note": "本文为机票.CC「优惠活动」栏目的惠民活动专题，文中佛山机场新一轮家庭套票的销售期即日起至2026-11-27、承运日期2026-11-14至11-30、适用佛山往返福州／芜湖／温州／阜阳四条航线、单程与往返两种航程、一大一小单程518元往返1000元、两大一小与一大两小单程768元往返1380元、需2人及以上同行且同行须包含2岁（含）至12岁（不含）儿童、需早于承运日期三天购票、不含机建燃油费、计重制20KG行李、出票后只能同一订单内所有乘机人一起退票或变更且部分客票已使用后未使用旅客仅可退民航发展基金与燃油附加费、佛山机场票台销售等，整理自佛山机场发布、南海桂城微信公众号2026-11-13转载的推文，报道注明名额有限。以上均为发布时点的产品口径，人均区间由整单票款折算且不含税费，不代表长期稳定价格，也不构成对任何行程的价格承诺；适用条件、班次、票价与条款均可能调整，请以佛山机场官方渠道实时公示为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不报价、不比价、不制造紧迫感，不指导规避监管与退改规则，不对任何航司或平台作负面断言。",
    },
    {
        "slug": "shijiazhuang-danang-new-route",
        "drafts": ["shijiazhuang-danang-new-route-2026-11-16.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-11-16",
        "review": STAMP["next_review_rule"],
        "scope": "航线与动态",
        "title_fallback": "石家庄直飞岘港航线11月16日首航",
        "meta_title": "石家庄直飞岘港航线11月16日首航：石家庄机票新选择与东南亚凉季购票要点-机票.CC",
        "head_desc_extra": "文中含首航要点核对表、石家庄出港班次口径表、下单前六步核对清单与国际线额外核对要点。",
        "keywords": "石家庄直飞岘港,石家庄机票,石家庄岘港航线,东南亚凉季机票,石家庄国际航线",
        "cat_label": "国际航线",
        "summary": "石家庄直飞岘港11月16日首航，国际及地区航线将达17条，凉季购票按班期与含税总价核对。",
        "about_note": "本文为机票.CC「航线资讯」栏目的国际航线专题，文中石家庄—越南岘港航线2026-11-16首航、12月计划新开石家庄—芽庄、两条东南亚航线开通后石家庄机场国际及地区航线总量达17条、换季后石家庄出港主要干线班次（上海每日7班、重庆成都杭州昆明每日各5班、三亚海口广州每日各4班、深圳哈尔滨沈阳南京厦门西安大连每日各3班、兰州榆林天津每日各1班）、11月至次年2月为东南亚凉季等，整理自民航出行资讯平台纵横云尚2026-11-10发布的石家庄机场特惠报道。文中班期与时刻为计划口径且报道未列明具体班期，请以石家庄机场与承运航司官方公告实时查询为准；票价规律为公开数据报道中的概率性描述，不代表具体日期票价承诺。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不报价、不比价、不承诺任何价格结果，不指导规避监管与退改规则，不对任何航司或平台作负面断言。",
    },
    {
        "slug": "hainan-shenyang-sanya-widebody",
        "drafts": ["hainan-shenyang-sanya-widebody-2026-11-16.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-11-16",
        "review": STAMP["next_review_price"],
        "scope": "航司与规则",
        "title_fallback": "海南航空沈阳—三亚航线11月16日起投放宽体机",
        "meta_title": "海南航空沈阳—三亚航线11月16日起投放宽体机：避寒与冰雪双向客流买机票要点-机票.CC",
        "head_desc_extra": "文中含窄体与宽体乘机体验对照表、四类客群订票建议表、装箱与托运思路及六步核对清单。",
        "keywords": "沈阳到三亚机票,海南航空沈阳三亚宽体机,避寒旅居机票,冰雪游机票,双向黄金旅游航线",
        "cat_label": "航司专题",
        "summary": "沈阳—三亚航线11月16日起计划投放宽体机、每日1班往返，避寒与冰雪两端客群订票时机不同。",
        "about_note": "本文为机票.CC「航司动态」栏目的航司专题，文中海南航空沈阳—三亚航线自2026-11-16起计划投放宽体机执飞、计划每日执行1班往返、宽体机全舱座位配备个人专属娱乐系统、公务舱座椅支持180度平躺、双向客流指东北旅客南下避寒与海南旅客北上冰雪、具体时刻与机型以实时查询为准等，整理自中国旅游新闻网2026-11-12报道（记者王赵洵，新海航供图）。文中「计划投放」为报道原口径，机型可能临时调整；价格规律与订票时机为公开数据报道中的概率性描述，不代表具体日期票价承诺；票价、行李与退改规则均可能调整，请以承运航司官方渠道公示为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不报价、不比价、不承诺任何价格结果，不指导规避监管与退改规则，不对任何航司或平台作负面断言。",
    },
    {
        "slug": "chengdu-korla-karamay-promo-fares",
        "drafts": ["chengdu-korla-karamay-promo-fares-2026-11-16.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-11-16",
        "review": STAMP["next_review_price"],
        "scope": "数据与活动",
        "title_fallback": "成都—库尔勒—克拉玛依航线首航折扣票怎么买",
        "meta_title": "成都—库尔勒—克拉玛依航线首航：国航新航线折扣票怎么买更稳-机票.CC",
        "head_desc_extra": "文中含班期时刻表、推广期折扣票口径核对表、进疆方案比较与六步下单核对清单。",
        "keywords": "成都库尔勒克拉玛依航线,国航新航线折扣票,成都进疆机票,经停航班购票,首航促销价",
        "cat_label": "开航优惠",
        "summary": "成都—库尔勒—克拉玛依11月16日首航、每周一三五日执飞，推广期起价样本需按含税总价核对。",
        "about_note": "本文为机票.CC「优惠活动」栏目的开航优惠专题，文中成都—库尔勒—克拉玛依航线2026-11-16成功首航、国航空客A319执飞（头等舱8座经济舱120座）、班期每周一三五日、往返航班号CA4247/CA4248、去程成都13:10起飞17:10抵达库尔勒与库尔勒17:50起飞18:55抵达克拉玛依、返程克拉玛依19:40起飞20:40抵达库尔勒与库尔勒21:25起飞次日01:10抵达成都、首航客座率90%、推广期折扣库尔勒—克拉玛依航段最低190元起与成都—库尔勒航段最低680元起（均不含税、库存有限售完即止）、库尔勒往返成都由国航与南航共同运营每周18班等，整理自民航出行资讯平台纵横云尚2026-11-16报道。上述均为2026年冬春航季计划时刻与报道时点口径，实际执行可能因天气与调度临时调整；起价为特定时点样本，不代表长期稳定价格。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不报价、不比价、不承诺任何价格结果，不指导规避监管与退改规则，不对任何航司或平台作负面断言。",
    },
    {
        "slug": "online-flight-booking-safety-checklist",
        "drafts": ["online-flight-booking-safety-checklist-2026-11-16.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-11-16",
        "review": STAMP["next_review_rule"],
        "scope": "攻略与规则",
        "title_fallback": "网上订机票怎么防坑",
        "meta_title": "网上订机票怎么防坑：正规渠道核验五步与购票陷阱核对清单-机票.CC",
        "head_desc_extra": "文中含三类渠道对照表、三类陷阱识别对照表、出行信息安全清单与投诉报警路径。",
        "keywords": "网上订机票防坑,正规渠道订机票,机票票号验真,仿冒客服退改诈骗,超低价钓鱼网站",
        "cat_label": "购票技巧",
        "summary": "订机票先核渠道资质、再比含税总价、支付走平台内置通道、出票后验票号，五步缺一不可。",
        "about_note": "本文为机票.CC「出行攻略」栏目的购票技巧专题，涉及购票渠道判断要点（资质可查、客服电话与公司名称清晰可查、平台内置可溯源支付、支付后收到电子客票号并可在航司官网核验）、要求ATM转账或向个人账户汇款的订票渠道风险极高、400号码属企业便民服务号不能证明资质、同日期同航线正规渠道票价不会出现过大的差值、明显异常低价常伴随后续加价或套取信息风险、出行环节不连不明无线网络与不扫不明二维码及验证码不外泄、纠纷反映路径（平台与航司客服、12326民航服务质量监督、12315消费维权、涉嫌诈骗报警110）等，整理自民航出行资讯平台纵横云尚《民航知识：网上订机票注意事项》《民航温馨提示：网上订机票选择正规渠道是王道》两篇公开提示与中国民航网发布的机场运管委双十一反诈温馨提示。文中识别要点为通用安全建议，不针对任何具体企业或平台，具体规则以承运航司及购票渠道公示为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不报价、不比价、不承诺任何价格结果，不指导规避监管与退改规则，不对任何航司或平台作负面断言。",
    },
    {
        "slug": "wenzhou-hochiminh-night-flight",
        "drafts": ["wenzhou-hochiminh-night-flight-2026-11-18.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-11-18",
        "review": STAMP["next_review_rule"],
        "scope": "航线与动态",
        "title_fallback": "温州直飞胡志明市夜航开通",
        "meta_title": "温州直飞胡志明市夜航开通：机票怎么买更划算-机票.CC",
        "head_desc_extra": "文中含温沪两地出发对照表、国际夜航成本构成表、购票四步清单与出行FAQ。",
        "keywords": "温州到胡志明市机票,温州直飞胡志明,胡志明市机票,国际夜航,东南亚机票怎么买",
        "cat_label": "新开航线",
        "summary": "温州首条国际夜航正班航线开通，机票怎么买要看时刻、总价与行李三本账。",
        "about_note": "本文为机票.CC「航线资讯」栏目的新开航线专题，航线开通事实、执飞航司、班期时刻与通航城市数量整理自温州市人民政府网站2026年11月17日公开报道。文中价格仅为口径说明，不含具体报价，航班计划与票价以承运航司及官方渠道实时公示为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不报价、不比价、不承诺任何价格结果，不指导规避监管与退改规则，不对任何航司或平台作负面断言。",
    },
    {
        "slug": "sichuan-airlines-winter-290-routes",
        "drafts": ["sichuan-airlines-winter-290-routes-2026-11-18.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-11-18",
        "review": STAMP["next_review_rule"],
        "scope": "航季与动态",
        "title_fallback": "川航冬航季执行290余条航线",
        "meta_title": "川航冬航季执行290余条航线：洲际增至11条后机票怎么买-机票.CC",
        "head_desc_extra": "文中含航线结构表、预订提前量对照表、国际票四步核对清单与FAQ。",
        "keywords": "川航冬航季,四川航空航线,天府机场国际航线,洲际航线机票,国际机票提前多久买",
        "cat_label": "航季调整",
        "summary": "川航冬航季航线盘子落地，洲际线增至11条，买票要看懂班期与含税总价。",
        "about_note": "本文为机票.CC「航司动态」栏目的航季调整专题，航季时间、航线条数、洲际航线数量与方向等信息整理自四川省政府国有资产监督管理委员会网站2026年11月13日公开报道。文中提前量区间为公开经验整理，非价格承诺，航线、班次与票价以川航及官方渠道实时公示为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不报价、不比价、不承诺任何价格结果，不指导规避监管与退改规则，不对任何航司或平台作负面断言。",
    },
    {
        "slug": "group-flight-booking-split-orders",
        "drafts": ["group-flight-booking-split-orders-2026-11-18.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-11-18",
        "review": STAMP["next_review_rule"],
        "scope": "攻略与决策",
        "title_fallback": "多人出行机票怎么买",
        "meta_title": "多人出行机票怎么买：拆单还是合单的取舍清单-机票.CC",
        "head_desc_extra": "文中含拆单合单对照表、场景决策表、五步订票流程与FAQ。",
        "keywords": "多人出行机票,机票拆单还是合单,团体机票怎么买,家庭机票怎么订,一起买机票",
        "cat_label": "购票技巧",
        "summary": "拆单把风险分开，合单把行程绑在一起——多人买票取决于同行结构与行程变数。",
        "about_note": "本文为机票.CC「出行攻略」栏目的多人购票专题，拆单与合单差异、行李与退改核对思路为公开购票经验的通用整理，不针对任何具体航司或平台。票价、座位、行李、退改与优惠适用方式实时变动，请以承运航司及官方购票渠道公示为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不报价、不比价、不承诺任何价格结果，不指导规避监管与退改规则，不对任何航司或平台作负面断言。",
    },
    {
        "slug": "zhuhai-departure-fare-drop",
        "drafts": ["zhuhai-departure-fare-drop-2026-11-18.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-11-18",
        "review": STAMP["next_review_price"],
        "scope": "价格与活动",
        "title_fallback": "珠海出发机票价格回落",
        "meta_title": "珠海出发机票价格回落：冰雪与热门方向怎么买更稳-机票.CC",
        "head_desc_extra": "文中含价格样本区间表、冰雪与热门方向对照表、下单核对清单与FAQ。",
        "keywords": "珠海出发机票,珠海机票价格回落,冰雪游机票,错峰机票怎么买,冬春航季机票",
        "cat_label": "错峰出行",
        "summary": "珠海出发票价出现回落，低价是样本口径，看懂含税总价与退改才是真划算。",
        "about_note": "本文为机票.CC「优惠活动」栏目的错峰出行专题，票价回落方向、降幅居前目的地与票面参考区间整理自珠海发布2026年11月17日公开信息及相关媒体转述，均为票面参考样本并标注时间口径，实时浮动，不构成价格承诺，具体以官方渠道含税总价为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不报价、不比价、不承诺任何价格结果，不指导规避监管与退改规则，不对任何航司或平台作负面断言。",
    },
    {
        "slug": "wanzhou-zhuhai-qingdao-route",
        "drafts": ["wanzhou-zhuhai-qingdao-route-2026-11-19.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-11-19",
        "review": STAMP["next_review_rule"],
        "scope": "航线与通达",
        "title_fallback": "珠海—万州—青岛航线开通",
        "meta_title": "珠海—万州—青岛航线开通：万州机票新选择与串飞购票要点-机票.CC",
        "head_desc_extra": "文中含班期时刻表、冬航季航线对照表、下单核对清单与FAQ。",
        "keywords": "珠海万州青岛航线,万州机票,串飞航线怎么买,万州机场航线,经停航班购票",
        "cat_label": "新航线",
        "summary": "万州新增一条串飞航线，直飞青岛与珠海，班期和经停结构决定了该怎么买。",
        "about_note": "本文为机票.CC「航线资讯」栏目的新航线专题，航线开通时间、执飞机型、班期时刻、万州机场冬航季运行航线范围与票价回落方向等信息，整理自万州区融媒体中心微万州2026年11月17日发布的公开信息及相关平台转载。文中价格均为票面参考样本，不含税费，实时浮动，不构成价格承诺，具体以官方购票渠道含税总价为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不报价、不比价、不承诺任何价格结果，不指导规避监管与退改规则，不对任何航司或平台作负面断言。",
    },
    {
        "slug": "spring-airlines-yangzhou-taizhou-expansion",
        "drafts": ["spring-airlines-yangzhou-taizhou-expansion-2026-11-19.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-11-19",
        "review": STAMP["next_review_rule"],
        "scope": "航季调整",
        "title_fallback": "春秋航空扬州泰州冬春航季加码",
        "meta_title": "春秋航空扬州泰州冬春航季加码：新增4航点后扬州机票怎么买-机票.CC",
        "head_desc_extra": "文中含新增航点班期表、航点类型对照表、购票核对清单与FAQ。",
        "keywords": "春秋航空扬州泰州,扬州机票,扬州泰州机场新航线,春秋航空会员折扣,春秋航空行李额",
        "cat_label": "航季调整",
        "summary": "新增4航点、198班次、会员折上折与行李按公斤购买，扬州机票的比较维度变多了。",
        "about_note": "本文为机票.CC「航司动态」栏目的航季调整专题，扬州泰州机场冬春航季运力投入、新增航点与班期、航班量、会员购票权益与行李服务政策等信息，整理自中国新闻网、央广网2026年11月19日发布的公开报道。文中权益折扣与行李价格为公开渠道整理，具体规则、适用条件与实时票价以春秋航空官方渠道公示为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不报价、不比价、不承诺任何价格结果，不指导规避监管与退改规则，不对任何航司或平台作负面断言。",
    },
    {
        "slug": "cross-airline-through-checkin-guide",
        "drafts": ["cross-airline-through-checkin-guide-2026-11-19.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-11-19",
        "review": STAMP["next_review_rule"],
        "scope": "规则与攻略",
        "title_fallback": "拼票中转行李能不能直挂",
        "meta_title": "拼票中转行李能不能直挂：跨航司通程值机怎么用更省心-机票.CC",
        "head_desc_extra": "文中含三种中转方式对照表、机场服务升级一览表、六步确认清单与FAQ。",
        "keywords": "拼票中转,行李直挂,跨航司通程值机,中转机票怎么买,联程航班",
        "cat_label": "中转规则",
        "summary": "联程、跨航司通程与自拼票三种买法，差别在行李直挂和延误衔接保障。",
        "about_note": "本文为机票.CC「出行攻略」栏目的中转规则专题，上海浦东、重庆江北、乌鲁木齐、兰州中川、香港机场等地中转便利化举措，以及联程、跨航司通程值机与自拼票的差异，整理自中国民航报2026年11月16日刊发的公开报道及相关机场、航司公告。各服务覆盖范围、适用条件与开通状态动态调整，请以机场和航空公司官方渠道实时公示为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不报价、不比价、不承诺任何价格结果，不指导规避监管与退改规则，不对任何航司或平台作负面断言。",
    },
    {
        "slug": "hefei-offseason-low-fares",
        "drafts": ["hefei-offseason-low-fares-2026-11-19.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-11-19",
        "review": STAMP["next_review_price"],
        "scope": "价格与活动",
        "title_fallback": "合肥出发淡季机票200至300元档",
        "meta_title": "合肥出发淡季机票200至300元档：长线降幅超七成后怎么捡漏-机票.CC",
        "head_desc_extra": "文中含价格样本表、降幅对照表、下单核对清单与FAQ。",
        "keywords": "合肥出发机票,合肥特价机票,淡季机票,长线机票降幅,合肥新桥机场",
        "cat_label": "错峰出行",
        "summary": "200至300元档是票面样本，长线降幅好看，含税总价才是比较基准。",
        "about_note": "本文为机票.CC「优惠活动」栏目的错峰出行专题，合肥新桥机场秋假特价地图、价格区间样本、长线降幅、新增与加密航线、机场淡季特价活动等信息，整理自新安晚报安徽网大皖新闻2026年11月17日刊发的公开报道。文中价格均为平台实时查询的票面参考样本，不含税费，实时浮动，不构成价格承诺，具体以官方购票渠道含税总价为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流，文中不提供购票链接、不报价、不比价、不承诺任何价格结果，不指导规避监管与退改规则，不对任何航司或平台作负面断言。",
    },
    {
        "slug": "lijiang-singapore-route",
        "drafts": ["lijiang-singapore-route-2026-11-21.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-11-21",
        "review": STAMP["next_review_rule"],
        "scope": "动态与攻略",
        "title_fallback": "丽江直飞新加坡航线开通：滇西北出境机票怎么买与联运衔接要点",
        "meta_title": "丽江直飞新加坡航线开通：滇西北出境机票怎么买与联运衔接要点-机票.CC",
        "head_desc_extra": "文中含航线班期框架表、多地联运四步衔接、票价口径表、下单前核对清单与FAQ。",
        "keywords": "丽江直飞新加坡,丽江新加坡航线,丽江出境机票,首都航空新加坡,丽江联运机票",
        "cat_label": "航线动态",
        "summary": "新线开通把滇西北与东南亚连起来，联运衔接、票价口径与行李规则比起价更值得先看。",
        "about_note": "本文为机票.CC「航线资讯」栏目的新开航线专题，丽江直飞新加坡航线开通时间、执飞航司、多地联运覆盖城市、免签政策及票价口径等信息，整理自民航资源网2026年11月的公开报道。文中价格为票面参考样本，不含税费、实时浮动，不构成价格承诺；班期、行李与退改规则以官方购票渠道实时公示为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流。",
    },
    {
        "slug": "jinghu-cross-airline-endorsement",
        "drafts": ["jinghu-cross-airline-endorsement-2026-11-21.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-11-21",
        "review": STAMP["next_review_rule"],
        "scope": "规则与动态",
        "title_fallback": "京沪快线跨航司签转升级：全舱位自愿签转后机票怎么用更灵活",
        "meta_title": "京沪快线跨航司签转升级：全舱位自愿签转后机票怎么用更灵活-机票.CC",
        "head_desc_extra": "文中含签转与改签对照表、升级三处变化表、三类适用场景、核对清单与FAQ。",
        "keywords": "京沪快线,跨航司签转,全舱位自愿签转,虹桥首都机场,国航东航签转",
        "cat_label": "服务升级",
        "summary": "签转门槛从6折以上放宽到全舱位，常飞京沪线的人多了一条行程变动时的退路。",
        "about_note": "本文为机票.CC「航司动态」栏目的服务升级专题，京沪快线跨航司自愿签转升级的时间、范围、舱位门槛变化及办理条件等信息，整理自《中国民航报》、中国民航网2026年11月20日的公开报道。文中服务描述为公开渠道的定性信息，具体适用范围与规则以航司和机场官方公示为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流。",
    },
    {
        "slug": "price-trend-low-fare-calendar-guide",
        "drafts": ["price-trend-low-fare-calendar-guide-2026-11-21.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-11-21",
        "review": STAMP["next_review_price"],
        "scope": "规则与攻略",
        "title_fallback": "机票价格走势图与低价日历怎么用：读懂低价窗口的实操方法",
        "meta_title": "机票价格走势图与低价日历怎么用：读懂低价窗口的实操方法-机票.CC",
        "head_desc_extra": "文中含工具体系对照表、三步操作表、样本价格口径说明、出手判断框架与FAQ。",
        "keywords": "机票价格走势图,低价日历怎么用,机票低价窗口,机票什么时候买,特价机票识别",
        "cat_label": "购票技巧",
        "summary": "走势图看时机、低价日历看日期、航班列表看班次，三步把购票从碰运气变成看数据。",
        "about_note": "本文为机票.CC「出行攻略」栏目的购票技巧专题，所引用的低价数字均来自2026年11月中旬公开报道中的特定航线样本，仅为票面参考，不含税费、对应特定日期与舱位，实时浮动，不构成价格承诺。各平台功能命名与数据口径存在差异，请以实际页面与官方购票渠道为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流。",
    },
    {
        "slug": "hongkong-airlines-20th-anniversary",
        "drafts": ["hongkong-airlines-20th-anniversary-2026-11-21.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-11-21",
        "review": STAMP["next_review_price"],
        "scope": "价格与活动",
        "title_fallback": "香港航空20周年机票优惠怎么参加：八折折扣的适用范围与核对要点",
        "meta_title": "香港航空20周年机票优惠怎么参加：八折折扣的适用范围与核对要点-机票.CC",
        "head_desc_extra": "文中含折扣结构表、附加礼遇表、覆盖范围说明、四步核对清单与FAQ。",
        "keywords": "香港航空优惠,香港航空20周年,机票八折优惠,香港出发机票,周年庆机票折扣",
        "cat_label": "促销解读",
        "summary": "八折只打在票面上、税费另算，读懂适用范围与退改限制才知道折扣值不值。",
        "about_note": "本文为机票.CC「优惠活动」栏目的促销解读专题，香港航空20周年优惠的折扣力度、覆盖航点、适用日期及附加礼遇等信息，整理自大公文汇网2026年11月18日的公开报道。文中折扣仅适用于机票票价、不含税费，受指定子舱位与退改规则约束，具体以航司官方活动页实时公示为准，本站不对折扣结果作任何承诺。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流。",
    },
    {
        "slug": "nanchang-urumqi-kashgar-route",
        "drafts": ["nanchang-urumqi-kashgar-route-2026-11-22.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-11-22",
        "review": STAMP["next_review_rule"],
        "scope": "规则与动态",
        "title_fallback": "南昌到喀什机票怎么买：南航经停一机到底新航线开通后的购票要点",
        "meta_title": "南昌到喀什机票怎么买：南航经停新航线开通后的购票要点-机票.CC",
        "head_desc_extra": "文中含班期时刻表、经停与转机对照、含税总价成本表、下单核对清单与FAQ。",
        "keywords": "南昌到喀什机票,南昌乌鲁木齐喀什航线,南航新航线,经停航班怎么买,喀什机票",
        "cat_label": "新航线",
        "summary": "经停不换机省去一次换机麻烦，但落地跨零点、班期稀少要先看清。",
        "about_note": "本文为机票.CC「航线资讯」栏目的新航线专题，南航新增南昌经乌鲁木齐至喀什航线的时间、航班号、班期、参考时刻等信息整理自腾讯新闻、新浪财经2026年11月20日转引江西机场集团的公开报道。文中时刻与班期存在动态调整，票价均为票面参考框架、不含税费，请以南方航空官方渠道实时公示为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流。",
    },
    {
        "slug": "capital-airlines-24-new-routes",
        "drafts": ["capital-airlines-24-new-routes-2026-11-22.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-11-22",
        "review": STAMP["next_review_rule"],
        "scope": "规则与动态",
        "title_fallback": "首都航空新开航线怎么买：冬春航季24条新线与文旅权益核对要点",
        "meta_title": "首都航空新开航线怎么买：冬春航季24条新线与文旅权益核对-机票.CC",
        "head_desc_extra": "文中含新线与加密方向表、文旅权益核对顺序、四类产品对照表、下单清单与FAQ。",
        "keywords": "首都航空新开航线,首都航空冬春航季,24条新航线,文旅惠民礼包,首都航空机票怎么买",
        "cat_label": "航司布局",
        "summary": "24条新线加5条加密，比数量更值得看的是文旅权益怎么用、南北方向怎么挑。",
        "about_note": "本文为机票.CC「航司动态」栏目的航司布局专题，首都航空新开24条国内航线、加密5条热门航线及文旅惠民礼包等信息整理自京报网2026年11月20日的公开报道。航线与班期存在动态调整，文旅权益与配套产品由航司或地方商家提供并可能变更，请以官方渠道实时公示为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流。",
    },
    {
        "slug": "low-cost-vs-full-service-airline",
        "drafts": ["low-cost-vs-full-service-airline-2026-11-22.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-11-22",
        "review": STAMP["next_review_rule"],
        "scope": "规则与攻略",
        "title_fallback": "低成本航空和全服务航司怎么选：把行李选座退改算进总价的决策清单",
        "meta_title": "低成本航空和全服务航司怎么选：把行李选座退改算进总价-机票.CC",
        "head_desc_extra": "文中含总成本对照表、场景决策表、行李与选座退改要点、下单核对清单与FAQ。",
        "keywords": "低成本航空和全服务航司怎么选,廉航和传统航司区别,机票总成本,行李额度怎么算,特价票退改",
        "cat_label": "购票决策",
        "summary": "票面便宜不等于总成本便宜，把行李、选座、退改折算进去，排序常反过来。",
        "about_note": "本文为机票.CC「出行攻略」栏目的购票决策专题，涉及的票面、行李、选座、退改差异基于低成本与全服务两类航空公司的通用商业模式整理。文中对照表与清单均为通用框架，不代表对任何具体航司的描述与比较结论，具体额度与费率请以各承运人官方渠道和购票页实时公示为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流。",
    },
    {
        "slug": "tianjin-air-winter-special-fares",
        "drafts": ["tianjin-air-winter-special-fares-2026-11-22.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-11-22",
        "review": STAMP["next_review_price"],
        "scope": "价格与活动",
        "title_fallback": "天津航空冬春航季特惠机票怎么选：价格区间、适用航线与下单核对要点",
        "meta_title": "天津航空冬春航季特惠机票怎么选：价格区间与下单核对要点-机票.CC",
        "head_desc_extra": "文中含四条主线价格区间表、避寒冰雪决策表、价格口径三步读法、下单清单与FAQ。",
        "keywords": "天津航空冬春航季特惠机票,天津航空特惠票,冬春航季特价机票,避寒机票,独飞航线机票",
        "cat_label": "促销解读",
        "summary": "票面区间300至900元档、不含税，先看清适用日期与航线结构再决定。",
        "about_note": "本文为机票.CC「优惠活动」栏目的促销解读专题，天津航空冬春航季特惠机票的覆盖方向、适用日期、票面区间样本等信息整理自中国航空旅游网2026年11月的公开报道。文中所有价格均为不含税费的票面起价区间样本，对应特定日期与舱位、实时浮动，不构成价格承诺，请以天津航空官方渠道实时公示为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流。",
    },
    {
        "slug": "zaozhuang-yun-airport-first-flight",
        "drafts": ["zaozhuang-yun-airport-first-flight-2026-11-23.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-11-23",
        "review": STAMP["next_review_rule"],
        "scope": "规则与动态",
        "title_fallback": "枣庄翼云机场首航机票怎么买：12月6日深圳经停航线开通后的购票要点",
        "meta_title": "枣庄翼云机场首航机票怎么买：深圳经停航线开通后的购票要点-机票.CC",
        "head_desc_extra": "文中含首批航线结构表、经停与转机对照、价格构成表、新机场乘机提醒、下单清单与FAQ。",
        "keywords": "枣庄翼云机场首航,枣庄机票怎么买,枣庄深圳航线,新机场机票,支线机场购票",
        "cat_label": "新航线",
        "summary": "新机场首航航班时刻与班期都有别于成熟航线，买票前先把经停结构和含税总价看清。",
        "about_note": "本文为机票.CC「航线资讯」栏目的新航线专题，枣庄翼云机场首航日期、首批航线、班期与执飞方等信息整理自闪电新闻2026年11月21日报道、滕州市人民政府网2026年11月10日发布的航线方案等公开报道。文中时刻与班期存在动态调整，价格构成为通用框架、不构成价格承诺，请以机场和航司官方渠道实时公示为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流。",
    },
    {
        "slug": "changan-xian-altay-resume",
        "drafts": ["changan-xian-altay-resume-2026-11-23.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-11-23",
        "review": STAMP["next_review_rule"],
        "scope": "规则与动态",
        "title_fallback": "西安到阿勒泰机票怎么买：长安航空11月22日恢复直飞后的购票要点",
        "meta_title": "西安到阿勒泰机票怎么买：长安航空恢复直飞后的购票要点-机票.CC",
        "head_desc_extra": "文中含直飞与中转对照表、时刻用法、冰雪季购票三要点、北方航线优先级表、下单清单与FAQ。",
        "keywords": "西安到阿勒泰机票,长安航空西安阿勒泰,西安飞阿勒泰直飞,阿勒泰滑雪机票,冰雪季机票",
        "cat_label": "航司布局",
        "summary": "直飞恢复省去中转衔接，但每日一班的密度意味着时刻不合意时没有备选班次。",
        "about_note": "本文为机票.CC「航司动态」栏目的航司布局专题，长安航空恢复西安—阿勒泰直飞的日期、班期与时刻信息整理自新浪财经2026年11月22日、西安新闻网2026年11月21日的公开报道，均转引自航司公开的航班计划。文中时刻属于计划安排、实际执行可能调整，价格与行李规则为通用框架、不构成价格承诺，请以长安航空及购票渠道官方实时公示为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流。",
    },
    {
        "slug": "change-vs-rebook-guide",
        "drafts": ["change-vs-rebook-guide-2026-11-23.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-11-23",
        "review": STAMP["next_review_rule"],
        "scope": "规则与攻略",
        "title_fallback": "改签还是退票重买：行程变了怎么选更划算的决策清单",
        "meta_title": "改签还是退票重买：行程变了怎么选更划算的决策清单-机票.CC",
        "head_desc_extra": "文中含三种情形对照表、两种方式成本表、场景决策表、下单前准备与FAQ。",
        "keywords": "改签还是退票重买,机票改签划算吗,退票重买,机票退改规则,行程变动怎么办",
        "cat_label": "退改决策",
        "summary": "改签订差价、退票重买看新票价，结论取决于票价、费率、余票和时间四个变量。",
        "about_note": "本文为机票.CC「出行攻略」栏目的退改决策专题，涉及的退改讨论参考了2026年11月21日至23日公开媒体关于机票退改费的报道与评论，以及《公共航空运输旅客服务管理规定》确立的自愿与非自愿变更基本框架。文中费率、流程与试点信息均为通用表述，不构成价格承诺；部分航司的错购试点与免费改期政策适用范围有限、持续调整，请以承运人官方渠道和现行规定为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流；不指导规避监管与退改规则。",
    },
    {
        "slug": "qingdao-ningbo-ticket-stub-perks",
        "drafts": ["qingdao-ningbo-ticket-stub-perks-2026-11-23.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-11-23",
        "review": STAMP["next_review_price"],
        "scope": "价格与活动",
        "title_fallback": "机票票根权益怎么用：青岛宁波双向福利与中转住宿的核对要点",
        "meta_title": "机票票根权益怎么用：青岛宁波双向福利与中转住宿核对要点-机票.CC",
        "head_desc_extra": "文中含权益类型表、中转权益核对、三类旅客用法表、判断原则表、四步流程与FAQ。",
        "keywords": "机票票根权益,青岛宁波票根经济,登机牌优惠,中转免费住宿,机票附加权益",
        "cat_label": "权益解读",
        "summary": "票根权益是落地后的附加价值，先比票价再看权益，别为凑福利反而买更贵的票。",
        "about_note": "本文为机票.CC「优惠活动」栏目的权益解读专题，青岛与宁波票根经济、登机牌兑换、隔夜国际中转住宿等权益信息整理自青岛日报社观海新闻2026年11月22日的公开报道。文中航班架次为报道时口径，权益内容、覆盖范围与规则以机场及活动主办方官方实时公示为准，不构成任何权益承诺。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流；文中不含任何导流或下单链接。",
    },
    {
        "slug": "changsha-linzhi-direct-route",
        "drafts": ["changsha-linzhi-direct-route-2026-11-24.md"],
        "column": "routes.html",
        "column_name": "航线资讯",
        "date": "2026-11-24",
        "review": STAMP["next_review_rule"],
        "scope": "规则与动态",
        "title_fallback": "长沙直飞林芝机票怎么买：湖南首条雪域航线开通后的购票要点",
        "meta_title": "长沙直飞林芝机票怎么买：雪域航线开通后的购票要点-机票.CC",
        "head_desc_extra": "文中含时刻班期、直飞中转对照、冬游免票期窗口、高原适应、行李清单、在湘航线与下单四步及FAQ。",
        "keywords": "长沙直飞林芝机票,长沙到林芝航班,湖南首条直飞林芝,林芝机票怎么买,进藏机票高原适应",
        "cat_label": "新航线",
        "summary": "新航线一周只有两班、落地海拔相对温和，买票前先把班期、含税总价和高原适应一起想清楚。",
        "about_note": "本文为机票.CC「航线资讯」栏目的新航线专题，长沙—林芝航线时刻、班期与南航在湘航线布局等信息整理自长沙晚报掌上长沙2026年11月23日、三湘都市报2026年11月23日及长沙市天心区人民政府网2026年11月24日转载的报道；高原适应与冬游政策背景参考2026年11月公开的进藏交通报道。文中时刻与班期属计划口径、可能调整，价格区间为样本、不构成价格承诺，请以航司与机场官方渠道实时公示为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流。",
    },
    {
        "slug": "xinjiang-winter-airlines",
        "drafts": ["xinjiang-winter-airlines-2026-11-24.md"],
        "column": "airlines.html",
        "column_name": "航司动态",
        "date": "2026-11-24",
        "review": STAMP["next_review_rule"],
        "scope": "规则与动态",
        "title_fallback": "冬季飞新疆机票怎么买：多家航司加密航线后的航班核对要点",
        "meta_title": "冬季飞新疆机票怎么买：多家航司加密航线后的核对要点-机票.CC",
        "head_desc_extra": "文中含运力版图对照、客流方向、经停时刻读法、落地接驳、高原缓冲、下单四步及FAQ。",
        "keywords": "冬季飞新疆机票,新疆冬春航季航线,南航新疆107条航线,乌鲁木齐机票,阿勒泰滑雪机票",
        "cat_label": "航司布局",
        "summary": "多家航司同步加密新疆运力，选择变多，但班期疏密、经停结构和落地接驳决定了怎么买更稳。",
        "about_note": "本文为机票.CC「航司动态」栏目的航司布局专题，南航在新疆执行107条航线、乌鲁木齐航空42条、天津航空36条等信息整理自中新网新疆2026年11月24日《新疆冬季旅游出行全指南》，客流与接驳背景参考央视财经2026年11月24日的新雪季报道。文中航线数量、班次与时刻均为计划口径、可能调整，价格为区间样本、不构成价格承诺，请以航司与机场官方渠道实时公示为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流。",
    },
    {
        "slug": "airport-transfer-total-cost-guide",
        "drafts": ["airport-transfer-total-cost-guide-2026-11-24.md"],
        "column": "guides.html",
        "column_name": "出行攻略",
        "date": "2026-11-24",
        "review": STAMP["next_review_rule"],
        "scope": "规则与攻略",
        "title_fallback": "买机票怎么把机场接驳算进总价：别只看票面省钱的决策清单",
        "meta_title": "买机票怎么把机场接驳算进总价：别只看票面省钱的清单-机票.CC",
        "head_desc_extra": "文中含接驳成本表、多机场对照、雪季接驳要点、空铁联运、真实总价三步与下单核对及FAQ。",
        "keywords": "机票接驳成本,机场到市区怎么走,多机场怎么选,空铁联运怎么买,机票真实总价",
        "cat_label": "总价决策",
        "summary": "两张票相差一两百元，接驳远近可能让总账反过来，把票面、两段路和风险成本一起算。",
        "about_note": "本文为机票.CC「出行攻略」栏目的总价决策专题，机场到雪场接驳、支线机场配套等信息整理自中新网新疆2026年11月24日《新疆冬季旅游出行全指南》与央视财经2026年11月24日的新雪季报道，空铁联运与行李规则参考公开报道与站内既有专题。文中班次与费用均为区间样本、随日期调整，不构成价格或服务承诺，请以航司、机场及官方渠道实时公示为准。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流；文中不含导流或下单链接。",
    },
    {
        "slug": "guangzhou-flight-perks-guide",
        "drafts": ["guangzhou-flight-perks-guide-2026-11-24.md"],
        "column": "deals.html",
        "column_name": "优惠活动",
        "date": "2026-11-24",
        "review": STAMP["next_review_price"],
        "scope": "价格与活动",
        "title_fallback": "飞广州机票权益怎么用：南航五重出行礼遇的规则核对要点",
        "meta_title": "飞广州机票权益怎么用：五重出行礼遇规则核对要点-机票.CC",
        "head_desc_extra": "文中含五重礼遇结构表、飞行挑战步骤、长者权益、打包产品对照、观演专享、下单四步及FAQ。",
        "keywords": "飞广州机票权益,南航飞广州礼遇,飞行挑战里程,长者避寒行李额,机票加酒店套餐",
        "cat_label": "权益解读",
        "summary": "多数礼遇要先报名或领券再买票，先看清资格与顺序，再算权益是否真的用得上。",
        "about_note": "本文为机票.CC「优惠活动」栏目的权益解读专题，南航飞广州礼遇活动的飞行挑战、长者权益、机票加地面打包产品与观演专享等信息整理自民航资源网2026年11月公开报道。各项内容、额度、时间与适用条件均以主办方官方活动页面实时公示为准，本文不构成权益或价格承诺。本站为中立资讯媒体，不销售机票、不代收票款、不参与任何交易环节、不为票务机构导流；文中不含任何导流或下单链接。",
    },
]


def articles_of(column_file: str):
    """取某栏目下已登记的文章，按日期倒序（最新的排前面）。"""
    return sorted([a for a in ARTICLES if a["column"] == column_file],
                  key=lambda a: a["date"], reverse=True)


def column_articles_section(column_file: str, head_title: str, head_desc: str):
    """栏目页的「本栏目专题」文章列表，与 price 页的专题区块使用同一套标记与样式。"""
    arts = articles_of(column_file)
    if not arts:
        return ""
    items = "\n".join(f"""        <li class="list-item">
          <span class="list-num">{i+1}</span>
          <div class="list-main">
            <h4><a href="{article_url(a['slug'])}">{e(a.get('resolved_title') or a['slug'])}</a></h4>
            <p>{e(a['summary'])}</p>
          </div>
          <div class="list-side"><span class="badge badge-gray">{e(a['cat_label'])}</span><br>{a['date']}</div>
        </li>""" for i, a in enumerate(arts))
    return f"""
    <section class="section">
      <div class="section-head">
        <div>
          <h2><span class="bar"></span>{e(head_title)}</h2>
          <p>{e(head_desc)}</p>
        </div>
      </div>
      <ul class="list">
{items}
      </ul>
    </section>
"""


def article_url(slug: str) -> str:
    return f"{slug}.html"


FAQ = [
    ("机票.CC 是购票平台吗？可以直接在这里买票吗？",
     "不是。机票.CC 是机票资讯与攻略类内容站点，我们不直接出票，也不参与交易。站内提供的价格信息用于帮助你了解行情与判断预订时机，实际购票请前往航空公司官方渠道或正规票务平台。"),
    ("站内的机票价格是实时的吗？",
     "航线、班次、规则与价格类信息均来自公开渠道整理，并非实时报价。机票价格受舱位、日期、余票与促销影响波动频繁，请在购票渠道以实际查询结果为准。页面上会标注每份内容的更新日期与来源。"),
    ("怎样订阅机票.CC 的内容更新？",
     "在页脚的「订阅与联系」栏，或在首页订阅横幅填写邮箱即可；也可以直接向站点智能体邮箱发一封邮件。订阅后每周最多 2 封，内容为机票资讯与航线资讯；不发广告、不转卖邮箱，回信写「退订」即可停止。详见关于我们页的隐私与退订说明。"),
    ("网站会推荐具体的购票渠道吗？",
     "我们提供的是判断方法与信息对比，不针对具体票务机构做导流推荐。若内容中出现外部参考链接，均会注明来源，便于你自行核验。"),
    ("为什么有的内容没有给出精确数字？",
     "机票价格与航班时刻变动频繁，无法长期稳定的数据我们不做精确断言，只提供区间与判断方法，避免误导。"),
]


# ----------------------------------------------------------------------
# 工具函数
# ----------------------------------------------------------------------
def e(text: str) -> str:
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def head(title, desc, active, canonical, jsonld):
    nav_js = "\n".join(
        f'      <li><a href="{f}"{" class=\"is-active\"" if f == active else ""}>{e(n)}</a></li>'
        for f, n in NAV
    )
    ld = "\n".join(
        '  <script type="application/ld+json">' + json.dumps(s, ensure_ascii=False) + "</script>"
        for s in jsonld
    )
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}">
  <meta name="keywords" content="机票,机票价格,机票资讯,航线资讯,出行攻略,航司动态,优惠活动,机票.CC">
  <meta name="author" content="{SITE['name']}">
  <meta name="robots" content="index,follow,max-image-preview:large">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{SITE['name']}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:url" content="{canonical}">
  <meta name="theme-color" content="#0b63c5">
  <link rel="stylesheet" href="assets/css/style.css">
{ld}
</head>
<body>
"""


def promo_strip():
    """全站顶部推广条（显式标注「广告」）"""
    return f"""<div class="promo-strip" role="complementary" aria-label="广告推广">
  <div class="container promo-strip-inner">
    <a class="promo-strip-link" href="{PROMO_URL}" {PROMO_REL}>
      <span class="promo-badge">广告</span>
      <span class="promo-label">同程旅行机票查询<span class="promo-tail"> · 实时航班与票价查询</span></span>
      <span class="promo-go">立即前往 →</span>
    </a>
  </div>
</div>
"""


def promo_float():
    """全站右下角悬浮推广入口（显式标注「广告」）"""
    return f"""<a class="promo-float" href="{PROMO_URL}" {PROMO_REL} aria-label="广告：同程旅行机票查询">
  <span class="promo-badge">广告</span><span><span class="promo-float-brand">同程旅行</span>查机票 →</span>
</a>
"""


def header(active):
    links = "\n".join(
        f'        <li><a href="{f}"{" class=\"is-active\"" if f == active else ""}>{e(n)}</a></li>'
        for f, n in NAV
    )
    return f"""{promo_strip()}<header class="site-header">
  <div class="container header-inner">
    <a class="brand" href="index.html" aria-label="{SITE['name']} 首页">
      <span class="brand-mark" aria-hidden="true">机</span>
      <span class="brand-text">
        <span class="brand-name">机票<span class="tld">.CC</span></span>
        <span class="brand-sub">FLIGHT INFO</span>
      </span>
    </a>
    <button class="nav-toggle" id="navToggle" aria-label="展开导航" aria-expanded="false">☰</button>
    <nav class="nav" id="siteNav" aria-label="主导航">
      <ul>
{links}
      </ul>
    </nav>
    <div class="header-actions">
      <a class="btn btn-accent btn-sm" href="{MAILTO_SUB}">{CTA_SUB}</a>
    </div>
  </div>
</header>
{promo_float()}"""


def subscribe_band():
    return f"""<section class="section" id="subscribe">
  <div class="container">
    <div class="subscribe-band">
      <div>
        <h2>航线资讯与出行提醒，我们替你盯着</h2>
        <p><b>每周最多 2 封</b>：新增与复航航线、航司规则变更、出行攻略要点。不发广告、不转卖邮箱，回信写「退订」即可停止。</p>
        <p class="sub-note">订阅后你会收到什么：一条本周值得关注的航线 + 一份出行决策提醒。我们不卖票、不导流，只做信息。</p>
      </div>
      <div>
        <form class="sub-form" id="subForm" novalidate>
          <label class="sr-only" for="subEmail">订阅邮箱</label>
          <input type="email" id="subEmail" name="email" placeholder="你的邮箱地址" required>
          <button class="btn btn-accent" type="submit">订阅机票资讯</button>
        </form>
        <div class="sub-msg" id="subMsg" role="status"></div>
        <p class="sub-note">我们会唤起你的邮件客户端，发送到站点智能体邮箱 {SITE['agent_email']}。
          查看<a href="about.html#privacy" style="color:#dff0ff;text-decoration:underline;">隐私与退订说明</a>。</p>
      </div>
    </div>
  </div>
</section>
"""


def footer():
    col_links = "\n".join(
        f'          <li><a href="{c["file"]}">{e(c["name"])}</a></li>' for c in COLUMNS
    )
    return f"""<footer class="site-footer">
  <div class="container">
    <div class="footer-top">
      <div class="footer-brand">
        <span class="brand-name">机票<span class="tld">.CC</span></span>
        <span class="brand-sub">FLIGHT INFO</span>
        <p>{e(SITE['desc'])}</p>
      </div>

      <div class="footer-col">
        <h4>内容栏目</h4>
        <ul>
{col_links}
        </ul>
      </div>

      <div class="footer-col">
        <h4>关于与规范</h4>
        <ul>
          <li><a href="about.html">关于我们</a></li>
          <li><a href="about.html#standards">内容与数据规范</a></li>
          <li><a href="about.html#disclaimer">免责声明</a></li>
          <li><a href="about.html#faq">常见问题</a></li>
        </ul>
      </div>

      <div class="footer-col">
        <h4>用户服务</h4>
        <ul>
          <li><a href="{MAILTO_SUB}">邮件订阅</a></li>
          <li><a href="price.html">航空公司导航</a></li>
          <li><a href="guides.html">出行攻略索引</a></li>
          <li><a href="about.html#contact">内容纠错与投稿</a></li>
        </ul>
      </div>

      <div class="footer-col">
        <div class="agent-mail-card">
          <h4><span class="ai-dot" aria-hidden="true"></span>订阅与联系</h4>
          <p>站点智能体邮箱，接受订阅申请、内容纠错与合作咨询，通常 1 个工作日内回复。</p>
          <a class="mail-addr" href="{MAILTO}" title="点击发送邮件">{SITE['agent_email']}</a>
          <div class="mail-actions">
            <a class="btn btn-ghost btn-sm" href="{MAILTO_SUB}">✉ 订阅机票资讯</a>
            <button class="btn btn-ghost btn-sm" type="button" id="copyMail" data-mail="{SITE['agent_email']}">⧉ 复制邮箱</button>
          </div>
        </div>
      </div>
    </div>

    <p class="footer-disclaimer">
      免责声明：本站为机票信息聚合与资讯平台，<b>不提供机票销售、出票及任何交易服务</b>。站内价格、活动、规则等信息均来源于公开渠道，仅供参考；
      机票价格实时变动，实际价格与规则请以航空公司/官方售票渠道实时公示为准。本站不对因使用本站信息产生的决策结果承担责任。
      站内演示用示例数据已明确标注。如含导流或合作链接，将显式标注「广告 / 合作」。
    </p>

    <div class="footer-bottom">
      <span>© 2026 {SITE['name']} · {SITE['domain_cn']}（{SITE['punycode']}）</span>
      <span>
        <a href="about.html">关于我们</a> ·
        <a href="about.html#standards">内容规范</a> ·
        <a href="about.html#disclaimer">免责声明</a> ·
        <a href="{MAILTO}">{SITE['agent_email']}</a>
      </span>
      <span>{SITE['icp']}</span>
    </div>
  </div>
</footer>
<script src="assets/js/data.js"></script>
<script src="assets/js/main.js"></script>
</body>
</html>
"""


def breadcrumb(items, canonical):
    """items: [(name, url)] 最后一项为当前页"""
    parts = []
    for i, (name, url) in enumerate(items):
        if i == len(items) - 1:
            parts.append(f'<span aria-current="page">{e(name)}</span>')
        else:
            parts.append(f'<a href="{url}">{e(name)}</a>')
    return (
        '  <nav class="breadcrumb" aria-label="面包屑">'
        + '<span class="sep">/</span>'.join(parts)
        + "</nav>\n"
    )


def page_hero(items, h1, lead, next_review=None, scope=None):
    bc = breadcrumb(items, "")
    return f"""<section class="page-hero">
  <div class="container">
{bc}    <h1>{e(h1)}</h1>
    <p class="lead">{e(lead)}</p>
  </div>
</section>
"""


def stamp(next_review, scope="数据"):
    """E-E-A-T：页面级更新戳（最后更新 + 下次复核）"""
    return f"""    <div class="stamp">
      <span>🕘 最后更新：<b>{STAMP['updated']}</b></span>
      <span>🔁 下次复核：<b>{next_review}</b>（{scope}类内容按周期复核，过期内容将更新或归档）</span>
    </div>
"""


def source_note(extra="", next_review=None):
    nr = next_review or STAMP["next_review_price"]
    return f"""    <div class="source-note">
      <b>信息来源与口径：</b>本页航线、班次、规则与活动信息整理自航司官方渠道及媒体公开报道，并标注更新时间；
      具体航班、价格与规则以各航司及官方售票渠道实时公示为准。
      本站不销售机票、不代收票款、不参与任何交易。本页最后更新 {STAMP['updated']}，下次复核 {nr}。{extra}
    </div>
"""


def write(path: Path, content: str):
    path.write_text(content, encoding="utf-8")
    print("generated:", path.name)


# ----------------------------------------------------------------------
# 首页
# ----------------------------------------------------------------------
def build_index():
    ld = [
        {"@context": "https://schema.org", "@type": "WebSite", "name": SITE["name"],
         "url": BASE_URL + "/", "inLanguage": "zh-CN",
         "description": SITE["desc"],
         "potentialAction": {"@type": "SearchAction",
                             "target": BASE_URL + "/index.html?q={search_term_string}",
                             "query-input": "required name=search_term_string"}},
        {"@context": "https://schema.org", "@type": "Organization", "name": SITE["name"],
         "url": BASE_URL + "/", "email": SITE["agent_email"],
         "description": "机票资讯类内容站点，提供航空公司导航、航线资讯、出行攻略、航司动态与优惠活动信息。"},
    ]
    title = "机票.CC｜不卖票的机票信息站·价格规律与出行攻略"
    desc = "机票.CC 是中立机票信息平台：查机票价格规律、看航线资讯、学乘机攻略、盯航司与优惠动态。本站不卖票，只帮你做对出行决定。"

    col_cards = "\n".join(f"""        <a class="col-card" href="{c['file']}">
          <span class="col-ico" aria-hidden="true">{c['ico']}</span>
          <h3>{e(c['name'])}</h3>
          <p>{e(c['desc'])}</p>
          <span class="col-meta">{e(c['freq'])} →</span>
        </a>""" for c in COLUMNS)

    route_cards = "\n".join(f"""        <article class="card">
          <div class="card-cover" aria-hidden="true">🗺️</div>
          <div class="card-body">
            <span class="badge badge-brand">{e(r[2])}</span>
            <h3><a href="routes.html">{e(r[1])}</a></h3>
            <p>{e(r[6][:64])}…</p>
            <div class="card-foot"><span>{r[3]}</span><span>约 {r[4]} 分钟</span></div>
          </div>
        </article>""" for r in ROUTES if r[5])

    guide_items = "\n".join(f"""        <li class="list-item">
          <span class="list-num">{i+1}</span>
          <div class="list-main">
            <h4><a href="guides.html">{e(g[1])}</a></h4>
            <p>{e(g[6])}</p>
          </div>
          <div class="list-side"><span class="badge badge-gray">{e(g[2])}</span><br>{g[3]}</div>
        </li>""" for i, g in enumerate(GUIDES[:5]))

    tl_items = "\n".join(f"""        <div class="tl-item">
          <div class="tl-date">{a[0]} · {e(a[1])} · <span class="badge badge-brand">{e(a[3])}</span></div>
          <h4>{e(a[2])}</h4>
          <p>{e(a[4])}</p>
        </div>""" for a in AIRLINES[:4])

    deal_cards = "\n".join(f"""        <article class="card">
          <div class="card-body">
            <span class="badge badge-accent">{e(d[3])}</span>
            <h3><a href="deals.html">{e(d[1])}</a></h3>
            <p>{e(d[6])}</p>
            <div class="card-foot"><span>{e(d[2])}</span><span>截止：{e(d[4])}</span></div>
          </div>
        </article>""" for d in DEALS[:3])

    faq_html = "\n".join(f"""      <div class="faq-item">
        <button class="faq-q" type="button" aria-expanded="false">{e(q)}<span class="ico">+</span></button>
        <div class="faq-a">{e(a)}</div>
      </div>""" for q, a in FAQ[:3])

    tags = "".join(f'<a class="tag" href="{c["file"]}">#{e(c["short"])}</a>' for c in COLUMNS)

    body = header("index.html") + f"""
<main>
  <section class="hero">
    <div class="container hero-grid">
      <div>
        <h1>不卖票的机票信息站，<span class="hl">只帮你做对出行决定</span></h1>
        <p class="hero-lead">
          机票.CC 是机票资讯与信息聚合站点：汇总航空公司官网导航、解读航线资讯、拆解出行攻略、汇总航司动态与优惠活动。
          我们不提供购票与交易，只把「机票什么时候买、怎么买才不亏」用可核对的数据和中立的态度讲清楚。
        </p>
        <div class="hero-tags">
          <span class="tag tag-solid">✈ 中立信息站 · 不卖票 · 不导流</span>
          <span class="tag">📅 数据更新：{SITE['updated']}</span>
          <span class="tag">✉ {SITE['agent_email']}</span>
        </div>
        <div class="hero-tags">{tags}</div>
        <a class="promo-hero" href="{PROMO_URL}" {PROMO_REL}>
          <span class="promo-hero-text">
            <span class="promo-hero-title"><span class="promo-badge">广告</span>同程旅行 · 机票查询与预订</span>
            <span class="promo-hero-desc">实时航班与票价查询，前往同程旅行平台一键直达</span>
          </span>
          <span class="promo-hero-btn">立即查询 →</span>
        </a>
      </div>
      <div class="search-card">
        <h3>站内搜索</h3>
        <p class="hint">输入航线、城市或关键词，快速定位相关内容</p>
        <form class="search-box" id="searchForm" role="search" onsubmit="return false;">
          <label class="sr-only" for="searchInput">站内搜索</label>
          <input type="search" id="searchInput" placeholder="例如：上海 北京 / 中转 / 行李" autocomplete="off">
          <button class="btn btn-primary" type="submit">搜索</button>
        </form>
        <div class="search-results" id="searchResults">
          <p class="search-empty">试试搜索「北京」「行李」「会员日」等关键词。</p>
        </div>
      </div>
    </div>
  </section>

  <section class="section">
    <div class="container">
      <div class="section-head">
        <div>
          <h2><span class="bar"></span>网站五大内容板块</h2>
          <p>围绕「价格—航线—攻略—航司—优惠」五个维度组织内容，覆盖出行决策全链路</p>
        </div>
      </div>
      <div class="col-grid">
{col_cards}
      </div>
    </div>
  </section>

{subscribe_band()}

  <section class="section">
    <div class="container">
      <div class="section-head">
        <div>
          <h2><span class="bar"></span>热门航线资讯</h2>
          <p>班次结构、运力变化与价格节奏的航线级解读</p>
        </div>
        <a class="more-link" href="routes.html">进入航线资讯 →</a>
      </div>
      <div class="grid-3">
{route_cards}
      </div>
    </div>
  </section>

  <section class="section">
    <div class="container">
      <div class="section-head">
        <div>
          <h2><span class="bar"></span>出行攻略</h2>
          <p>购票时机、退改签、中转联程与行李规则的实操方法</p>
        </div>
        <a class="more-link" href="guides.html">全部攻略 →</a>
      </div>
      <ul class="list">
{guide_items}
      </ul>
    </div>
  </section>

  <section class="section">
    <div class="container">
      <div class="layout-split">
        <div>
          <div class="section-head">
            <div>
              <h2><span class="bar"></span>航司动态</h2>
              <p>航季调整、规则变更与会员计划的集中梳理</p>
            </div>
            <a class="more-link" href="airlines.html">更多动态 →</a>
          </div>
          <div class="timeline">
{tl_items}
          </div>
        </div>
        <aside>
          <div class="side-box">
            <h3><span class="bar"></span>优惠活动</h3>
            <ul class="side-list">
{''.join(f'<li><a href="deals.html">{e(d[1])}</a></li>' for d in DEALS[:5])}
            </ul>
          </div>
          <div class="side-box">
            <h3><span class="bar"></span>订阅与联系</h3>
            <p class="muted" style="margin-bottom:10px;">订阅机票资讯，或向我们反馈内容问题。</p>
            <a class="btn btn-primary btn-block btn-sm" href="{MAILTO_SUB}">✉ 订阅机票资讯</a>
            <p class="muted" style="margin:10px 0 0;font-size:12.5px;word-break:break-all;">{SITE['agent_email']}</p>
          </div>
        </aside>
      </div>
    </div>
  </section>

  <section class="section">
    <div class="container">
      <div class="section-head">
        <div>
          <h2><span class="bar"></span>优惠活动</h2>
          <p>促销节点的规则解读与价值判断</p>
        </div>
        <a class="more-link" href="deals.html">全部活动 →</a>
      </div>
      <div class="grid-3">
{deal_cards}
      </div>
    </div>
  </section>

  <section class="section">
    <div class="container">
      <div class="section-head">
        <div>
          <h2><span class="bar"></span>常见问题</h2>
          <p>关于本站定位、数据与订阅方式</p>
        </div>
        <a class="more-link" href="about.html#faq">全部问题 →</a>
      </div>
{faq_html}
    </div>
  </section>
</main>
{footer()}"""
    write(ROOT / "index.html", head(title, desc, "index.html", BASE_URL + "/", ld) + body)


# ----------------------------------------------------------------------
# 栏目页
# ----------------------------------------------------------------------
def build_price():
    ld = [
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "首页", "item": BASE_URL + "/"},
            {"@type": "ListItem", "position": 2, "name": "航空公司导航", "item": BASE_URL + "/price.html"}]},
        {"@context": "https://schema.org", "@type": "ItemList", "name": "航空公司官网导航",
         "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "name": n, "url": "https://" + u}
             for i, (n, u, t) in enumerate(AIRLINES_NAV, 1)]},
    ]
    title = "航空公司导航｜48 家国内外航司与平台官网入口-机票.CC"
    desc = "卡片式航空公司导航：48 家国内外客运航司及携程、同程等平台官网入口，直达官方渠道查询航班、票价与规则。"

    # 分组：中国大陆 / 中国港澳台地区 / 在线旅行平台
    HK_MO_TW = {
        "中华航空", "长荣航空", "立荣航空", "华信航空", "台湾虎航",
        "星宇航空", "国泰航空", "香港航空", "香港快运航空", "澳门航空",
    }
    groups = [
        ("中国大陆航空公司", "36 家客运航司",
         [x for x in AIRLINES_NAV if x[2] != "ota" and x[0] not in HK_MO_TW]),
        ("中国港澳台地区航空公司", "10 家地区航司",
         [x for x in AIRLINES_NAV if x[0] in HK_MO_TW]),
        ("在线旅行平台", "OTA 官方入口",
         [x for x in AIRLINES_NAV if x[2] == "ota"]),
    ]

    def card_html(n, u, t, idx):
        cls = "air-c" + str(idx % 6 + 1)
        ota = '<span class="airline-ota">平台</span>' if t == "ota" else ""
        note = f'<span class="airline-note">{e(t)}</span>' if t and t != "ota" else ""
        search = (n + " " + u).lower()
        return f"""        <a class="airline-card {cls}" href="https://{u}" target="_blank" rel="noopener" data-search="{e(search)}">
          <span class="airline-avatar" aria-hidden="true">{e(n[0])}</span>
          <span class="airline-body">
            <span class="airline-name">{e(n)}{ota}</span>
            <span class="airline-url">{e(u)}</span>
            {note}
          </span>
          <span class="airline-go" aria-hidden="true">↗</span>
        </a>"""

    groups_html = ""
    gi = 0
    for gname, gsub, items in groups:
        cards = "\n".join(card_html(n, u, t, gi + i) for i, (n, u, t) in enumerate(items))
        gi += len(items)
        groups_html += f"""
      <div class="airline-group">
        <div class="grid-4 airline-grid">
{cards}
        </div>
      </div>"""

    search_box = """
    <div class="airline-search">
      <span class="ic" aria-hidden="true">🔍</span>
      <input id="airlineSearch" type="search" placeholder="搜索航司或平台名称、域名，如：国航 / cathay / ctrip" autocomplete="off" aria-label="搜索航空公司">
      <span class="airline-count" id="airlineCount">共 48 家</span>
    </div>
    <p class="airline-empty" id="airlineEmpty">没有匹配的航司或平台，换个关键词试试。</p>"""

    nav_section = f"""
    <section class="section">
      {search_box}
{groups_html}
      <div class="source-note" style="margin-top:18px;">
        <b>入口说明：</b>本导航仅提供航空公司及在线旅行平台的官网入口，方便你直达官方渠道查询航班、票价与规则；
        标注「平台」的为在线旅行服务商（OTA），并非航空公司。<b>本站不销售机票、不代收票款、不参与任何交易、不为任何机构导流下单</b>，
        域名信息由站长整理提供，如发现变更欢迎邮件反馈：{SITE['agent_email']}。
      </div>
    </section>
"""

    body = header("price.html") + page_hero(
        [("首页", "index.html"), ("航空公司导航", "price.html")],
        "航空公司导航",
        "48 家国内外航空公司及在线旅行平台的官网入口，卡片式直达；点击卡片跳转官方渠道查询航班、票价与退改规则。",
        next_review=False
    ) + nav_section + f"""
<main class="layout-main">
  <div class="container">
    <section class="section">
      <div class="section-head">
        <div>
          <h2><span class="bar"></span>相关攻略</h2>
          <p>关于买票与航司，这些攻略能帮上忙</p>
        </div>
        <a class="more-link" href="guides.html">全部攻略 →</a>
      </div>
      <ul class="list">
        <li class="list-item"><span class="list-num">1</span><div class="list-main">
          <h4><a href="best-time-to-buy.html">机票什么时候买最划算？基于价格曲线的预订窗口分析</a></h4>
          <p>为什么「提前 30 天」不是一个通用答案。</p></div>
          <div class="list-side"><span class="badge badge-gray">购票技巧</span></div></li>
        <li class="list-item"><span class="list-num">2</span><div class="list-main">
          <h4><a href="guides.html">特价票的退改签陷阱：低价背后的真实成本</a></h4>
          <p>把退改规则折进总成本再做比较。</p></div>
          <div class="list-side"><span class="badge badge-gray">避坑指南</span></div></li>
        <li class="list-item"><span class="list-num">3</span><div class="list-main">
          <h4><a href="guides.html">错峰出行指南：非高峰日期的价格洼地</a></h4>
          <p>周中与周末的价差，往往比促销更实在。</p></div>
          <div class="list-side"><span class="badge badge-gray">错峰出行</span></div></li>
      </ul>
    </section>
  </div>
</main>
{subscribe_band()}
<script>
(function () {{
  var inp = document.getElementById('airlineSearch');
  if (!inp) return;
  var cards = Array.prototype.slice.call(document.querySelectorAll('.airline-card'));
  var groups = Array.prototype.slice.call(document.querySelectorAll('.airline-group'));
  var empty = document.getElementById('airlineEmpty');
  var count = document.getElementById('airlineCount');
  function filter() {{
    var q = inp.value.trim().toLowerCase();
    var shown = 0;
    groups.forEach(function (g) {{
      var gc = g.querySelectorAll('.airline-card');
      var vis = 0;
      gc.forEach(function (c) {{
        var match = !q || c.getAttribute('data-search').indexOf(q) > -1;
        c.style.display = match ? '' : 'none';
        if (match) vis++;
      }});
      g.style.display = vis ? '' : 'none';
      shown += vis;
    }});
    if (count) count.textContent = '共 ' + shown + ' 家';
    if (empty) empty.classList.toggle('show', shown === 0);
  }}
  inp.addEventListener('input', filter);
}})();
</script>
{footer()}"""
    write(ROOT / "price.html", head(title, desc, "price.html", BASE_URL + "/price.html", ld) + body)


def build_routes():
    ld = [
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "首页", "item": BASE_URL + "/"},
            {"@type": "ListItem", "position": 2, "name": "航线资讯", "item": BASE_URL + "/routes.html"}]},
        {"@context": "https://schema.org", "@type": "ItemList", "name": "航线资讯列表",
         "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "name": r[1]} for i, r in enumerate(ROUTES)]},
    ]
    title = "航线资讯｜新开航线·直飞航线·中转与机场对比-机票.CC"
    desc = "查最新航线资讯：新开与复航航线、直飞/中转/经停怎么选、首都大兴虹桥浦东机场对比，出行前先看航线再订票。"

    cats = ["全部"] + list(dict.fromkeys(r[2] for r in ROUTES))
    chip_html = "".join(
        f'      <button class="chip{" is-active" if c == "全部" else ""}" type="button" data-filter="{c}">{c}</button>\n'
        for c in cats
    )
    cards = "\n".join(f"""        <article class="card js-item" data-cat="{r[2]}">
          <div class="card-cover" aria-hidden="true">🗺️</div>
          <div class="card-body">
            <span class="badge badge-brand">{e(r[2])}</span>
            <h3><a href="routes.html">{e(r[1])}</a></h3>
            <p>{e(r[6])}</p>
            <div class="card-foot"><span>{r[3]}</span><span>约 {r[4]} 分钟阅读{' · 🔥 热门' if r[5] else ''}</span></div>
          </div>
        </article>""" for r in ROUTES)

    body = header("routes.html") + page_hero(
        [("首页", "index.html"), ("航线资讯", "routes.html")],
        "航线资讯",
        "同一个目的地，出发地、班次密度与中转点的选择会显著改变出行成本与体验。本栏目按航线类型整理可复用的判断依据。",
        STAMP["next_review_price"], "数据"
    ) + f"""
<main class="layout-main">
  <div class="container">
    <div class="filter-bar">
{chip_html}
    </div>
    <div class="grid-3">
{cards}
    </div>

    <section class="section">
      <div class="section-head">
        <div>
          <h2><span class="bar"></span>航线资讯的写法说明</h2>
          <p>我们希望这个栏目解决什么问题</p>
        </div>
      </div>
      <div class="prose">
        <h2>为什么不做「某航线特价只要 X 元」</h2>
        <p>具体到某个价格的内容生命周期极短：文章发出去的第二天，价格可能已经变了。与其生产一批很快失效的内容，我们更倾向于输出<b>可复用的判断结构</b>——这条航线在什么季节紧、在什么时段有价格洼地、有哪些替代出发地。</p>
        <h2>一条航线资讯通常包含什么</h2>
        <ol class="nums">
          <li><b>航线画像</b>：航程距离、主要承运航司、典型班次密度。</li>
          <li><b>需求节奏</b>：旺季窗口、节假日影响、工作日与周末的差异。</li>
          <li><b>价格区间</b>：给出区间而非单点，说明区间形成的原因。</li>
          <li><b>替代方案</b>：邻近出发地、中转点或相邻日期，是否有更优选择。</li>
          <li><b>数据来源与更新时间</b>：标注引用口径，便于你自行复核。</li>
        </ol>
        <div class="callout">
          <b>提示：</b>本条栏目中的航线与班次为示例说明，用于展示内容结构与页面形态；正式上线后每条内容都将附数据来源与更新日期。
        </div>
      </div>
    </section>
{column_articles_section("routes.html", "航线专题", "把换季与航线结构变化转化为购票判断的深度解读")}
  </div>
</main>
{subscribe_band()}
{footer()}"""
    write(ROOT / "routes.html", head(title, desc, "routes.html", BASE_URL + "/routes.html", ld) + body)


def build_guides():
    ld = [
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "首页", "item": BASE_URL + "/"},
            {"@type": "ListItem", "position": 2, "name": "出行攻略", "item": BASE_URL + "/guides.html"}]},
        {"@context": "https://schema.org", "@type": "ItemList", "name": "出行攻略列表",
         "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "name": g[1]} for i, g in enumerate(GUIDES)]},
    ]
    title = "坐飞机攻略｜第一次坐飞机流程·行李·安检-机票.CC"
    desc = "从买票到登机的完整出行攻略：新手乘机流程、行李托运规定、安检与转机注意事项，一看就懂、照做不迷路。"

    cats = ["全部"] + list(dict.fromkeys(g[2] for g in GUIDES))
    chip_html = "".join(
        f'      <button class="chip{" is-active" if c == "全部" else ""}" type="button" data-filter="{c}">{c}</button>\n'
        for c in cats
    )
    items = "\n".join(f"""        <li class="list-item js-item" data-cat="{g[2]}">
          <span class="list-num">{i+1}</span>
          <div class="list-main">
            <h4><a href="{'best-time-to-buy.html' if g[0] == 'g1' else 'guides.html'}">{e(g[1])}</a></h4>
            <p>{e(g[6])}</p>
          </div>
          <div class="list-side"><span class="badge badge-gray">{e(g[2])}</span><br>{g[3]} · {g[4]} 分钟</div>
        </li>""" for i, g in enumerate(GUIDES))

    body = header("guides.html") + page_hero(
        [("首页", "index.html"), ("出行攻略", "guides.html")],
        "出行攻略",
        "机票只是出行成本的一部分。这个栏目关注「买之前要知道什么」：什么时候买、低价票有什么代价、中转能不能接上、行李怎么算。",
        STAMP["next_review_rule"], "规则与攻略"
    ) + f"""
<main class="layout-main">
  <div class="container">
    <div class="filter-bar">
{chip_html}
    </div>
    <div class="layout-split">
      <div>
        <ul class="list">
{items}
        </ul>
      </div>
      <aside>
        <div class="side-box">
          <h3><span class="bar"></span>本栏目常用概念</h3>
          <ul class="side-list">
            <li><b>最小衔接时间</b><br><span class="muted">两段航班之间机场允许的最短中转时间。</span></li>
            <li><b>行李直挂</b><br><span class="muted">行李从起点托运至终点，中转不需重新提取。</span></li>
            <li><b>舱位等级</b><br><span class="muted">同舱位下的不同票价档位，退改规则各不相同。</span></li>
            <li><b>环比变化</b><br><span class="muted">相对上一更新周期的价格移动方向。</span></li>
          </ul>
        </div>
        <div class="side-box">
          <h3><span class="bar"></span>订阅与联系</h3>
          <p class="muted" style="margin-bottom:10px;">有想看的选题？回信告诉我们。</p>
          <a class="btn btn-primary btn-block btn-sm" href="{MAILTO_SUB}">✉ 订阅机票资讯</a>
          <p class="muted" style="margin:10px 0 0;font-size:12.5px;word-break:break-all;">{SITE['agent_email']}</p>
        </div>
      </aside>
    </div>
{column_articles_section("guides.html", "出行攻略专题", "把购票决策拆成可操作的判断清单与成本账")}
  </div>
</main>
{subscribe_band()}
{footer()}"""
    write(ROOT / "guides.html", head(title, desc, "guides.html", BASE_URL + "/guides.html", ld) + body)


def build_airlines():
    ld = [
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "首页", "item": BASE_URL + "/"},
            {"@type": "ListItem", "position": 2, "name": "航司动态", "item": BASE_URL + "/airlines.html"}]},
        {"@context": "https://schema.org", "@type": "ItemList", "name": "航司动态时间线",
         "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "name": a[2]} for i, a in enumerate(AIRLINES)]},
    ]
    title = "航司动态｜航空公司会员日·新开航线·里程政策-机票.CC"
    desc = "跟踪各航司动态：会员日一览、新开与复航航线、行李额度与里程政策变化，帮你在合适的航司与合适的时间下手。"

    tl = "\n".join(f"""          <div class="tl-item js-item" data-cat="{a[3]}">
            <div class="tl-date">{a[0]} · {e(a[1])} · <span class="badge badge-brand">{e(a[3])}</span></div>
            <h4>{e(a[2])}</h4>
            <p>{e(a[4])}</p>
          </div>""" for a in AIRLINES)

    body = header("airlines.html") + page_hero(
        [("首页", "index.html"), ("航司动态", "airlines.html")],
        "航司动态",
        "航季调整、规则变更、会员计划改动，是影响出行成本的高频变量。本栏目按时间线汇总公开信息，并说明它与旅客的实际关系。",
        STAMP["next_review_rule"], "规则与动态"
    ) + f"""
<main class="layout-main">
  <div class="container">
    <div class="layout-split">
      <div>
        <div class="timeline">
{tl}
        </div>
      </div>
      <aside>
        <div class="side-box">
          <h3><span class="bar"></span>为什么会关注这些变化</h3>
          <ul class="side-list">
            <li><b>航季调整</b>：冬春与夏秋航季切换时，班次与时刻会成批变化。</li>
            <li><b>规则变更</b>：行李额度、退改条件调整直接影响总成本。</li>
            <li><b>航线恢复</b>：国际与地区航线恢复会带来新的中转组合。</li>
            <li><b>会员计划</b>：里程累积与兑换规则调整改变里程的实际价值。</li>
          </ul>
        </div>
        <div class="side-box">
          <h3><span class="bar"></span>订阅与联系</h3>
          <p class="muted" style="margin-bottom:10px;">规则变更提醒，一封邮件说清。</p>
          <a class="btn btn-primary btn-block btn-sm" href="{MAILTO_SUB}">✉ 订阅机票资讯</a>
          <p class="muted" style="margin:10px 0 0;font-size:12.5px;word-break:break-all;">{SITE['agent_email']}</p>
        </div>
      </aside>
    </div>
{source_note(' 航司动态内容整理自航司及公开信息渠道，涉及具体规则请以航司官方公告为准。')}
{column_articles_section("airlines.html", "航司动态专题", "从运力与规则变化中读出购票机会的深度梳理")}
  </div>
</main>
{subscribe_band()}
{footer()}"""
    write(ROOT / "airlines.html", head(title, desc, "airlines.html", BASE_URL + "/airlines.html", ld) + body)


def build_deals():
    ld = [
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "首页", "item": BASE_URL + "/"},
            {"@type": "ListItem", "position": 2, "name": "优惠活动", "item": BASE_URL + "/deals.html"}]},
        {"@context": "https://schema.org", "@type": "ItemList", "name": "优惠活动列表",
         "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "name": d[1]} for i, d in enumerate(DEALS)]},
    ]
    title = "机票优惠活动｜特价机票·促销日历·规则解读-机票.CC"
    desc = "解读机票优惠的适用规则与限制条件：早鸟、会员日、促销日历与错峰出行，帮你在合适的时间下手，也帮你识别不划算的促销。"

    cats = ["全部", "早鸟折扣", "会员日", "联程优惠", "错峰出行", "权益兑换", "人群优惠"]
    chip_html = "".join(
        f'      <button class="chip{" is-active" if c == "全部" else ""}" type="button" data-filter="{c}">{c}</button>\n'
        for c in cats
    )
    cards = "\n".join(f"""        <article class="card js-item" data-cat="{d[3]}">
          <div class="card-body">
            <span class="badge badge-accent">{e(d[3])}</span>
            <h3><a href="deals.html">{e(d[1])}</a></h3>
            <p>{e(d[6])}</p>
            <div class="card-foot"><span>{e(d[2])}</span><span>截止：{e(d[4])}</span></div>
          </div>
        </article>""" for d in DEALS)

    body = header("deals.html") + page_hero(
        [("首页", "index.html"), ("优惠活动", "deals.html")],
        "优惠活动",
        "促销信息真正需要的不是罗列，而是判断：限制条件是什么、和你的行程是否匹配、为了折扣要多付出什么。",
        STAMP["next_review_rule"], "规则与活动"
    ) + f"""
<main class="layout-main">
  <div class="container">
    <div class="filter-bar">
{chip_html}
    </div>
    <div class="grid-3">
{cards}
    </div>

    <section class="section">
      <div class="section-head">
        <div>
          <h2><span class="bar"></span>判断一次促销是否划算：四步法</h2>
          <p>先看限制，再看价格</p>
        </div>
      </div>
      <div class="prose">
        <ol class="nums">
          <li><b>先看退改规则。</b>折扣票通常退改费用高甚至不可退。如果你的行程有变动可能，把退改成本算进去再比较。</li>
          <li><b>再看行李额度。</b>部分低价产品不含免费托运行李，加上行李费后总价可能反超普通票价。</li>
          <li><b>然后看日期匹配度。</b>促销往往限定特定出行日期段。如果你的日期不在范围内，这个活动的价值为零。</li>
          <li><b>最后和均价比，而不是和原价比。</b>「原价」的参考意义有限，与你所在航线的实际均价对比才有判断价值。</li>
        </ol>
        <div class="callout callout-warn">
          <b>注意：</b>本站不代为发放或核销任何优惠，也不销售机票。所有活动信息仅作规则解读与信息整理，具体条款、适用范围与有效期请以发布方官方页面为准。
        </div>
      </div>
    </section>
{column_articles_section("deals.html", "优惠解读专题", "把促销与价格窗口转化为「是否值得下手」的判断框架")}
{source_note()}
  </div>
</main>
{subscribe_band()}
{footer()}"""
    write(ROOT / "deals.html", head(title, desc, "deals.html", BASE_URL + "/deals.html", ld) + body)


def build_about():
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q,
                              "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
    ld = [
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "首页", "item": BASE_URL + "/"},
            {"@type": "ListItem", "position": 2, "name": "关于我们", "item": BASE_URL + "/about.html"}]},
        {"@context": "https://schema.org", "@type": "AboutPage", "name": "关于机票.CC",
         "url": BASE_URL + "/about.html",
         "description": "机票.CC 的站点定位、内容与数据规范、免责声明、联系方式与订阅入口。"},
        faq_ld,
    ]
    title = "关于我们｜定位、内容规范与联系方式-机票.CC"
    desc = "了解机票.CC 的站点定位（不卖票的机票信息站）、内容与数据规范、免责声明，以及订阅与联系方式（智能体邮箱）。"

    faq_html = "\n".join(f"""      <div class="faq-item">
        <button class="faq-q" type="button" aria-expanded="false">{e(q)}<span class="ico">+</span></button>
        <div class="faq-a">{e(a)}</div>
      </div>""" for q, a in FAQ)

    body = header("about.html") + page_hero(
        [("首页", "index.html"), ("关于我们", "about.html")],
        "关于我们",
        "机票.CC 是一个机票资讯类内容站点。我们把「不做什么」写清楚，和写清楚「做什么」一样重要。",
        False
    ) + f"""
<main class="layout-main">
  <div class="container">
    <div class="layout-split">
      <div>
        <div class="prose" id="about">
          <h2>我们是谁</h2>
          <p>机票.CC 是一个中文机票资讯站点，域名启用于 <b>机票.CC</b>（{SITE['punycode']}）。我们不做票务交易，只做一件相对窄的事：<b>把机票相关的信息整理清楚，并说明它和你的出行决策有什么关系</b>。</p>
          <p>机票信息的特点是「变动快、口径杂、误导多」。同一张票的价格随日期与舱位波动，同一个促销在不同航线的价值完全不同。我们的价值不在于告诉你「现在最低价是多少」，而在于帮你建立一套判断方法。</p>

          <h2>我们做什么</h2>
          <ul class="dots">
            <li><b>航空公司导航</b>：48 家国内外航司与平台官网入口卡片导航，直达官方渠道。</li>
            <li><b>航线资讯</b>：解读航线的班次结构、需求节奏与替代方案。</li>
            <li><b>出行攻略</b>：购票时机、退改签、中转联程、行李与出行保障的实操方法。</li>
            <li><b>航司动态</b>：航季调整、规则变更与会员计划的公开信息汇总。</li>
            <li><b>优惠活动</b>：促销规则的解读与「是否划算」的判断框架。</li>
          </ul>

          <h2>我们不做什么</h2>
          <ul class="dots">
            <li><b>不销售机票</b>，不代收票款，不参与任何交易环节。</li>
            <li><b>不为具体票务机构做导流推荐</b>，内容中不设置以成交为目的的推广位。</li>
            <li><b>不发布无法长期稳定的精确数字</b>，不确定的数据只给区间与方法。</li>
            <li><b>不做关键词堆砌、隐藏文本</b>等以欺骗搜索引擎为目的的优化。</li>
          </ul>

          <h2 id="standards">内容与数据规范</h2>
          <p>为了让内容可被核查，我们遵循以下四条规则：</p>
          <ol class="nums">
            <li><b>标注来源与更新时间。</b>价格、班次、规则类信息均注明数据来源与更新日期，便于你自行复核。</li>
            <li><b>区分事实与判断。</b>事实性描述给出出处，趋势性说法明确标注为分析或判断，不与事实混写。</li>
            <li><b>区间优于单点。</b>波动频繁的数据给区间与影响因素，避免单点数字被误读为承诺。</li>
            <li><b>定期复核与修订。</b>过期内容会更新修订日期；无法继续核验的内容予以归档，而不是留在站内继续被引用。</li>
          </ol>
          <div class="callout">
            <b>时效提示：</b>机票价格、航班时刻、行李与退改规则均可能随时调整。站内内容反映的是更新日期当时的信息，请在购票渠道以实际展示结果为准。
          </div>

          <h2 id="disclaimer">免责声明</h2>
          <p>本站所有内容仅为机票资讯与出行参考，<b>不构成任何形式的报价、预订承诺或交易建议</b>。本站不销售机票、不代收票款、不承担任何因依赖站内信息而产生的直接或间接损失。站内演示性质的示例数据均已明确标注，请勿作为购票依据。涉及具体航司规则、政策与价格的最终解释权归相应航司与发布方所有。</p>

          <h2 id="contact">订阅与联系</h2>
          <p>站点的订阅与联系入口统一使用以下<b>智能体邮箱</b>。你可以用它来：订阅航线资讯与出行提醒、反馈内容错误、提出选题建议，或咨询内容合作。</p>
          <div class="agent-mail-card" style="background:#0d1b31;margin:16px 0;">
            <h4><span class="ai-dot"></span>智能体邮箱 · 订阅与联系</h4>
            <p>接受订阅申请、内容纠错与合作咨询，通常 1 个工作日内回复。</p>
            <a class="mail-addr" href="{MAILTO}">{SITE['agent_email']}</a>
            <div class="mail-actions">
              <a class="btn btn-ghost btn-sm" href="{MAILTO_SUB}">✉ 订阅机票资讯</a>
              <button class="btn btn-ghost btn-sm" type="button" data-copy-mail data-mail="{SITE['agent_email']}">⧉ 复制邮箱</button>
            </div>
          </div>
          <table>
            <thead><tr><th>用途</th><th>邮件主题建议</th></tr></thead>
            <tbody>
              <tr><td class="td-strong">订阅内容更新</td><td class="muted">订阅机票资讯：机票.CC</td></tr>
              <tr><td class="td-strong">内容纠错</td><td class="muted">纠错：页面标题 + 问题说明</td></tr>
              <tr><td class="td-strong">选题建议</td><td class="muted">选题：希望看到的内容方向</td></tr>
              <tr><td class="td-strong">内容合作</td><td class="muted">合作：机构名称 + 合作诉求</td></tr>
            </tbody>
          </table>

          <h2 id="privacy">隐私与退订说明</h2>
          <p>订阅只涉及一件事：<b>你的邮箱地址</b>。我们把规则写清楚，你可以据此决定是否订阅。</p>
          <ul class="dots">
            <li><b>我们收集什么</b>：仅你主动发来的邮箱地址与关注方向，不含其他个人信息。</li>
            <li><b>我们怎么用</b>：只用于发送内容更新，不做广告推销，不转卖、不出租、不共享给第三方。</li>
            <li><b>发送频率</b>：每周最多 2 封。没有值得说的事就不发，不做凑数推送。</li>
            <li><b>怎么退订</b>：回信写「退订」即可，无需理由，我们会立即移除你的邮箱。</li>
            <li><b>技术说明</b>：本站为静态站点，订阅通过你的邮件客户端发送；我们不使用追踪像素或行为分析脚本。</li>
          </ul>
        </div>

        <section class="section" id="faq">
          <div class="section-head">
            <div>
              <h2><span class="bar"></span>常见问题</h2>
              <p>关于定位、数据与订阅</p>
            </div>
          </div>
{faq_html}
        </section>
      </div>

      <aside>
        <div class="side-box">
          <h3><span class="bar"></span>快速导航</h3>
          <ul class="side-list">
            <li><a href="#about">我们是谁</a></li>
            <li><a href="#standards">内容与数据规范</a></li>
            <li><a href="#disclaimer">免责声明</a></li>
            <li><a href="#contact">订阅与联系</a></li>
            <li><a href="#privacy">隐私与退订说明</a></li>
            <li><a href="#faq">常见问题</a></li>
          </ul>
        </div>
        <div class="side-box">
          <h3><span class="bar"></span>智能体邮箱</h3>
          <p class="muted" style="margin-bottom:10px;word-break:break-all;">{SITE['agent_email']}</p>
          <a class="btn btn-primary btn-block btn-sm" href="{MAILTO_SUB}">✉ 订阅机票资讯</a>
        </div>
        <div class="side-box">
          <h3><span class="bar"></span>站点信息</h3>
          <ul class="side-list">
            <li>域名：{SITE['domain_cn']}</li>
            <li>Punycode：{SITE['punycode']}</li>
            <li>语言：简体中文</li>
            <li>更新日期：{SITE['updated']}</li>
            <li>{SITE['icp']}</li>
          </ul>
        </div>
      </aside>
    </div>
  </div>
</main>
{subscribe_band()}
{footer()}"""
    write(ROOT / "about.html", head(title, desc, "about.html", BASE_URL + "/about.html", ld) + body)


# ----------------------------------------------------------------------
# 前端数据层
# ----------------------------------------------------------------------
def build_data_js():
    payload = {
        "SITE": SITE,
        "ROUTES": [{"id": r[0], "title": r[1], "cat": r[2], "date": r[3]} for r in ROUTES],
        "GUIDES": [{"id": g[0], "title": g[1], "cat": g[2], "date": g[3]} for g in GUIDES],
        "AIRLINES": [{"date": a[0], "airline": a[1], "title": a[2], "cat": a[3]} for a in AIRLINES],
        "DEALS": [{"id": d[0], "title": d[1], "brand": d[2], "type": d[3], "deadline": d[4]} for d in DEALS],
        "FAQ": [{"q": q, "a": a} for q, a in FAQ],
    }
    index = (
        [{"title": a["resolved_title"],
          "meta": f"{a['column_name']} · {a['cat_label']}",
          "url": article_url(a["slug"])}
         for a in ARTICLES if a.get("resolved_title")]
        + [{"title": r[1], "meta": "航线资讯 · " + r[2], "url": "routes.html"} for r in ROUTES]
        + [{"title": g[1], "meta": "出行攻略 · " + g[2], "url": "guides.html"} for g in GUIDES]
        + [{"title": a[2], "meta": "航司动态 · " + a[1], "url": "airlines.html"} for a in AIRLINES]
        + [{"title": d[1], "meta": "优惠活动 · " + d[3], "url": "deals.html"} for d in DEALS]
    )
    payload["SEARCH_INDEX"] = index
    js = (
        "/* 本文件由 build.py 自动生成，请勿手工修改；数据源见 build.py */\n"
        "const SITE = " + json.dumps(payload["SITE"], ensure_ascii=False, indent=2) + ";\n\n"
        "const ROUTES = " + json.dumps(payload["ROUTES"], ensure_ascii=False, indent=2) + ";\n\n"
        "const GUIDES = " + json.dumps(payload["GUIDES"], ensure_ascii=False, indent=2) + ";\n\n"
        "const AIRLINES = " + json.dumps(payload["AIRLINES"], ensure_ascii=False, indent=2) + ";\n\n"
        "const DEALS = " + json.dumps(payload["DEALS"], ensure_ascii=False, indent=2) + ";\n\n"
        "const FAQ = " + json.dumps(payload["FAQ"], ensure_ascii=False, indent=2) + ";\n\n"
        "const SEARCH_INDEX = " + json.dumps(payload["SEARCH_INDEX"], ensure_ascii=False, indent=2) + ";\n"
    )
    write(ROOT / "assets" / "js" / "data.js", js)


# ----------------------------------------------------------------------
# 极简 Markdown -> HTML（仅覆盖撰稿人产出的语法子集）
# ----------------------------------------------------------------------
def _inline(t: str) -> str:
    t = (t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", t)
    return t


def md_to_html(md: str):
    lines = md.replace("\r\n", "\n").split("\n")
    out, toc = [], []
    i, n = 0, len(lines)

    def flush_para(buf):
        if buf:
            out.append("        <p>" + _inline(" ".join(buf)) + "</p>")
            buf.clear()

    para = []
    while i < n:
        ln = lines[i]
        s = ln.strip()

        # 表格
        if s.startswith("|") and i + 1 < n and re.match(r"^\|[\s:\-|]+\|$", lines[i + 1].strip()):
            flush_para(para)
            head = [c.strip() for c in s.strip("|").split("|")]
            rows, j = [], i + 2
            while j < n and lines[j].strip().startswith("|"):
                rows.append([c.strip() for c in lines[j].strip().strip("|").split("|")])
                j += 1
            t = ['        <div class="table-wrap"><table>', "          <thead><tr>"]
            t += [f"<th>{_inline(h)}</th>" for h in head]
            t.append("</tr></thead>\n          <tbody>")
            for r in rows:
                t.append("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in r) + "</tr>")
            t.append("</tbody>\n        </table></div>")
            out.append("\n".join(t))
            i = j
            continue

        # 标题
        m = re.match(r"^(#{1,4})\s+(.*)$", s)
        if m:
            flush_para(para)
            lvl, txt = len(m.group(1)), m.group(2)
            if lvl == 1:
                out.append(f"        <h2>{_inline(txt)}</h2>")
            elif lvl == 2:
                anchor = "sec-" + str(len(toc) + 1)
                toc.append((anchor, txt))
                out.append(f'        <h2 id="{anchor}">{_inline(txt)}</h2>')
            elif lvl == 3:
                out.append(f"        <h3>{_inline(txt)}</h3>")
            else:
                out.append(f"        <h4>{_inline(txt)}</h4>")
            i += 1
            continue

        # 分隔线
        if re.match(r"^(\*\*\*|___|---)$", s):
            flush_para(para)
            out.append("        <hr>")
            i += 1
            continue

        # 引用
        if s.startswith(">"):
            flush_para(para)
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append('        <div class="callout">' + _inline(" ".join(buf)) + "</div>")
            continue

        # 无序列表
        if re.match(r"^[-*+]\s+", s):
            flush_para(para)
            items = []
            while i < n and re.match(r"^[-*+]\s+", lines[i].strip()):
                items.append(re.sub(r"^[-*+]\s+", "", lines[i].strip()))
                i += 1
            out.append('        <ul class="dots">')
            out += [f"          <li>{_inline(x)}</li>" for x in items]
            out.append("        </ul>")
            continue

        # 有序列表
        if re.match(r"^\d+[.、]\s+", s):
            flush_para(para)
            items = []
            while i < n and re.match(r"^\d+[.、]\s+", lines[i].strip()):
                items.append(re.sub(r"^\d+[.、]\s+", "", lines[i].strip()))
                i += 1
            out.append('        <ol class="nums">')
            out += [f"          <li>{_inline(x)}</li>" for x in items]
            out.append("        </ol>")
            continue

        if not s:
            flush_para(para)
            i += 1
            continue

        para.append(s)
        i += 1

    flush_para(para)
    return "\n".join(out), toc


def read_article(spec):
    f = None
    for name in spec["drafts"]:
        p = ROOT.parent / "drafts" / name
        if p.exists():
            f = p
            break
    if f is None:
        return None
    md = f.read_text(encoding="utf-8")
    # 去掉构建期注释（Meta 信息块）
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    h1 = ""
    m = re.search(r"^#\s+(.+)$", md, re.M)
    if m:
        h1 = m.group(1).strip()
        md = md[:m.start()] + md[m.end():]
    paras = [p.strip() for p in md.split("\n")
             if p.strip() and not p.strip().startswith(("#", "|", ">", "-", "*", "1.", "["))]
    desc = re.sub(r"[*`\[\]]|\(([^)]+)\)", "", paras[0])[:110] if paras else ""
    return {"h1": h1, "md": md, "desc": desc}


def build_articles():
    for spec in ARTICLES:
        build_article(spec)


def build_article(spec):
    art = read_article(spec)
    if not art:
        print("skip: 文章草稿尚未就绪 ->", spec["slug"])
        return
    body_html, toc = md_to_html(art["md"])
    title = art["h1"] or spec.get("title_fallback", "机票资讯")
    spec["resolved_title"] = title          # 供栏目列表 / 站内搜索索引复用
    desc = art["desc"]
    url = article_url(spec["slug"])
    col = spec["column"]
    col_name = spec["column_name"]
    # 优先用登记的 meta_title（人工控好长度与关键词前置），否则按标题自动截断
    ttl = spec.get("meta_title") or (
        (title[:24] + "-机票.CC") if len(title) > 18 else (title + "-机票.CC"))

    ld = [
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "首页", "item": BASE_URL + "/"},
            {"@type": "ListItem", "position": 2, "name": col_name, "item": BASE_URL + "/" + col},
            {"@type": "ListItem", "position": 3, "name": title, "item": BASE_URL + "/" + url}]},
        {"@context": "https://schema.org", "@type": "Article", "headline": title,
         "description": desc, "inLanguage": "zh-CN",
         "datePublished": spec["date"], "dateModified": spec["date"],
         "author": {"@type": "Organization", "name": SITE["name"]},
         "publisher": {"@type": "Organization", "name": SITE["name"]},
         "mainEntityOfPage": BASE_URL + "/" + url,
         "keywords": spec["keywords"]},
    ]

    toc_html = "\n".join(
        f'            <li><a href="#{a}">{e(t)}</a></li>' for a, t in toc)

    body = header(col) + page_hero(
        [("首页", "index.html"), (col_name, col), (title, url)],
        title,
        desc + "……",
        spec["review"], spec["scope"]
    ) + f"""
<main class="layout-main">
  <div class="container">
    <div class="layout-split">
      <div>
        <article class="prose">
{body_html}
        </article>
        <div class="source-note" style="margin-top:18px;">
          <b>关于本文：</b>{spec['about_note']}
          发现内容问题欢迎邮件反馈：{SITE['agent_email']}
        </div>
      </div>
      <aside>
        <div class="side-box">
          <h3><span class="bar"></span>本文目录</h3>
          <ul class="side-list">
{toc_html}
          </ul>
        </div>
        <div class="side-box">
          <h3><span class="bar"></span>相关栏目</h3>
          <ul class="side-list">
            <li><a href="price.html">航空公司导航</a></li>
            <li><a href="routes.html">航线资讯</a></li>
            <li><a href="guides.html">出行攻略</a></li>
            <li><a href="deals.html">优惠活动</a></li>
          </ul>
        </div>
        <div class="side-box">
          <h3><span class="bar"></span>订阅与联系</h3>
          <p class="muted" style="margin-bottom:10px;">订阅机票资讯与攻略更新。</p>
          <a class="btn btn-primary btn-block btn-sm" href="{MAILTO_SUB}">✉ 订阅机票资讯</a>
          <p class="muted" style="margin:10px 0 0;font-size:12.5px;word-break:break-all;">{SITE['agent_email']}</p>
        </div>
      </aside>
    </div>
  </div>
</main>
{subscribe_band()}
{footer()}"""
    write(ROOT / url,
          head(ttl, desc + spec["head_desc_extra"],
               col, BASE_URL + "/" + url, ld) + body)


# ----------------------------------------------------------------------
# robots.txt / sitemap.xml
# ----------------------------------------------------------------------
def build_seo_files():
    pages = ["index.html", "price.html", "routes.html", "guides.html",
             "airlines.html", "deals.html", "about.html"]
    # 已登记且已生成的文章页一并进 sitemap
    article_pages = [article_url(a["slug"]) for a in ARTICLES
                     if (ROOT / article_url(a["slug"])).exists()]
    for p in article_pages:
        pages.insert(2, p)

    (ROOT / "robots.txt").write_text(
        "User-agent: *\nAllow: /\n\n"
        f"Sitemap: {BASE_URL}/sitemap.xml\n", encoding="utf-8")

    urls = []
    for p in pages:
        loc = BASE_URL + "/" + ("" if p == "index.html" else p)
        pri = "1.0" if p == "index.html" else ("0.9" if p in
              ("price.html", "guides.html", "best-time-to-buy.html") else "0.7")
        urls.append(f"""  <url>
    <loc>{loc}</loc>
    <lastmod>{STAMP['updated']}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>{pri}</priority>
  </url>""")
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls) + "\n</urlset>\n", encoding="utf-8")
    print("generated: robots.txt / sitemap.xml")


if __name__ == "__main__":
    # 先解析文章标题：栏目列表与站内搜索索引都复用 resolved_title
    build_articles()
    build_index()
    build_price()
    build_routes()
    build_guides()
    build_airlines()
    build_deals()
    build_about()
    build_data_js()
    build_seo_files()
    print("\n✅ 站点构建完成")
