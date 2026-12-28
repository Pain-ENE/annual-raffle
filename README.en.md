<img src="icon.png" width="76" alt="A gold raffle ticket on a red background">

# Annual Raffle · 年会抽奖台

[简体中文](README.md) · **English** · [Copy the full assistant prompt](PROMPTS.md#english)

Send your assistant the roster, prize tiers and gifts. It generates a self-contained HTML raffle page and an audit report. Open the page in a browser to host the draw without entering the data again.

The skill instructions, workbook, gallery, page controls and audit report are in Chinese. This guide and the assistant prompt are available in English.

[Download for TeleAgent](https://github.com/Pain-ENE/annual-raffle/raw/refs/heads/main/dist/annual-raffle.zip) · [Portable skill](skills/annual-raffle) · [Excel workbook](skills/annual-raffle/assets/年会抽奖填写表.xlsx) · [Interactive gallery](skills/annual-raffle/assets/选款手册.html)

## Start with your assistant

Copy this message into an assistant that supports local skills. If the skill is installed, you can jump straight to the sample draw.

```text
Install and use the annual-raffle skill from https://github.com/Pain-ENE/annual-raffle.
Send me the Excel workbook and the six-theme gallery. I’ll choose a theme by number and may paste the roster directly.
Ask only for missing prize tiers, winner counts and gifts. Remind me that I can provide a logo and background.
Once you have the details, generate the offline raffle page and audit report. Leave the live draw to me and keep event data private.
```

## Try a sample draw

> Use seats 001 through 100. Draw five third-prize winners for insulated bottles, two second-prize winners for headphones and one first-prize winner for a tablet. Choose theme 04 with a scratch-off reveal and mute the sound.

You can paste employee IDs, ticket numbers, seat numbers or names. Give people who share a name distinct IDs. To use the workbook, fill in the **参与名单** (entrants) and **奖项设置** (prizes) sheets and send it back to your assistant.

Download the gallery HTML, open it in a browser and try the rolling or scratch-off reveal. Reply with a theme number to select it.

| Number | Theme | Number | Theme |
| --- | --- | --- | --- |
| 01 | 鎏金盛典 · Golden Gala | 04 | 青山明月 · Moonlit Hills |
| 02 | 星轨之夜 · Star Trails | 05 | 黑金颁奖礼 · Black & Gold |
| 03 | 幸运票根 · Lucky Ticket | 06 | 晨雾 · Morning Mist (default) |

You can also choose a font, accent color, rolling duration and sound setting. Supply a logo or background only if you have permission to use it. After the draw, page through the winners in full screen or export a CSV.

## Installation

- **TeleAgent** — Download `annual-raffle.zip` above. In the client, go to **技能·专家·连接器 → 我的技能 → 导入技能** and select the file. The repository-wide GitHub ZIP has a different layout.
- **Other compatible assistants** — Install the entire [skills/annual-raffle](skills/annual-raffle) folder in your client's skills directory. Both editions share the same scripts and templates, with different skill metadata.
- **Requirements** — Generation and verification use the Python 3 standard library. The generator performs static checks without launching external programs or running page scripts. On Windows, you can use `py -3` in place of `python3` if the Python launcher is installed. The live draw only requires a modern browser.

## Run and verify a draw

1. Rehearse on the event computer with dummy IDs. Before the real draw, have a witness check the roster, prizes and page hash, then keep an independent copy of `lock.json`.
2. The browser uses `crypto.getRandomValues` and rejection sampling to select uniformly from the remaining entries. Winners leave the pool across all rounds. The animation reveals a result already drawn, so skipping it does not change the outcome.
3. Export the log after each round. **Refreshing the page clears progress.** Save the winners CSV and the complete final `audit-N.json`.
4. Give the assistant the original lock and the final log for verification. Alternatively, run the following from the skill directory, using the actual file paths and replacing N with the round count.

```sh
python3 -B scripts/raffle.py verify lock.json audit-N.json
```

A successful replay confirms that the supplied roster, recorded random values and winners agree. It cannot prove that the roster was authentic, the device was trustworthy or the draw was never restarted.

## Privacy and license

The offline HTML embeds event data. Your assistant provider processes files you send to it. Prefer IDs where possible. Keep real rosters, generated pages, company assets and audit files out of public repositories.

The code and templates are available under the [MIT License](LICENSE). Commercial use, modification and redistribution are permitted with the copyright and license notices intact. Uploaded logos, photos and other materials remain subject to their own licenses.
