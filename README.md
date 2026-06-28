# medical-report-reader

> 一个 [Claude Code](https://claude.com/claude-code) **Skill**：把医学报告（化验单、检验报告、出院记录、影像报告等）解读成人话，做纵向趋势追踪，并给出"该不该就医 / 带去问医生什么"的导向。
> A Claude Code **Skill** for reading medical reports in plain language, tracking trends over time, and guiding *when to see a doctor* — **not** for diagnosis.

---

## ⚠️ 免责声明 / Disclaimer

- 本 Skill **只做报告解读、趋势追踪与就医导向（导诊）**，**绝不提供诊断、处方或治疗方案**；任何医疗决定**一律以你的主治/专科医生为准**。
- 它被设计为**永不输出"你没事 / 不用管"**这类让人放松警惕的结论；不确定时一律偏保守、建议就医。但它仍是 AI，**可能出错**。
- 输出仅供参考，**不构成医疗建议**，作者与贡献者**不承担任何责任**，不提供任何担保（见 LICENSE 中的 "AS IS"）。
- 出现急症或持续/进行性症状，请**立即就医**，不要依赖任何软件。

*This skill only interprets reports and guides escalation; it never diagnoses or prescribes. It is designed to never tell you "you're fine." It can still be wrong. Not medical advice. No warranty. In an emergency, seek care immediately.*

---

## 它解决什么 / Why

普通家庭看不懂化验单，只能反复发给懂行的人代读。这个 Skill 把一套**在真实重病全程中验证有效**的读报告方法论固化下来，让任何 Claude Code 会话都能稳定地按这套打法工作。

核心信念：**读出数值是最容易的 20%；不出错地告诉人"严不严重、该怎么办"才是最难、也最致命的 80%。** 所以本 Skill 把**安全与诚实**放在第一位。

## 方法论要点 / Methodology

- **反幻觉**：报告里没有的数据绝不编造；看不清的标"未识别"。
- **证据分级**：每条结论标【报告实证 / 医学通识 / 推断 / 待医生确认】。
- **趋势与转折点**：多次报告纵向对比，识别持续恶化 / V 型 / 突变，找身体变差的转折点。
- **危险信号红线**：命中急症规则即强提示就医（规则优先，不只靠模型）。
- **分受众输出**：家属版 / 数据版 / 给医生的问诊清单。
- **永远收口于医生**：不诊断、不开药、绝不说"没事"。
- **统一排版导出**：自带样式表与跨平台 md→PDF 脚本，产出风格一致的 A4 报告。

## 安装 / Install

把本仓库放进你的 Claude Code 个人 skills 目录即可（新会话自动发现）：

```bash
# 个人级（所有项目可用）
git clone https://github.com/forestlii/medical-report-reader.git \
  ~/.claude/skills/medical-report-reader

# 或项目级：克隆/拷贝到 <你的项目>/.claude/skills/medical-report-reader
```

Windows（PowerShell）：

```powershell
git clone https://github.com/forestlii/medical-report-reader.git `
  "$env:USERPROFILE\.claude\skills\medical-report-reader"
```

装好后，对话里提到"帮我看看这张化验单 / 这几次结果对比 / 严不严重 / 要不要去看医生"，Skill 会自动触发。

## 导出 PDF / Export

```bash
pip install markdown          # 依赖
python scripts/md2pdf.py 报告_家属版.md           # 同名 PDF
python scripts/md2pdf.py *.md -d 输出目录/         # 批量
```

需要一个 Chromium 内核浏览器（Edge / Chrome / Chromium）。找不到时设环境变量 `MD2PDF_BROWSER` 指向其路径。

## 结构 / Layout

```
SKILL.md                    # 方法论主体（触发后加载）
assets/report.css           # 统一报告样式（字体/配色/A4版式）
scripts/md2pdf.py           # 跨平台 md → 样式化 PDF
references/output-format.md # 排版与导出规范
```

## 由来 / Origin

源于一次真实重病的全程 AI 辅助读报告经历，把其中验证有效的方法论沉淀下来。**所有示例均已去标识，不含任何可识别的个人信息。**

## License

[MIT](LICENSE) © 2026 forestlii
