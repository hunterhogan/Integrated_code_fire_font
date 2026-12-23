# Integrated_Code_Fire

The font pipeline, font source repositories, cloud sessions, release artifacts, and linked typing sources. This file is public.

## Font assembly and QA

- The western font supplies the shared Latin repertoire. Keep Vietnamese coverage in that shared source and check composed and decomposed shaping, mark advances, and clipping in the final merged fonts. The active `settingsPackage` in `Integrated_Code_Fire/_theSSOT.py` selects five CJK locales and six upright weights. Fresh `PackageSettings` defaults are broader. Describe release variants using the active settings.
- `prepareGlyphs` applies `settingsPackage.cmapUpdates`, including the U+22EF alias for the existing ellipsis glyph. Keep cmap changes in glyph preparation. CJK subsetting excludes code points supplied by the western font.
- `_cidTOttf` converts the prepared CJK subset through AFDKO, yielding left side bearings from the converted outlines. Check advances, bearings, outlines, and saved-font rendering when changing that boundary. Direct CFF output has a separate path.
- Western hints are applied in `prepareGlyphs` after glyph edits. The merger takes TrueType hint-related flags from the first input. The inspection stages in `qualityControl.py` cover western, CJK, and merged fonts with FontBakery and HarfBuzz. A small build or successful save provides different evidence from shaping and rendering.
- HarfBuzz applies only the features of one script and language system to each run, and an editor puts `==` after a Han character in the Han run. `Merger` merges only the systems that each font defines, so `machinistMergesTTFFonts` first gives every input font the same scripts and languages. Without that step, scripts that only the CJK font defines, and `latn` with a CJK language, lose the Fira Code ligatures. `inspectorGradesMerged` checks this.
- `machinistMergesTTFFonts` keeps `OS/2.xAvgCharWidth` at one cell, as the western font has it, not the mean of all glyphs that `Merger` calculates. Windows GDI appears to use twice this value as the advance of full-width glyphs in a fixed-pitch font, which widens CJK text in JetBrains IDEs with subpixel antialiasing. This has not been confirmed on Windows.
- The README is the font's landing page. Lead with specimens, variants, download, installation, and expected rendering. `.github/font-preview.svg` is the local specimen. Consumers install locale ZIPs from GitHub Releases. The Python package provides assembly tooling; Hunter does not intend a PyPI release for it.

## Font source repositories

- `lookupURLRepository` in `Integrated_Code_Fire/_theSSOT.py` maps each source repository's directory name to its clone URL. To use another repository, add one line. Fira Code comes from Hunter's fork, which adds Vietnamese. Source Han Mono comes from Adobe.
- `pathRootRepositories` holds the checkouts: `C:\clones` on Hunter's computer, `duda`, and the project's parent directory elsewhere. Build paths from it; do not edit paths to suit a computer.
- `valetClonesRepository` clones a missing checkout with `dulwich`, without its history or tags, and never updates an existing one. The project's code does not use `subprocess` or the `git` command: use `dulwich` for repositories and PyGithub for the GitHub API. `chopShop` calls `valetClonesRepository` when it needs a repository. `subsetSymbols` in `chopShop` clones JuliaMono at `pathRootJuliaMonoDEFAULT` and stores one symbol subset for each locale and weight in `warehouse/symbols`, because each subset omits the code points of its own western and CJK fonts. `goMerge` reads those subsets and needs no JuliaMono checkout. Source Han Mono is more than 1 GB to download, so fetch it only for CJK compilation. The prepared fonts in `warehouse` are enough to merge and check fonts.
- `archivistGetsGlyphNamesVerticalOnly` finds the vertical glyph forms in the `GSUB` table of each CJK font during subsetting, so the project stores no list of them. On 2026-11-30, all 70 compiled fonts in the Source Han Mono checkout had the same 379 names as the former stored list. `machinistSubsetsCID` then removes the features in `featureTagsVertical` before subsetting. Excluding their code points is not enough: the subsetter keeps every glyph that a retained feature can substitute. `drop_tables` removes tables, not features.

