# GitHub Support request

Subject: Selectively purge obsolete Git LFS objects while retaining repository history and GitHub Pages

Hello GitHub Support,

I own https://github.com/codezzzsleep/next-zenith-beforestep.
The contest has ended. I only need to maintain the GitHub Pages site and its supporting resources:
https://codezzzsleep.github.io/next-zenith-beforestep/ .

Please help reclaim obsolete Git LFS storage without deleting/recreating the repository or rewriting existing Git commits.
The current main branch removes 8,439 obsolete LFS file paths. Git history intentionally remains intact.

Please use these explicit object lists:

- KEEP: https://github.com/codezzzsleep/next-zenith-beforestep/blob/main/docs/lfs-cleanup/keep-objects.tsv
  (1,527 SHA-256 object IDs; 1.4787 GiB).
- PURGE candidates: https://github.com/codezzzsleep/next-zenith-beforestep/blob/main/docs/lfs-cleanup/purge-current-objects.tsv
  (7,546 SHA-256 object IDs; 24.8877 GiB).
- Context: https://github.com/codezzzsleep/next-zenith-beforestep/blob/main/docs/lfs-cleanup/README.md .

The lists do not overlap. The keep list covers all current LFS paths mentioned in the published Pages HTML, scripts, JSON and documentation,
including their versions at the three source commits pinned by the site. Pages itself publishes from gh-pages, which contains no LFS pointers.
Some legacy images and download links still use retained LFS objects; please do not purge the keep list.

Please also identify any additional historical LFS objects not in the keep list and advise whether those can be purged under this same retention policy.
Preserve the gh-pages branch, all existing Git commits/tags, all Releases and attachments, and the two ordinary Git resource repositories
codezzzsleep/beforestep-release-assets-01 and codezzzsleep/beforestep-release-assets-02.
This request applies only to the next-zenith-beforestep repository, not to other repositories on my account.

If selective purging is not possible without deleting/recreating the repository or rewriting Git history, please stop and explain available options first.
Please confirm the actual storage reclaimed, any remaining LFS storage, and when the billing/storage meter will reflect the change.
I understand already accrued charges may remain and I am not asking to increase my paid budget.

Thank you.
