# D-115 artifact audit

**Verdict: the archive is ready to be handed to reviewers, once the author approves it. It exists only on this machine. Nothing was uploaded.**

| | |
|---|---|
| Location | `data/processed/release/d115_bundle.tar.gz` (ignored by git) |
| Size | 9.4 MB packed, 82.3 MB unpacked; 270 files plus `SHA256SUMS` |
| SHA-256 of the `.tar` | `659d97ad91ef89d10a909a95a009a6e8180ce62093e934699ee88385bbf6e671` |
| SHA-256 of the `.tar.gz` | `3bbc82e07720bdc41274715a54941d3a0ca608088b9c7f426ea288a5839296ca` |
| Builder | `scripts/d115/make_bundle.py`; two builds gave the same `.tar` hash |
| Replaces | the D-113 archive, which had no Granite seed 43, no training code and no licences. It is left in place |

## 1. Clean-room test

The archive was unpacked into an empty directory, with a new Python 3.11 environment, only `numpy==2.4.6` installed, and no access to repository paths through the environment.

| Check | Result |
|---|---|
| File checksums | all match |
| Every generated number and table of v3.3 (24 files) | **0 differ**, byte for byte |
| Registered tests with gold tools as the unit | 1,351 values, 0 differ |
| Both intervention studies on I5, I3 and API-Bank, both families and seeds | 93,281 values, 0 differ (tolerance 0.002) |
| Registered verdicts | GO and REPLICATED, as reported |
| **Total** | **94,632 values, 0 problems, 4 min 4 s** |

Figures were regenerated in the repository, not in the clean room. All five are byte-identical to the ones in the paper.

## 2. Contents

| Item asked for | State |
|---|---|
| Reproduction instructions | `README.md`: two commands, and a table of what is and is not recomputed |
| Dependency versions | `requirements-cpu.txt`, `requirements-gpu.lock` |
| Dataset provenance and licences | `DATA_LICENSES.md`: seven sources. API-Bank and MetaTool revisions are given by reference to code or paper, not as a hash |
| Training configurations and seeds | six configurations, launch scripts, seeds 42 and 43 |
| Evaluation and statistics | included; the statistics run, the evaluation needs a GPU |
| Figure and table generation | included |
| Registered plans and amendments | included |

## 3. Anonymity and withheld material

- The builder stops if a file contains a known identifying string: names, user paths, host names, repository name, account numbers, tokens, or an IP address other than localhost. **None found.**
- Archive members carry no user name, group or date. The PDF has no author field.
- **Not included:** the blinded key, the review packet, the AI reader's files and labels, model weights, raw generations and third-party text. The review folder was not opened.
- Tests check that the builder refuses such file names (`tests/test_acl_d115.py`).

A pattern search cannot find every clue. Read the archive's `README.md` and `reports/` once before release.

## 4. What the archive cannot do

1. **Recompute I1, I2, I4, GRPO, prompt optimization or BFCL, MetaTool and When2Call.** Only their stored analyses are included.
2. **Recompute the repeat without doubtful labels.** It needs the AI labels, which are withheld until the human check is done.
3. **Rebuild the data or retrain.** That needs the public sources, an embedding model and a 24 GB GPU.
4. **Rescore raw generations.** They contain third-party text.

The paper states points 1 and 2.

## 5. Decisions for the author

- **Hosting.** The review rules ask for anonymized links. They name Anonymous GitHub as an option and reject Drive and Dropbox. The archive can also be uploaded as a supplement (code and data in separate files).
- **The project repository is public under the author's name**, with this manuscript and these reports in it. An anonymous archive does not hide that. See the [final report](D115_final_report.md), §9.
- **Licence of the authors' own code:** not chosen. The archive says so.