## Cloud sessions

- `.claude/sessionStart.sh` runs when a cloud session starts and does nothing on other computers. It installs the project in editable mode in `.venv` with the `cloud` dependency group (`ruff`, `ty`, `pyrefly`, and others), then runs `installStubs.py` from the `main` branch of `stubFileNotFound` on GitHub, which copies into `typings` the stubs that `[tool.stubFileNotFound]` in `pyproject.toml` lists. The group installs nothing on Windows, where these are uv tools. The editable install matters: `pathRoot` is the directory that contains the package.
- A session with several repositories, or a thread in a claude.ai Project, does not run the hook. Run `CLAUDE_CODE_REMOTE=true bash .claude/sessionStart.sh`, then `source .venv/bin/activate`.
- On 2026-11-30, in a cloud session on this setup, the hook finished in under 2 minutes. AFDKO has no Linux wheel for Python 3.14, so the hook compiles it. `ruff`, `ty`, and `pyrefly` passed, all three repositories were cloned (Source Han Mono took 4 minutes and used 5 GB), and Source Han Mono Japan Regular compiled. Those clones used the `git` command. Cloning with `dulwich` has not been tested in the cloud, or with Source Han Mono. The hook now uses `installStubs.py`, which clones `stubFileNotFound` with `dulwich`; it has not run in a cloud session. Cloning this repository took 3 minutes.
- `gh pr` and `gh issue` fail in the cloud because they use GraphQL. Use `gh api repos/hunterhogan/Integrated_code_fire_font/...`.
- **Skills** are in the `skills` subfolder of the `agents` folder on Hunter's computer. If you have tools for his computer, ask for that folder, read each skill that applies, and its references, before working, and save skill edits there. Read other files in `agents` when they apply. A session that runs on his computer loads the skills by itself. Not every cloud session has tools for his computer: a scheduled one did not on 2026-11-30. If you can't reach the skills, say so before working. Do not copy them into this public repository, and do not download them with a token or a shared link.
- **Work on Hunter's computer**, such as pulling merged changes, belongs in a Claude session in `C:\apps`, not in the device shell, which runs in a separate Linux environment. Remote Control can start that session while the Claude desktop app is open and shares the folder. In a claude.ai Project, start a thread on his computer. A scheduled task can also run in that folder's environment (tested on 2026-11-30). Do the work rather than giving Hunter commands to run. If his computer can't be reached, say so.
- **To pull there without a login,** first check that `main` is checked out and that there are no uncommitted changes, then run these in Git Bash. Reading this public repository over HTTPS does not need Proton Pass to be unlocked. His Git settings change HTTPS to SSH, which does, so the first command ignores them:

  ```bash
  cd /c/apps/Integrated_Code_Fire
  GIT_CONFIG_GLOBAL=/dev/null git -c credential.helper= fetch https://github.com/hunterhogan/Integrated_code_fire_font.git main
  git merge --ff-only FETCH_HEAD
  ```

  Pushing from there needs Proton Pass to be open and unlocked. If a push fails with `Permission denied (publickey)`, say so.

## Local artifacts and stubs

Hunter's local knowledge base, which the excluded `CLAUDE.local.md` and `AGENTS.override.md` point to, holds README design notes and open work.

- `goAssets` stages font output under `workbench/fonts` and creates release ZIPs under `assets`. Classify untracked material before cleanup. Treat workbench sources and release archives as potentially irreplaceable, and keep custom runs and QA reports outside the pipeline's cleanup area.
- Git tracks only `typings/.gitignore`, because `ty` fails when the directory in `extra-paths` is missing. Without the stubs, `ty` runs but reports false errors. The stubs in `typings` are copies, not links. Edit them in `stubFileNotFound/stubs`, then run `uv run ..\stubFileNotFound\stubFileNotFound\installStubs.py` here. To use another stub, add it to `[tool.stubFileNotFound]` in `pyproject.toml`. FontTools generates OpenType layout classes at runtime, so declarations in shared `.pyi` files and observed runtime objects need separate checks.
