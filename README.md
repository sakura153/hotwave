# 🌊 hotwave — 中文热榜聚合 CLI

微博、知乎、B站、抖音、今日头条、百度——六大平台热搜，一条命令全看完。
不用打开六个 App，不用注册，不用 API Key。

![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## 安装

```bash
pip install git+https://github.com/sakura153/hotwave.git
# 或从源码
git clone https://github.com/sakura153/hotwave.git
cd hotwave && pip install .
```

## 用法

```bash
# 看微博热搜前 20（默认）
hotwave list

# 看知乎热榜，带链接
hotwave list zhihu --links

# 六个平台一次看完，每榜前 5
hotwave all -n 5

# 在所有热榜里搜关键词，看看哪个平台在聊它
hotwave search AI

# 输出 JSON / Markdown，方便接脚本、写日报
hotwave all --json
hotwave all --md > today-hot.md

# 支持的平台
hotwave platforms
```

输出示例：

```
== 微博热搜 ==
 1. 央视跨年阵容官宣
 2. 李嘉格与男友领证
 ...

== 知乎热榜 ==
 1. 2027 年数码国补退出，会对数码消费市场产生怎样的影响？
 ...
```

## 作为库使用

```python
from hotwave.core import fetch, fetch_all, search

items = fetch("weibo")          # 单个平台
boards = fetch_all()            # 全部平台 {platform: [HotItem]}
hits = search("AI")             # 跨平台搜关键词
for h in hits:
    print(h.platform, h.rank, h.title, h.url)
```

## 数据来源

热榜数据来自公开的 [newsnow](https://github.com/ourongxing/newsnow) 聚合 API，
感谢其作者的开源工作。本项目只做终端展示与检索，不存储、不转发数据。

## 适合谁

- 自媒体 / 运营：早上扫一遍全网热点，选题不愁
- 开发者：给自己的机器人、日报脚本接一个现成的热榜数据源
- 吃瓜群众：一个终端看完所有瓜

## Roadmap

- [ ] 更多平台（小红书、快手、澎湃、财联社……）
- [ ] 关键词订阅与变化提醒
- [ ] 历史热榜存档与趋势分析
- [ ] 终端 TUI 界面

## License

MIT
