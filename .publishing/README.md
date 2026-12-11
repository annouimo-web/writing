# 写作与发布

Writing 保存原稿；提交不触发部署。网站构建读取 main 的最新内容。仓库公开，未发表不等于保密。

文章标题取文件名，分类取顶层目录（随笔、研究、社会、个人经历）。普通文章无需 Front Matter。决定发表时填写：

```yaml
---
publish: true
date: 2026-12-11
slug: free-learning
---
```

仅允许这三个属性；publish 必须是未加引号的布尔值，date 是有效的 YYYY-MM-DD 日期，slug 是小写字母、数字与连字符（最多六段），同一分类下不得重复。未填写 publish 或为 false 不发表。已发表文章必须有 date 和 slug；改标题时直接改文件名，保留 slug 和分类即可保持地址。

## 本地一次性设置（在 Writing 根目录）

```sh
python3 -m venv .publishing/.venv
.publishing/.venv/bin/python -m pip install -r .publishing/requirements.txt
git config --local core.hooksPath .publishing/hooks
```

Hook 只读检查暂存区，汇总全部错误；缺少 slug 时输出可供 AI 使用的标题。修正后重新暂存。直接执行 `.publishing/hooks/pre-commit` 可手动检查。Website 在构建时再次校验。校验器与 Website 的受信任副本保持一致；网站不执行 Writing 的脚本。
