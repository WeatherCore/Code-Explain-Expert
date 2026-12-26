# Description

## 中文版

Code Explain Expert 是一套以客户项目零污染为最高原则的 AI 代码解读流水线，在不改源码的前提下为大型工程生成可读性产物。它通过确认护栏、骨架提取、逐文件精读清单、可选 README/Description 与逐行密度注释五阶段工作，清单 14 项机器验收，注释校验含字符串改动（Python docstring 除外），写入前必先确认待改清单。工程由 extract_skeleton.py、fetch_sources.py 等五个 Python 脚本构成，约束 git 只读、中间产物落 skill 目录、源码不出本机，兼容 14 种主流语言。适合重视代码安全与可追溯性的团队，用于接手、复盘、交接与审计。

## English

Code Explain Expert is an AI pipeline that turns large codebases into readable documentation without touching source logic. Five stages—write confirmation, skeleton extraction, a self-contained study checklist, optional README/Description, and intent-level comments—append only after explicit confirmation. Its checklist is verified by 14 machine checks, and comment verification covers string-literal changes (Python docstrings excepted); five Python scripts enforce git-read-only, keep intermediate files inside the skill's own .work/ directory, and never upload source code, supporting 14 mainstream languages. Built for teams that care about code safety and traceability, it fits onboarding, review, handover, and audit workflows.
