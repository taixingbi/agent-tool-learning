# paper1-tool-routing/ — code of the **Baseline** (formerly "Paper 1")

Renamed logically to **Baseline** in D-072; see [baseline/README.md](../baseline/README.md). The directory name is kept
because the Baseline freeze (D-070) pins file hashes by path and all Baseline reports quote these paths. The files here
are frozen; the active post-training work lives in [paper1-post-training/](../paper1-post-training), which imports
`routing/` from here read-only.

## `paper/`: ACL-format manuscript of Paper 1 (added 2026-12-29)

The ACL-format drafts of Paper 1 live in [paper/](paper/README.md), one folder per version; the first is `v2.0_acl_2026-12-29`. The folder is new and is not part of the Baseline freeze; the frozen files above are unchanged.
