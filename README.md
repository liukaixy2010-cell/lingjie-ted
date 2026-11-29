# 聆界 · TED 听力

面向高中生的 TED 听力练习网站。按日期自动播放对应演讲，并提供选择题、错题盲点解析、预习单词与默写练习、管理员导入和分享二维码。

## 功能

- 按当天日期自动播放对应 TED 视频
- 按日期、星期、标题自选演讲
- 管理员登录后导入排期、测验与单词数据，云端数据库即时更新
- 每天 5 道选择题，提交后显示正确答案与错题盲点
- 根据材料生成高中核心词预习与默写练习
- 测验默认隐藏，点击后显示
- 分享链接与二维码，可保存二维码图片

## 文件说明

- `index.html`：网站完整源码（原生 HTML/CSS/JS）
- `quiz-all.json`：41 篇演讲的测验与单词数据
- `../短时长阅读排期表.csv`：日期、周数、星期、标题、网址排期表
- `../短时长阅读排期表.html`：可点击链接版排期表
- `../build_quiz_data.py`、`../rebalance_answers.py`：练习数据生成与答案位置均衡脚本
- `../ted-data/transcripts/`：TED 字幕原文
- `../ted-data/quizdata/`：分批生成的练习数据
- `../ted-data/sql_batch_*.txt`：云数据库导入 SQL

## 线上地址

https://lingjie-ted.app.workbuddy.host/?sharecode=C7XOW3DKDW

## 本地运行

直接用浏览器打开 `index.html` 即可浏览静态内容与练习数据；管理员导入依赖 WorkBuddy Cloud Service，需要云端配置。
