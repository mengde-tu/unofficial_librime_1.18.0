# unofficial_librime_1.18.0

面向 **Fedora 45 x86_64** 的 librime 1.18.0 非官方 RPM 打包，同时提供对照该版本编译的 Lua、Octagram 和水杉候选重排插件。这个仓库发布已经在 Fedora 45、KDE Plasma Wayland、Fcitx5 环境中安装使用的构建产物，不是 Rime 或 Fedora 官方软件源。

## 下载与安装

从 [Releases](https://github.com/mengde-tu/unofficial_librime_1.18.0/releases) 下载需要的 RPM。发布版本为 `1.18.0-1.local.fc45`，这些本地构建的 RPM 未签名。

| 包名 | 用途 |
|---|---|
| `librime` | 输入法核心，支持加载外部插件 |
| `librime-lua` | 雾凇拼音等方案使用的 Lua 处理器、翻译器和过滤器 |
| `librime-octagram` | 加载万象等 `.gram` 语法模型 |
| `librime-ime-lm` | 水杉 `chinese-ime-lm` 神经候选重排插件 |
| `librime-tools` | 部署和词典处理工具 |
| `librime-devel` | 头文件和开发配置 |

已有 Fcitx5 Rime 用户可先安装核心、Lua 和 Octagram。以下命令在下载目录执行：

```sh
sudo dnf install \
  ./librime-1.18.0-1.local.fc45.x86_64.rpm \
  ./librime-lua-1.18.0-1.local.fc45.x86_64.rpm \
  ./librime-octagram-1.18.0-1.local.fc45.x86_64.rpm
```

这些插件使用 librime 的内部接口，因此 RPM 对核心版本设有精确依赖。升级时应一起安装本次发布的配套插件。现有输入方案、万象模型和个人用户词库仍保存在 Rime 用户目录中，RPM 不包含或覆盖这些文件。

在 KDE Wayland 中，安装后通过“系统设置 → 虚拟键盘”重新选择 Fcitx 5，让 KWin 提供新的 Wayland 输入法连接。可以先选择“无”并应用，再选择 Fcitx 5 并应用。直接执行 `fcitx5 -rd` 会丢失 KWin 传入的专用连接。相关说明见 [Fcitx 官方文档](https://fcitx-im.org/wiki/Using_Fcitx_5_on_Wayland#KDE_Plasma)。

## 可选：水杉 4M INT8 重排

安装插件：

```sh
sudo dnf install ./librime-ime-lm-1.18.0-1.local.fc45.x86_64.rpm
```

从上游 [model-v1 发布页](https://github.com/metasequoiaime/chinese-ime-lm/releases/tag/model-v1) 下载约 4.5 MB 的 `sentence-model.safetensors`。这是已经量化的 4M INT8 模型；名称带 `desktop` 的文件是另一个更大的模型。把模型放入 Fcitx5 Rime 用户目录 `~/.local/share/fcitx5/rime/`。

在 `rime_ice.custom.yaml` 的现有 `patch` 中合并以下内容，然后重新部署；同一个 YAML 文件只保留一个 `patch`：

```yaml
patch:
  translator/max_sentences: 5
  engine/filters/+:
    - ime_lm_filter@ime_lm_filter
  ime_lm_filter/model: sentence-model.safetensors
```

这里显式指定过滤器命名空间，使 `ime_lm_filter/model` 对应到插件读取的配置。已有的万象 `grammar` 设置继续保留。插件在 Rime 已有候选中选择首选，不负责从拼音生成候选；对覆盖整个分段的可靠词典命中和用户词条，上游门控规则会保留原有首选。完整行为见 [上游插件说明](https://github.com/metasequoiaime/chinese-ime-lm/tree/main/integrations/rime)。

## 已完成的测试

打包阶段运行了 librime 的 CTest 测试，以及 `chinese-ime-lm-ffi` 的 11 项 Rust 单元和 ABI 测试，均通过。安装后确认 Fcitx5 加载 librime 1.18.0，恢复 KWin 管理的 Wayland 输入上下文，并实际确认中文输入正常。

另外，用同一份雾凇词库、万象模型和上游公开的 60 条整句用例，在独立测试目录中比较了以下配置：

| 配置 | 首选与参考答案完全一致 |
|---|---|
| librime 1.16.1，默认单条整句候选 | 51 / 60 |
| librime 1.18.0，默认单条整句候选 | 51 / 60 |
| librime 1.18.0，五条整句候选 | 49 / 60 |
| librime 1.18.0，五条整句候选＋4M INT8 重排 | 51 / 60 |

这个小样本说明重排链路可以工作，不能据此认定整体输入准确率已经提高。测试程序和汇总数据位于 [`tests/`](tests/)。另外，保留的 1.16.1 运行库已在独立目录中重新加载升级测试产生的词库，并完成候选生成和上屏测试。

## 重新构建

Release 同时提供源码 RPM 和 `librime-1.18.0-local.tar.gz`。源码包包含本次使用的 librime、Lua、Octagram、水杉源码和 librime 上游指定的 spdlog 源码。RPM spec 位于 [`packaging/librime.spec`](packaging/librime.spec)，没有修改这些组件的推理或组词逻辑。

安装构建依赖后，可以直接从源码 RPM 重建：

```sh
sudo dnf install rpm-build gcc-c++ cmake ninja-build boost-devel \
  yaml-cpp-devel marisa-devel leveldb-devel opencc-devel lua-devel \
  cargo rust gtest-devel
rpmbuild --rebuild librime-1.18.0-1.local.fc45.src.rpm
```

Rust 构建需要下载 Cargo 依赖。当前 RPM spec 使用六个并行编译任务，并在生成 RPM 前运行测试。这里只验证了 Fedora 45 x86_64，不将这些二进制包视为其他发行版的通用安装包。

## 回退

升级前保留原版本的核心与插件 RPM。如果需要从本次版本回退到原有 1.16.1，可以一起降级核心、Lua 和 Octagram，并让 DNF 移除依赖 1.18.0 的重排插件：

```sh
sudo dnf downgrade --allowerasing \
  ./librime-1.16.1-4.fc45.x86_64.rpm \
  ./librime-lua-1.16.1-4.fc45.x86_64.rpm \
  ./librime-octagram-1.16.1-4.fc45.x86_64.rpm
```

恢复升级前的方案补丁，移除水杉过滤器配置，然后通过 KWin 重新启动 Fcitx5。保留当前用户词库可以继续使用升级后学到的个人词条。此仓库不发布个人配置、用户词库或个人回退备份。

## 来源与许可证

本仓库新增的打包文件、测试程序和说明采用 MIT 许可证。上游组件保留各自许可证，不能将本仓库的 MIT 许可证理解为对整个源码包重新授权。

- [librime 1.18.0](https://github.com/rime/librime/releases/tag/1.18.0)：BSD-3-Clause。
- [librime-lua](https://github.com/hchunhui/librime-lua) 和 [librime-octagram](https://github.com/lotem/librime-octagram)：BSD-3-Clause。
- [spdlog](https://github.com/gabime/spdlog) 及其内置 fmt：MIT。
- [chinese-ime-lm 的推理库和 Rime 插件](https://github.com/metasequoiaime/chinese-ime-lm)：Apache-2.0；该项目其他目录仍按其上游许可证分发。

相关许可文本放在 [`licenses/`](licenses/) 中，完整上游源码随源码包提供。语法模型和神经模型权重不包含在本次 Release 附件中，应从各自上游获取。
