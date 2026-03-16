# hexo-free-ai-summary

English | [中文](./README.zh-CN.md)

![hexo-free-ai-summary preview](./assets/preview-card.svg)

A Hexo plugin that generates AI summaries for posts automatically before `hexo generate`.

## Features

- Runs automatically in Hexo via `before_generate`
- Generates summaries only for posts that are missing the target field by default
- Writes to `description` or any custom front matter field
- Supports one-paragraph and two-paragraph summary styles
- Works with OpenAI-compatible Chat Completions APIs
- Supports GitHub source installation

## Requirements

- Node.js 18+
- Python 3
- A Hexo project
- An OpenAI-compatible API endpoint

## Installation

This project is currently installed from GitHub.

```bash
npm install git+https://github.com/Crosery/hexo-free-ai-summary.git
```

Or:

```bash
npm install Crosery/hexo-free-ai-summary
```

## Configuration

Add the following block to your Hexo `_config.yml`:

```yml
free_ai_summary:
  enable: true
  api_key: "your-api-key"
  base_url: "https://api.longcat.chat/openai/v1/chat/completions"
  model: "LongCat-Flash-Lite"
  field: description
  posts_dir: source/_posts
  limit: 50
  force: false
  two_paragraphs: true
```

### Options

- `enable`: enable or disable the plugin
- `api_key`: API key for your provider
- `base_url`: OpenAI-compatible Chat Completions endpoint
- `model`: model name
- `field`: front matter field to write to, default `description`
- `posts_dir`: post directory, default `source/_posts`
- `limit`: maximum number of posts to process in one run
- `force`: overwrite existing summaries when `true`
- `two_paragraphs`: generate two short paragraphs when `true`

## LongCat Configuration

LongCat is a recommended option for this plugin because it is easy to integrate and is well suited to lightweight blog summary generation.

Example configuration:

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

You can also provide the API key through environment variables:

```bash
export FREE_AI_SUMMARY_API_KEY="ak_xxxxxxxxxxxxxxxxx"
```

Or the legacy variable name:

```bash
export LONGCAT_API_KEY="ak_xxxxxxxxxxxxxxxxx"
```

## Usage

The plugin runs automatically before Hexo generation.

```bash
hexo g
```

It also runs when your workflow triggers generation indirectly, such as:

```bash
hexo server
hexo d
```

## Output

By default, the plugin writes:

- `description`
- `ai: true`

Example:

```yml
---
title: Example Post
description: "An automatically generated summary."
ai: true
---
```

## Tested Scope

The current repository has been verified for the following minimum path:

- install from GitHub source
- load in a standard Hexo project
- trigger during `hexo generate`

## Limitations

- Python 3 is required
- Summary quality depends on the configured model and prompt behavior
- API/network failures currently log an error and continue the Hexo generation process

## License

MIT
