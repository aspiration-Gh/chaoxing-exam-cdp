# chaoxing-exam-cdp

用 **Edge DevTools Protocol（CDP）** 在页面里直接操作「学习通 / 超星 exam-ans」自测题：读题、勾选、交卷、抓「查看试卷详情」，最后汇总成 Word 题库。
不再逐题点鼠标，一套 20-40 题的卷子从几分钟降到十几秒。

> 仅用于**练习/自测卷**（不计成绩、可重看答案的卷子）。不要用于计分考试；滑块验证码必须人工完成。
> 题目内容归原课程/平台所有，本项目只提供工具脚本。

## 原理

1. 给 Edge 开启用户级策略 `RemoteDebuggingAllowed=1`（`start.cmd` 自动做，可逆），用 `--remote-debugging-port=9222` 启动。
2. 复用浏览器里**已登录**的会话，`scripts/cdp.py` 通过 WebSocket 调 CDP 的 `Runtime.evaluate`，在页面内执行 JS：
   - 读：`.questionLi` → 题干/选项/我的答案/判错标记
   - 写：点 `.answerBg` → 校验 `check_answer` 类 → 点「下一题」
   - 交卷：`finalSubmit()` → `finalSubmit(1)`
   - 抓详情：`reVersionPaperMarkContentNew` 页面 DOM
3. 抽出的 JSON → `make_data.py` → `build_compact.py` 生成 Word。

## 前置条件

- Windows + Microsoft Edge（版本 120+）
- Python 3.9+，`pip install websocket-client python-docx`
- 已在 Edge 里登录对应学习通账号（建议手动登录一次，别用强制结束进程，会话 cookie 会丢）

## 快速开始

```text
1) 双击 start.cmd          # 装依赖 + 设策略 + 带调试端口启动 Edge
2) 在打开的 Edge 里登录、进入课程 → 打开「考试列表」页面
3) 复制 config.example.json 为 config.json，填 courseId / classId / cpi
   （从考试页地址栏 examnotes?courseId=...&classId=...&cpi=... 抄）
4) 执行整个流程（见下）
```

## 单套流程（5 步）

```bat
python scripts\cdp.py list                     :: 确认 9222 端口/标签页可见
python scripts\enter_exam.py 11123456          :: 进考试；若输出 CAPTCHA 请在 Edge 里手动拖滑块
python scripts\extract_exam.py ch12            :: 切整卷预览，题目存 ch12_raw.json 并打印
:: 自己写答案文件 ans_ch12.json  {"1":"B","2":"AC",...}
python scripts\answer_exam.py ans_ch12.json    :: 逐题勾选 + 回读校验
python scripts\submit_exam.py ch12             :: 交卷 + 打开查看详情 + 存 ch12_review.json + 关掉考试标签
python scripts\make_data.py                    :: review → data/NN-xxx.json（在 make_data.py 里改 conv(...) 调用）
python scripts\build_compact.py out.docx       :: 生成 Word（题干 + 全部选项，正确项标红加粗）
```

`build_docx.py` 是详细版（含我的答案、错因），`build_compact.py` 是含选项精简版。

## 需要接入大模型吗？

**不需要。** 用户侧的脚本全部是确定性的本地代码，不调任何 API、不要 key、不联网（只访问你的学习通网页而已）：

| 环节 | 实现 | 要不要模型 |
|---|---|---|
| 进考试 / 读题 / 勾选 / 交卷 / 抓查看详情 | `cdp.py` 走 Edge 调试端口在页面里执行 JS | 否 |
| 填答案 | 读一份手写的答案 JSON（`{"1":"B","2":"AC"}`） | 否 |
| 生成 Word | `make_data.py` + `build_compact.py` 读 JSON 出 docx | 否 |

唯一用到模型的是**写答案**那一步：`extract_exam.py` 产出的 `chN_raw.json` 是干净的题目 JSON，你可以

- 自己对着题写答案：`ans_chN.json = {"1":"B","2":"AC","3":"ABCD",...}`，值为选项字母（多选直接连写，判断题写 `A`/`B`）；然后跑 `answer_exam.py ans_chN.json`。
- 或者把它交给任意大模型（本地 / 在线都行）让它生成同样的 `ans_chN.json`——那是可选的加速手段，不是脚本运行的前置条件。

所以：**不接模型也能完整跑通**（人工填答案）；接了模型只是把「写 ans json」这一步自动化。

## 脚本清单

| 文件 | 作用 |
|---|---|
| `cdp.py` | 极简 CDP 客户端：`list` / `newtab` / `nav` / `eval` |
| `enter_exam.py` | examnotes → 同意 → 进入考试 → 确认；识别滑块拦截 |
| `extract_exam.py` | `topreview()` 后抽全部题干/选项 |
| `answer_exam.py` | 按 JSON 逐题勾选并校验、翻页 |
| `submit_exam.py` | 交卷 → 查看详情 → 抓 review json → 清理标签页 |
| `make_data.py` | review → 章节数据 json（支持 fixes/notes 校正错题） |
| `build_compact.py` / `build_docx.py` | 生成 Word |

## 已知限制

- **滑块验证码**是随机弹的，脚本检测到就停，需要人在 Edge 里手动拖。**不计划做自动绕过**（那是绕过人机校验）。
- 「查看详情」页 Ctrl+A/C 拷不尽剪贴板，所以走 DOM 读取。
- 含「以上都对」的选项时，是否把 D 计入要看系统判定，不同卷子不统一；脚本会把判错结果回填到 review。
- 判断题在部分卷子会被系统整批判错（疑似题库判定口径），`make_data.py` 里对 对/错 字符做了保留处理。
- 只针对「学习通 / exam-ans」这一套页面结构（2026 版），平台改版后选择器需要更新。

## 未来发展

- 多套卷子合并导出、按章生成错题本
- 生成脚本自动挑选答案（人工审核后提交）
- macOS / Linux 适配（Chromium/Chrome 同接口，主要改启动参数）
- 从考试列表页自动读 examId，免手抄

## 免责声明

本项目仅用于个人学习整理：在允许的练习/自测场景抓取自己做过的题目。请遵守课程平台规则与学术诚信，不要用于考试作弊或绕过人机验证。

MIT License
