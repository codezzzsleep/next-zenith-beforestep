# 赛后 LFS 资源清理

维护目标是保持 [GitHub Pages](https://codezzzsleep.github.io/next-zenith-beforestep/)
的在线展示、交互演示和已有资源入口可用。仓库与已有 Git 提交历史保留。

当前提交从主分支移除了 8,439 个不再维护的 LFS 文件入口。
这一步**不会自动释放 GitHub 后台 LFS 存储**；后台清理需要 GitHub Support 处理。
尚未获得清理回执，不将本文视为后台对象已经删除或账单已经下降的证明。

## 保留范围

- Pages 发布分支为 `gh-pages`，核验提交 `8ef5ee6e5c683fe0f1b598ff7a3c52446e7f0205`。
- 保留发布页面的 HTML、脚本、JSON、文档中出现的全部现有 LFS 路径，合计 1,579 个。
- 同时核对网页固定引用的三个源提交，保留这些路径对应的对象版本。
- 对象保留清单见 [keep-objects.tsv](keep-objects.tsv)：1,527 个唯一对象，1.4787 GiB。
- 两个静态资源库 `beforestep-release-assets-01`、`beforestep-release-assets-02` 和所有 Release 附件保留。
  网页资源映射中的 1,280 个路径均有普通 Git 静态副本，已核对文件存在性、长度与 SHA-256 寻址名称。
  此次没有重新下载全部副本做内容摘要复核。

为保住旧文档和下载入口，此清单采取保守保留方式；其中部分 LFS 对象也有普通 Git 副本，
并非声称每个保留对象都是网页当前主流程的最小必需项。部分历史页面的静态图片仍直接访问 LFS，
因此不能直接清空这个仓库的全部 LFS 存储。

## 申请清理的范围

[purge-current-objects.tsv](purge-current-objects.tsv) 列出当前主分支识别出的
7,546 个可清理唯一对象，共 24.8877 GiB。
它不包含保留清单中的任何对象。更早历史中独有的对象尚无完整服务端清单，
需由 GitHub Support 依据保留清单进一步核对。页面未引用的完整实验归档不再承诺从 LFS 恢复。
此前已迁移的原件可继续从 [LFS archive Release](https://github.com/codezzzsleep/next-zenith-beforestep/releases/tag/lfs-archive-20261122) 获取；
该 Release 并不是全部历史 LFS 的完整备份。

请使用 [支持申请正文](support-request.md) 联系 GitHub Support。禁止为本次清理删除重建仓库或重写已有提交。

核验日期：2026-12-08。清理前 main：`0488e70442b0d67ba730fb0e5d6f5ae61616b08b`。
