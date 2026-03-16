# hexo-free-ai-summary

[English](./README.md) | 中文

![hexo-free-ai-summary preview](./assets/preview-card.svg)

一个会在 `hexo generate` 前自动为文章生成 AI 概要的 Hexo 插件。

## 特性

- 通过 Hexo 的 `before_generate` 自动运行
- 默认只处理缺少目标字段的文章
- 支持写入 `description` 或其他 front matter 字段
- 支持单段或双段简介风格
- 兼容 OpenAI 风格的 Chat Completions API
- 支持从 GitHub 源码安装

## 环境要求

- Node.js 18+
- Python 3
- 一个可用的 Hexo 项目
- 一个兼容 OpenAI Chat Completions 的 API 服务

## 安装

当前版本通过 GitHub 安装：

```bash
npm install git+https://github.com/Crosery/hexo-free-ai-summary.git
```

或者：

```bash
npm install Crosery/hexo-free-ai-summary
```

## 配置

在 Hexo 项目的 `_config.yml` 中添加：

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

- `enable`：是否启用插件
- `api_key`：API Key
- `base_url`：兼容 OpenAI 的 Chat Completions 接口地址
- `model`：模型名
- `field`：写入的 front matter 字段，默认 `description`
- `posts_dir`：文章目录，默认 `source/_posts`
- `limit`：单次最多处理多少篇文章
- `force`：为 `true` 时覆盖已有摘要
- `two_paragraphs`：为 `true` 时生成两小段简介

## LongCat 配置

推荐使用 LongCat，原因是它接入简单，而且很适合博客摘要这类轻量生成场景。

示例配置：

```yml
free_ai_summary:
  enable: true
  api_key: "ak_xxxxxxxxxxxxxxxxx"
  base_url: "https://api.longcat.chat/openai/v1/chat/completions"
  model: "LongCat-Flash-Lite"
  field: description
  posts_dir: source/_posts
  limit: 50
  force: false
  two_paragraphs: true
```

也可以通过环境变量传 API Key：

```bash
export FREE_AI_SUMMARY_API_KEY="ak_xxxxxxxxxxxxxxxxx"
```

或者兼容旧变量名：

```bash
export LONGCAT_API_KEY="ak_xxxxxxxxxxxxxxxxx"
```

## 使用方式

插件会在 Hexo 生成前自动运行：

```bash
hexo g
```

在这些命令触发生成时也会自动运行：

```bash
hexo server
hexo d
```

## 输出结果

默认会写入：

- `description`
- `ai: true`

例如：

```yml
---
title: 示例文章
description: "这是一段自动生成的文章简介。"
ai: true
---
```

## 已验证范围

当前仓库已经验证过以下最小链路：

- 从 GitHub 安装
- 在标准 Hexo 项目中加载成功
- 能在 `hexo generate` 前触发执行

## 当前限制

- 需要 Python 3
- 摘要质量取决于所用模型和提示词
- API / 网络失败时，目前会记录错误日志并继续 Hexo 生成流程

## License

MIT
