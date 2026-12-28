# 给智能助理的提示词 · Assistant prompts

[中文说明](README.md) · [English guide](README.en.md)

复制下面的中文或英文提示词即可开始。已有名单或 Excel 时，可以和提示词一起发。请只在获准处理活动数据的环境中使用。

## 中文

```text
请帮我用 annual-raffle（年会抽奖台）筹备一场年会抽奖。
如果还没安装，请从 https://github.com/Pain-ENE/annual-raffle 获取技能。
TeleAgent 使用 dist/annual-raffle.zip，其他兼容客户端使用 skills/annual-raffle 目录。
如果你无法安装，请给我对应的安装包链接和最短操作步骤。

先读取我在本次活动中提供的文字和附件。我可以直接粘贴工号、座位号或姓名，也可以回传 Excel。
如果还没有资料，请先发我双页 Excel 填写表和六款互动选款手册，让我直接回复款号。
一次问清缺少的奖项、人数和奖品，顺便问我是否需要添加有权使用的企业 Logo、背景图或活动标题。
保留编号前导零，遇到重复编号、同名歧义或名额超限时请先提醒我核对。

资料齐全后，请生成可离线打开、已填好资料的抽奖 HTML 和中文审计报告。
每人最多中奖一次，支持全屏展示获奖名单和 CSV 导出。
请告诉我如何保存锁定名单、导出开奖记录并在活动后复核。不要代我正式开奖，也不要公开上传活动数据。
```

## English

Copy this prompt into your assistant. You can attach a workbook or paste the roster in the same message. Use a workspace authorized to process the event data.

```text
Help me set up an event raffle with the annual-raffle skill.
If it is missing, get it from https://github.com/Pain-ENE/annual-raffle.
Use dist/annual-raffle.zip for TeleAgent or skills/annual-raffle for another compatible client.
If you cannot install it, give me the download link and brief installation steps.

Use the messages and attachments I have already provided for this event. I can paste employee IDs, seat numbers or names, or send a completed Excel workbook.
If I have not provided any data, send me the two-sheet workbook and the interactive gallery of six themes. Let me choose a theme by number.
Ask for missing prize tiers, winner counts and gifts together. Ask once whether I want to add an event title or a logo or background I have permission to use.
Keep leading zeros. Flag duplicate IDs, ambiguous names and excess prize slots before generating the page.

When ready, deliver a prefilled offline HTML raffle page and the Chinese audit report.
Allow each entrant to win at most once. Include a full-screen winners view and CSV export.
Explain how to save the roster lock, export the draw log and verify it after the event. Leave the live draw to me and keep event data private.
```
