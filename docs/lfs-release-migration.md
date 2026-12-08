> 赛后说明：本文保留比赛阶段的恢复方法。大型旧归档未全部恢复为在线附件，离线原件也已按用户要求删除；当前在线维护范围与可用资源见 [清理说明](lfs-cleanup/README.md)。

# 从 Release 恢复原始资源

运行资源已增加 Release 附件来源。文件格式和原字节保持不变；ZIP 内使用
`objects/<SHA-256>` 保存原件，`lfs-release-manifest-v2.json` 将每个对象关联到
原仓库路径、字节数和校验值。原实验输入、模型、阈值、任务与结果身份不变。

本批来源源码为 `a0640ade000fd2e418c54361746b27f50bcb3229`，保存 8,897 个
唯一对象。快速开始所需的 1,147 个路径已全部从真实 ZIP 恢复并逐 SHA-256
复核。另有 176 个对象仍待迁移，主要为完整实验 TAR、V6 影片与原始数据；
它们在清单中明确标记，不能把本批当成全部 LFS 已迁移或已释放存储。

Release 地址：

```text
https://github.com/codezzzsleep/next-zenith-beforestep/releases/tag/lfs-archive-20261122
```

## 快速开始

克隆时跳过 LFS 自动下载，再从 Release 恢复与原快速开始相同的资源范围：

```bash
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 https://github.com/codezzzsleep/next-zenith-beforestep.git
cd next-zenith-beforestep
python3 ops/restore_release_assets.py --preset quickstart
./setup.sh
MUJOCO_GL=egl .venv/bin/python ops/quickstart.py --reuse-lux --serve
```

恢复工具仅访问本仓库的 Release 附件，不调用 LFS 下载接口，也不需要 API
密钥。ZIP 会缓存到本机并核验附件与每个恢复文件的 SHA-256。已有正确文件
会跳过；已有非 LFS 的本地修改会保留并报错，避免覆盖工作中的数据。

## 按需恢复与离线使用

先查看所选路径是否已迁移，此命令不会下载原件：

```bash
python3 ops/restore_release_assets.py --path assets/candidates --list
python3 ops/restore_release_assets.py --core --list
```

恢复一个文件或目录：

```bash
python3 ops/restore_release_assets.py --path assets/candidates/5958642/tex_mesh.glb
python3 ops/restore_release_assets.py --core
```

已手动下载 ZIP 和清单时，可以完全离线恢复：

```bash
python3 ops/restore_release_assets.py \
  --manifest /path/to/lfs-release-manifest-v2.json \
  --local-packages /path/to/release-zips \
  --preset quickstart
```

多个路径可重复传入 `--path`，也支持与快速开始相同的通配符。若选中尚未迁移
的文件，工具会保留它们的 `pendingFiles` 清单并返回退出码 2，不会转而拉取
LFS 或把缺失项算作恢复成功。

## 存储与在线网页的范围

上传 Release 附件不会自动移除旧的 LFS 对象。本批没有删除原件、重写 Git
历史或清除 GitHub 远端 LFS 存储，账单下降需要另外核验。

浏览器脚本直接读取 Release 附件会受跨域规则限制，因此在线模型使用相同
原件的免费静态资源副本，按 SHA-256 寻址。两个静态资源仓库只保存网页投影，
源码、来源与原始归档仍在本项目及其 Release 中。原模型地址仍作为任务身份
保留，只有实际网络读取重定向，避免改变模型注册和并排比较回调。

桌面与手机尺寸均已在禁止 LFS 请求的条件下完成正常驾驶、观察点初判、
原模型加载和同图并排模型加载。本地复现使用以上恢复工具；剩余大归档迁移
及 GitHub 远端 LFS 存储释放继续单独跟踪，不计为本批已完成项目。
