# hexo-free-ai-summary

![hexo-free-ai-summary preview](./assets/preview-card.svg)

一个会在 `hexo generate` 前自动为文章生成 AI 概要的 Hexo 插件。

它适合这样的场景：
- 你想在每篇文章开头自动补一段简介
- 你不想每次手动跑脚本
- 你希望 `hexo g` / `hexo server` / `hexo d` 时自动检查缺失摘要

## 特性

- Hexo 插件形式，随 `hexo generate` 自动运行
- 默认跳过已有摘要，避免重复消耗
- 支持写入 `description` 或其他 front matter 字段
- 支持强制重生成
- 支持一段式导语或两段式导语
- 兼容 OpenAI 风格 Chat Completions API
- 已按 GitHub 安装方式做过最小 Hexo 项目验证：插件可安装、可加载、会在 `generate` 前触发

## 推荐模型 / API

推荐使用 **LongCat**。

原因：
- 接口兼容 OpenAI 风格，接入简单
- 当前很适合个人博客摘要这类轻量生成场景
- 对很多个人用户来说成本低，甚至可以接近免费使用

当然，你也可以换成其他兼容 OpenAI Chat Completions 的服务。

---

## 安装

当前版本**优先使用 GitHub 安装**，因为仓库已开源，但还没有发布到 npm registry。

在你的 Hexo 博客根目录执行：

```bash
npm install git+https://github.com/Crosery/hexo-free-ai-summary.git
```

或者：

```bash
npm install Crosery/hexo-free-ai-summary
```

如果你的环境里没有 Python 3，请先安装 Python 3。

> 说明：当前版本内部会调用 Python 脚本，所以需要本机可用的 `python3`。

你也可以先复制仓库里的示例配置：

```bash
cp node_modules/hexo-free-ai-summary/example.config.yml ./free-ai-summary.example.yml
```

---

## 基础配置

在博客根目录的 `_config.yml` 里添加：

```yml
free_ai_summary:
  enable: true
  api_key: "你的 API Key"
  base_url: "https://api.longcat.chat/openai/v1/chat/completions"
  model: "LongCat-Flash-Lite"
  field: description
  posts_dir: source/_posts
  limit: 50
  force: false
  two_paragraphs: true
```

### 配置项说明

- `enable`: 是否启用插件
- `api_key`: API Key
- `base_url`: OpenAI Chat Completions 兼容接口地址
- `model`: 模型名
- `field`: 写入的 front matter 字段，默认 `description`
- `posts_dir`: 文章目录，默认 `source/_posts`
- `limit`: 单次最多处理多少篇文章
- `force`: 是否强制重生成已有摘要
- `two_paragraphs`: 是否输出两段式简介

---

## 如何配置 API

### 方案 1：直接写到 `_config.yml`

```yml
free_ai_summary:
  enable: true
  api_key: "ak_xxxxxxxxxxxxxxxxx"
  base_url: "https://api.longcat.chat/openai/v1/chat/completions"
  model: "LongCat-Flash-Lite"
  field: description
  limit: 50
  force: false
  two_paragraphs: true
```

### 方案 2：使用环境变量（更推荐）

```bash
export FREE_AI_SUMMARY_API_KEY="ak_xxxxxxxxxxxxxxxxx"
```

或者兼容旧变量名：

```bash
export LONGCAT_API_KEY="ak_xxxxxxxxxxxxxxxxx"
```

此时 `_config.yml` 可以不写 `api_key`。

---

## 如何配置 LongCat

下面是一份可直接使用的 LongCat 配置：

```yml
free_ai_summary:
  enable: true
  base_url: "https://api.longcat.chat/openai/v1/chat/completions"
  model: "LongCat-Flash-Lite"
  field: description
  posts_dir: source/_posts
  limit: 50
  force: false
  two_paragraphs: true
```

然后在 shell 里导出 API Key：

```bash
export FREE_AI_SUMMARY_API_KEY="ak_xxxxxxxxxxxxxxxxx"
```

---

## 怎么使用

### 生成站点时自动触发

```bash
hexo g
```

### 本地预览时自动触发

```bash
hexo server
```

### 部署时自动触发（前提是你的 deploy 流程里会 generate）

```bash
hexo d
```

插件会在生成前：
1. 扫描文章目录
2. 检查哪些文章缺少摘要字段
3. 自动调用模型生成简介
4. 写回 front matter
5. 再继续 Hexo 的生成流程

---

## 输出效果

默认会：
- 写入 `description`
- 额外写入 `ai: true`

例如：

```yml
---
title: 示例文章
description: "这是一段自动生成的文章简介。"
ai: true
---
```

---

## 强制重生成

如果你把配置改成：

```yml
free_ai_summary:
  force: true
```

那么插件会覆盖已有摘要。

建议平时保持：

```yml
force: false
```

避免重复消耗。

---

## 常见问题

### 1. 为什么没有生成？

先检查：
- `api_key` 是否配置正确
- `base_url` 是否可访问
- `model` 是否正确
- 机器上是否安装了 `python3`

### 2. 为什么会跳过文章？

因为默认会跳过已经有 `description` 的文章。

### 3. 可以换成别的模型吗？

可以，只要它兼容 OpenAI Chat Completions API。

### 4. 可以不用 `description` 吗？

可以，把 `field` 改成你自己的 front matter 字段名。

---

## 开发说明

当前版本的设计目标是：

- 先简单可用
- 先把自动生成链路跑通
- 优先适配博客摘要场景

后续可以继续扩展：
- 更多摘要风格
- 更细粒度的文章筛选
- npm 正式发布流程
- 多 provider 示例配置

---

## License

MIT
