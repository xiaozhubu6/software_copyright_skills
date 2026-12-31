# 项目索引 schema

索引是后续生成源程序、说明书、申请表字段的唯一依据。先读源码、理清结构，再写索引；不要根据用户已有说明书反推功能。

文件建议路径：`<工作目录>/index.json`

## 顶层字段

```json
{
  "software": {},
  "project": {},
  "modules": [],
  "features": [],
  "screens": [],
  "sourcePlan": {},
  "runtime": {},
  "evidenceNotes": []
}
```

## software

用户确认后的申报信息。

| 字段 | 说明 |
| --- | --- |
| fullName | 软件全称，以软件/系统/平台结尾 |
| shortName | 简称，可空 |
| version | 版本号，如 V1.0 |
| owner | 权利人，可空 |
| finishDate | 开发完成日期，可空 |
| publishStatus | 已发表 / 未发表，可空 |

## project

扫描得到的客观事实。

| 字段 | 说明 |
| --- | --- |
| root | 项目根路径 |
| type | web / desktop / mobile / cli / mixed / unknown |
| languages | 编程语言列表 |
| frameworks | 框架列表 |
| manifests | package.json、pom.xml 等 |
| entryHints | 入口文件或启动命令线索 |

## modules

按源码目录或业务边界划分。

```json
{
  "id": "auth",
  "name": "登录认证",
  "paths": ["src/auth"],
  "responsibility": "处理用户登录与会话"
}
```

## features

每个功能必须能在源码中找到对应文件。说明书只能写这里出现的功能。`symbols` 必须真实出现在 `files` 中，用来证明该功能在代码里存在。

```json
{
  "id": "login",
  "name": "系统登录",
  "moduleId": "auth",
  "summary": "用户输入账号密码后进入系统",
  "files": ["src/pages/Login.tsx", "src/api/auth.ts"],
  "symbols": ["LoginPage", "login"],
  "screenIds": ["login"]
}
```

## screens

供截图和手册第 6 章使用。

```json
{
  "id": "login",
  "name": "系统登录界面",
  "featureId": "login",
  "route": "/login",
  "howToOpen": "启动后访问 /login",
  "screenshot": "screenshots/login.png"
}
```

`screenshot` 可空。截不到图时保持为空，手册留占位。`howToOpen` 必须写清从哪里进入该页面。每个主要功能都应有对应页面，便于说明书按步骤截图和走通。

## sourcePlan

```json
{
  "files": ["src/main.ts", "src/pages/Login.tsx"],
  "skippedSecretFiles": [".env", "config/credentials.json"],
  "excludedDirs": ["node_modules", "dist"],
  "totalLines": 3200
}
```

`files` 必须是自研源码，按希望出现在鉴别材料中的顺序排列。含密钥的文件只记录到 `skippedSecretFiles`，不得进入 `files`。

## runtime

```json
{
  "devHardware": "Intel i7 / 16GB / 512GB",
  "runHardware": "Intel i5 / 8GB / 256GB",
  "devOs": "macOS 14",
  "devTools": "VS Code、Node.js 20",
  "runOs": "Windows 10 或 macOS 12 以上",
  "supportSoftware": "Chrome 120、Node.js 20",
  "languages": "TypeScript、JavaScript",
  "purpose": "集中管理项目资料",
  "industry": "软件开发",
  "techFeatures": "前后端分离，模块化页面路由",
  "startCommand": "npm run dev",
  "urls": ["http://localhost:5173"]
}
```

申请表短字段必须落在字数区间内。`purpose`、`industry`、`techFeatures` 同样受限。

## evidenceNotes

记录推断依据，例如“登录功能对应 `src/pages/Login.tsx` 的 LoginPage”。
