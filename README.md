# 软著成稿

<p align="center">
  <img src="logo.svg" alt="软著成稿" width="96" height="96" />
</p>

软著成稿读取任意项目的真实代码和界面，按模板生成与源码对应的说明书、源程序 Word 和申请表字段，解决手工整理软著材料费时、版式不统一、文档和代码对不上的问题。

## 安装

需要本机已安装 Node.js 和 Python 3。

```bash
npx skills add xiaozhubu6/software_copyright_skills -g
```

只装到当前项目：

```bash
npx skills add xiaozhubu6/software_copyright_skills
```

安装脚本依赖：

```bash
python3 -m pip install -r scripts/requirements.txt
```

如果是从本仓库直接使用，进入仓库根目录执行上面的 pip 命令即可。

## 使用说明

安装后，在任意项目里对 Agent 说：

```text
给这个项目生成软著材料
```

也可以指定路径和输出目录：

```text
给 /path/to/project 生成软著材料，输出到 /path/to/output
```

Agent 会按下面顺序执行：

1. 扫描项目源码，排除依赖、构建产物和第三方库。
2. 阅读入口、界面和业务模块，写出 `index.json` 功能索引。
3. 校验每个功能都能对应到真实源文件，并且索引中的符号能在源码里找到。
4. 请你确认软件全称、版本号、权利人、完成日期和发表状态。
5. 按各主要功能的操作路径启动项目并截图；截不到图时，说明书里留 `【待补截图：页面名】`，由你自行粘贴。
6. 按索引把每个主要功能写成可走通的操作步骤，校验通过后再生成说明书 Word、源程序 Word 和申请表字段。

不会根据项目里已有的产品说明书、宣传页或旧手册来编写功能。功能说明必须能在源码和真实界面中找到依据。说明书要写成外人可按步骤走通主要功能，并且这些功能在代码里确实存在。

### 你需要确认的信息

生成前请准备或当场确认：

- 软件全称，必须以 `软件`、`系统` 或 `平台` 结尾
- 版本号，例如 `V1.0`
- 权利人
- 开发完成日期
- 发表状态
- 本次材料输出目录

### 输出文件

一次完整生成后，输出目录里通常有：

| 文件 | 说明 |
| --- | --- |
| `index.json` | 功能、页面、源程序与源码的对应关系 |
| `<软件全称>说明书.docx` | 按 `说明书-模板.doc` 生成的用户手册，含封面、自动目录、编号标题和截图或占位 |
| `<软件全称>源程序.docx` | 直接套用 `template.docx` 的源程序鉴别材料，正文无空行 |
| `申请表字段.md` | 申请表字段草稿，并核对字数 |
| `screenshots/` | 实际截到的界面图 |

第一版先出 Word，便于修改后再导出 PDF。

### 本地手动跑脚本

不通过 Agent、只想检查扫描结果时：

```bash
python3 scripts/scan_project.py /path/to/project -o /tmp/scan.json
python3 scripts/validate_index.py /path/to/output/index.json
python3 scripts/validate_manual.py /path/to/output/index.json /path/to/output/work/manual.json
python3 scripts/validate_outputs.py /path/to/output
```

## 工作原则

- 先读源码，再建索引，再按索引生成材料。
- 说明书中的功能、操作和截图必须对应索引中的真实页面。
- 外人应能按说明书走通软件的主要功能，并且这些功能在代码里确实存在。每个主要功能至少写出进入、操作和结果三步。
- 源程序只收录自研代码；疑似含密钥、密码、Token、证书的文件会跳过。
- 软件名称、版本号在说明书、源程序和申请表字段中保持一致。
- 说明书按 `说明书-模板.doc` 的封面、章节编号、页眉和字号生成，并插入自动目录。
- 说明书页眉文字居中，页码从正文开始并靠右。
- 源程序直接套用 `template.docx`，抽取时去掉空行，不用空行凑页。
- 源程序不足 60 页时全部提交；超过 60 页时取连续前 30 页和后 30 页，每页不少于 50 行。

## 模板

- `说明书-模板.doc` / `templates/original/manual.doc`：说明书封面、编号标题和页眉模板
- `template.docx` / `templates/original/source.docx`：源程序页眉页码和行距模板
- `templates/original/requirements.docx`：申请字段与命名要求

## 仓库结构

```text
SKILL.md                 Agent 执行说明
scripts/                 扫描、校验、抽取源程序、渲染 Word
references/              申请要求、索引结构、说明书写法和流程
templates/               说明书和源程序模板
examples/index.example.json  索引示例
```
