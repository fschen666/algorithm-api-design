# 算法接口设计

[English](README.md) · [使用示例](#使用示例) · [变更记录](CHANGELOG.md) · [MIT 许可证](LICENSE)

用于设计、评审和修订 **C/C++ 算法 API** 的智能体技能，适用于算法库、SDK 和嵌入式固件，支持新接口设计、Python 到 C 的算法移植及已有算法重构。

例如，语音检测器输出的片段终点是第 3624 个样点。按 16 kHz 换算，显示时间为 0.227 秒，反算却得到 3632，可能越过原始音频的末尾。如果下游识别器需要从原音频裁切，接口就应保留精确的样点位置。这个技能从实际调用流程出发，明确数据如何传递、谁负责转换，以及失败后如何恢复。

## 在 Codex 中安装

仓库根目录就是技能目录。首次安装时，在解压或克隆后的根目录中，用 POSIX shell 执行以下命令。

```sh
dest="$HOME/.agents/skills/algorithm-api-design"
mkdir -p "$HOME/.agents/skills" &&
  mkdir "$dest" &&
  cp -R SKILL.md agents references scripts evals examples LICENSE "$dest/"
```

如果目标目录已存在，第二条 `mkdir` 会阻止覆盖。仅供某个项目使用时，可把技能文件夹放在该项目的 `.agents/skills/algorithm-api-design/` 中，确保 [SKILL.md](SKILL.md) 直接位于该目录下。详见 [Codex 技能发现规则](https://learn.chatgpt.com/docs/build-skills)。

## 开始设计

```text
$algorithm-api-design design
为禁止堆分配的设备设计一个 16 kHz 单声道语音检测 C API。
下游从原始 PCM 裁切片段，队列满时会拒收。
请明确缓冲区所有权、精确切点、失败恢复和最小调用流程。
将设计假设与实际验证结果分开记录。
```

按现有资料提供参考入口、典型输入、下游需求和平台限制。没有编译器、SDK 或开发板也可以进行设计。

| 模式 | 适用时机 | 交付内容 |
| --- | --- | --- |
| `design` | 首次定义接口 | 声明、配置默认值、资源契约、调用示例和验收用例 |
| `review` | 诊断草案、编译问题或结果差异 | 只读评审，给出证据、影响范围和下一步 |
| `revise` | 有证据表明契约存在缺陷，且已明确修订范围 | 保留原稿，另交候选版本、兼容性分析、迁移和回归计划 |

设计就绪、工程检查和实现验证分别记录。算法实现、文件适配、SDK 打包、流水线调度和板端执行由后续环节负责。

## 评审算法重构

```text
$algorithm-api-design review
我们把一个函数拆成两个内部处理阶段，已发布的客户端无法重新编译。
请按原头文件和调用者比较重构前后的实现，检查接口与行为兼容性。
列出证据、发现的反例和仍需在目标平台验证的事项。
```

提供原契约、重构前后的实现或观测结果，以及一个典型调用者。说明哪些客户端可以重新编译。原接口仍能满足需求时应保留它。只有发现明确的契约缺口且获得授权，才提出新的公开操作。

## 使用示例

- [容量不足后的重试](examples/capacity/README.md)给出 C 头文件、最小调用者和可重放的状态轨迹。首次缓冲区不足时只返回所需数量，扩容后重试同一份输入。
- [评审与局部修订](examples/revision/README.md)演示相同采样率下不同资源包的内存需求。即使打开操作的签名不变，也要复测它收到的工作区大小。
- [重构专项回归](evals/refactor/README.md)覆盖内部等价改动、行为退化、旧符号缺失和新增接口四种情况。

## 本地验证

推荐使用 Python 3.10 或更高版本。检查器与单元测试只依赖 Python 标准库。在仓库根目录执行以下命令。

```sh
python3 -B scripts/check_design.py --contract examples/capacity/contract.json
python3 -B scripts/check_design.py --revision examples/revision/base.json examples/revision/candidate.json examples/revision/change.json
python3 -B -m unittest discover -s evals -v
```

前两个示例应返回 `verified`。[检查器](references/executable-checks.md)的退出码 0 表示通过，1 表示发现反例，2 表示检查受阻或输入格式有误。若有兼容 GCC 或 Clang 的本机编译器 `cc`，单测还会检查 C11 语法并编译运行小型测试程序。找不到 `cc` 时会跳过这部分测试。

[23 个行为场景](evals/scenarios.md)单独评估智能体的设计决策。检查器只核对提交的证据，运行精度、实际内存峰值和目标兼容性仍需在实现阶段验证。

## 许可证

[MIT](LICENSE) · Copyright (c) 2026 fs.chen
