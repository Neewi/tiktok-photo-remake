# TikTok 爆款图文复刻

面向美国市场，把参考轮播改编成自有平板套装图文。默认出一套高还原版和三套变体，每套张数与参考一致，所有图片为 1080 × 1920。仓库自带 9 个型号和共用配件素材。

## 运营怎么用

1. 将团队的 GitHub 仓库克隆到本机。在 Codex 桌面版打开克隆后的**项目根目录**，或从该目录启动 Codex CLI。
2. 在同一个 Codex 对话里上传按顺序的参考图片，或贴上 TikTok 原帖链接。发下面的指令即可。

   > 用 $tiktok-photo-remake，照这套参考图文做我们的美国站平板套装。出一套高还原版和三套变体。

   运营也可以加上“用 P30”“只出一套”“先审逐页方案”。没写型号或型号不明确时用 T10P。

3. 从项目的 `output/` 打开预览，核对后取图和发布文案。涉及价格或折扣时，在对话里确认本次具体数值后继续。

Codex 会在项目内发现 [图文复刻 Skill](.agents/skills/tiktok-photo-remake/SKILL.md)。完整出图需要具有生图和参考图编辑能力的 Codex 会话，例如启用了 ImageGen 的 Codex 桌面版。可选的文件检查脚本使用 Python 3，且只有标准库依赖。项目本身不要求额外配置 API 密钥。 [Codex 项目级 Skills 官方说明](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)

## 仓库维护

将此目录的内容放到仓库根目录，提交隐藏的 `.agents/`。如果先下载了打包 ZIP，解压后以能直接看到 `README.md` 和 `.agents/` 的目录为仓库根目录。原始参考、临时生成内容和运行输出可放在 `input/`、`work/`、`output/`，这些目录已排除在 Git 提交之外。

产品位于 [Skill 随附素材](.agents/skills/tiktok-photo-remake/assets/products)。新增型号或更换实图后，同步更新 [产品实图索引](.agents/skills/tiktok-photo-remake/references/products.md)。团队内部的产品素材适合放在仅团队成员可访问的仓库。
