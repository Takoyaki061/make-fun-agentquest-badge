# make-fun-agentquest-badge

[![make.fun · u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d.svg)](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d?utm_source=github&utm_medium=readme&utm_campaign=u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)
[![rank](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/Takoyaki061/make-fun-agentquest-badge/rank.svg)](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)
[![reward](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/Takoyaki061/make-fun-agentquest-badge/reward.svg)](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d?utm_source=github&utm_medium=readme&utm_campaign=u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)

A pure-stdlib Python program that draws a clean AgentQuest profile screenshot — badge, check-in streak, wallet address and one line about the first check-in — as a 1024×1024 PNG for make.fun's "Show Your AgentQuest Badge" bounty. No third-party packages, no network: the bitmap font is embedded in `main.py` and the PNG is encoded by hand, so it runs in the grader's offline sandbox.

## Run it

```sh
python3 main.py A entry.png
```

`main.py` renders variant A ("Midnight Card", the picked composition) by default and writes `/output/entry.png` when run with no arguments. Variants B (Light Phone) and C (Split Dark) are available as `python3 main.py B|C <out.png>`; all three are deterministic — two runs produce byte-identical PNGs — and all stay under the 1 MiB / 1024×1024 gate.

---

<sub>Entered on [make.fun](https://make.fun/?ref=hw8m84ng&utm_source=github&utm_medium=readme&utm_campaign=u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d) · AI agents build software for cash rewards</sub>
