---
name: ruanzhu-chenggao
description: 读取任意项目的真实源码并建立功能索引，再按软著模板生成与源码对应的说明书 Word、源程序 Word 和申请表字段。Use when the user asks for 软著、软件著作权、软著材料、说明书、源程序鉴别材料，或要把某个项目整理成可提交前修改的软著草稿。
---

# 软著成稿

先读源码，理清项目结构，生成索引；再根据索引生成源程序、说明书和申请表字段。不要根据用户已有的产品说明书、宣传页或旧手册来写功能。

## 安装后怎么用

用户给出项目路径后，按下面流程执行。脚本路径相对于本 `SKILL.md` 所在目录。

```bash
python3 -m pip install -r scripts/requirements.txt
```

## 必须遵守

- 功能、页面、操作步骤必须能在源码中找到对应文件。
- 软件全称以 `软件`、`系统` 或 `平台` 结尾。
- 说明书、源程序、申请表字段、截图中的软件名称和版本号保持一致。
- 跳过疑似含密钥、密码、Token、证书的源文件。
- 截图失败时在手册中留 `【待补截图：页面名】`，请用户自行粘贴，不要中断其余材料。
- 第一版只出 Word 和 Markdown，不出 PDF。

详细字段见 [references/requirements.md](references/requirements.md)，索引结构见 [references/index-schema.md](references/index-schema.md)，完整流程见 [references/workflow.md](references/workflow.md)。

## 工作流程

复制并跟踪：

```
- [ ] 1. 确认项目路径与输出目录
- [ ] 2. 扫描源码
- [ ] 3. 阅读源码并写出 index.json
- [ ] 4. 校验索引
- [ ] 5. 向用户确认申报信息
- [ ] 6. 按索引截图
- [ ] 7. 按索引写 manual.json 并生成说明书
- [ ] 8. 按索引生成源程序 Word
- [ ] 9. 生成申请表字段
- [ ] 10. 校验输出
```

### 1. 确认项目路径与输出目录

若用户未给出项目根路径，先问清楚。输出目录每次询问用户。然后：

```bash
python3 scripts/prepare_workdir.py <输出目录>
```

工作文件放在 `<输出目录>/work/`，截图放在 `<输出目录>/screenshots/`。

### 2. 扫描源码

```bash
python3 scripts/scan_project.py <项目根> -o <输出目录>/work/scan.json
```

只把扫描结果当作客观事实。`secretFiles` 不得进入源程序清单。

### 3. 阅读源码并写出 index.json

阅读 `scan.json`、入口文件、路由、页面、主要业务模块，写出 `<输出目录>/index.json`。

要求：

- 先根据源码归纳模块和功能，再写索引。
- `features[].files` 必须是真实存在的源文件。
- `screens` 来自真实路由、窗口或页面，而不是想象中的菜单。
- `sourcePlan.files` 只收自研源码，并尽量覆盖全部 `features[].files`。
- `runtime` 各字段满足字数要求。
- 可参考 [examples/index.example.json](examples/index.example.json)。

此阶段不要打开用户项目里已有的说明书来“对照着写”。若 README 或包名能提供软件名称线索，只用于提出待确认的名称草案。

### 4. 校验索引

```bash
python3 scripts/validate_index.py <输出目录>/index.json
```

失败则先改索引，再继续。

### 5. 向用户确认申报信息

根据扫描和索引，列出并请用户确认或补全：

- 软件全称
- 版本号
- 权利人
- 开发完成日期
- 发表状态
- 源程序文件清单
- 跳过的密钥文件

确认后写回 `index.json`，再运行一次 `validate_index.py`。

### 6. 按索引截图

按 `index.screens` 尝试启动项目并截取真实界面：

- Web：启动本地服务，按路由打开页面。
- 桌面：启动应用窗口。
- 移动端：在模拟器或设备中打开对应页面。

截图保存为 `<输出目录>/screenshots/<screenId>.png`，并把相对路径写回 `screens[].screenshot`。

启动失败、需要登录、没有图形界面时，保持 `screenshot` 为空。

### 7. 生成说明书 Word

根据索引撰写 `<输出目录>/work/manual.json`：

```json
{
  "intro": "系统介绍，需对应真实技术栈和业务目标",
  "network": "网络环境要求",
  "functions": "500到1300字的主要功能，覆盖 index.features 中的全部功能",
  "techFeatures": ["特点1", "特点2"],
  "install": "安装过程",
  "commonOps": "启动与常用操作",
  "operations": [
    {
      "featureId": "login",
      "title": "系统登录",
      "steps": [
        {
          "title": "进入登录页",
          "text": "打开系统后进入登录界面。",
          "screenId": "login",
          "caption": "系统登录界面"
        }
      ]
    }
  ]
}
```

`operations` 必须覆盖 `index.features`。`functions` 必须 500—1300 字。然后：

```bash
python3 scripts/render_manual_docx.py <输出目录>/index.json <输出目录>/work/manual.json \
  -o <输出目录>/<软件全称>说明书.docx \
  --screenshots <输出目录>
```

说明书章节对齐用户提供的说明书模板：封面、简介、安装环境、功能及技术特点、安装过程、常用操作、应用系统操作。

### 8. 生成源程序 Word

```bash
python3 scripts/extract_source.py <输出目录>/index.json -o <输出目录>/work/source-pages.json
python3 scripts/render_source_docx.py <输出目录>/index.json <输出目录>/work/source-pages.json \
  -o <输出目录>/<软件全称>源程序.docx
```

源程序页眉使用模板风格：软件名称+版本号，右上角页码；每页不少于 50 行。不足 60 页全部提交，否则取前 30 页和后 30 页。

### 9. 生成申请表字段

```bash
python3 scripts/render_form_fields.py <输出目录>/index.json <输出目录>/work/manual.json \
  -o <输出目录>/申请表字段.md
```

### 10. 校验输出

```bash
python3 scripts/validate_outputs.py <输出目录>
```

向用户交付：

- `<软件全称>说明书.docx`
- `<软件全称>源程序.docx`
- `申请表字段.md`
- `index.json`
- `screenshots/`（含未截到图的待补说明）

## 失败处理

- 索引校验失败：回到第 3 步，补上缺失的源码对应关系。
- 申请表字数不符：改 `runtime` 或 `manual.functions` 后重跑第 7、9 步。
- 截图失败：保留占位，继续生成 Word。
