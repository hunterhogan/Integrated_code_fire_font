# Integrated_Code_Fire local knowledge base

Use this index with the local knowledge base reference in the shared `upstream-contributions` skill. Font pipeline, release artifacts, and linked typing sources.

## Font assembly and QA

- The western font supplies the shared Latin repertoire. Keep Vietnamese coverage in that shared source and check composed and decomposed shaping, mark advances, and clipping in the final merged fonts. The active `settingsPackage` in `Integrated_Code_Fire/_theSSOT.py` selects five CJK locales and six upright weights. Fresh `PackageSettings` defaults are broader. Describe release variants using the active settings.
- `prepareGlyphs` applies `settingsPackage.cmapUpdates`, including the U+22EF alias for the existing ellipsis glyph. Keep cmap changes in glyph preparation. CJK subsetting excludes code points supplied by the western font.
- `_cidTOttf` converts the prepared CJK subset through AFDKO, yielding left side bearings from the converted outlines. Check advances, bearings, outlines, and saved-font rendering when changing that boundary. Direct CFF output has a separate path.
- Western hints are applied in `prepareGlyphs` after glyph edits. The merger takes TrueType hint-related flags from the first input. The inspection stages in `qualityControl.py` cover western, CJK, and merged fonts with FontBakery and HarfBuzz. A small build or successful save provides different evidence from shaping and rendering.
- The README is the font's landing page. Lead with specimens, variants, download, installation, and expected rendering. `.github/font-preview.svg` is the local specimen. Consumers install locale ZIPs from GitHub Releases. The Python package provides assembly tooling; Hunter does not intend a PyPI release for it.

## Font source repositories

- `lookupRepositoryURL` in `Integrated_Code_Fire/_theSSOT.py` maps each source repository's directory name to its clone URL. To use another repository, add one line. Fira Code comes from Hunter's fork, which adds Vietnamese. Source Han Mono comes from Adobe.
- `pathRootRepositories` holds the checkouts: `C:\clones` on Hunter's computer, `duda`, and the project's parent directory elsewhere. Build paths from it; do not edit paths to suit a computer.
- `valetClonesRepository` clones a missing checkout without its history and never updates an existing one. `chopShop`, `qualityControl`, and `vertical_glyphs.py` call it when they need a repository. For JuliaMono, call `valetClonesRepository(pathRootRepositories / 'juliamono')`; no build step uses JuliaMono yet. Source Han Mono is more than 1 GB to download, so fetch it only for CJK compilation or `vertical_glyphs.py`. The prepared fonts in `warehouse` are enough to merge and check fonts.
- `vertical_glyphs.py` computes `cidsVerticalOnly` in `Integrated_Code_Fire/dataCenter/AdobeHan.py`. On 2026-11-30, its output equaled the stored 379 values.

## Cloud sessions

- `.claude/sessionStart.sh` runs when a cloud session starts and does nothing on other computers. It installs the project in editable mode in `.venv` with the `cloud` dependency group (`ruff`, `ty`, `pyrefly`, and others), then links `typings` to a clone of `stubFileNotFound`. The group installs nothing on Windows, where these are uv tools. The editable install matters: `pathRoot` is the directory that contains the package.
- A session with several repositories, or a thread in a claude.ai Project, does not run the hook. Run `CLAUDE_CODE_REMOTE=true bash .claude/sessionStart.sh`, then `source .venv/bin/activate`.
- AFDKO has no Linux wheel for Python 3.14, so the first installation compiles it.
- `gh pr` and `gh issue` fail in the cloud because they use GraphQL. Use `gh api repos/hunterhogan/Integrated_code_fire_font/...`.
- **Skills** are in the `skills` subfolder of the `agents` folder, which Hunter's computer shares through the Claude desktop app. With the tools for his computer, ask for that folder, then read each skill that applies, and its references, before working. Read other files in `agents` when they apply. Save skill edits in that folder. Do not copy skills into this public repository, and do not download them with a token or a shared link. If the folder can't be reached, say so before working.
- **Work on Hunter's computer**, such as pulling merged changes into `C:\apps\Integrated_Code_Fire`, belongs in a Claude session there, because that session has his Git login. In a claude.ai Project, start a thread on his computer in this folder. The device shell runs in a separate Linux environment without his Git login, so do not use it for Git. Before pulling, check for uncommitted changes and use `git pull --ff-only github main`. Do the work rather than giving Hunter commands to run. If his computer can't be reached, say so.

## Local artifacts and stubs

- `goAssets` stages font output under `workbench/fonts` and creates release ZIPs under `assets`. Classify untracked material before cleanup. Treat workbench sources and release archives as potentially irreplaceable, and keep custom runs and QA reports outside the pipeline's cleanup area.
- Git tracks only `typings/.gitignore`, because `ty` fails when the directory in `extra-paths` is missing. Without the stubs, `ty` runs but reports false errors. `typings/fontTools` links to `C:\apps\stubFileNotFound\stubs\fontTools`. Preserve the handmade link until a suitable replacement is confirmed. FontTools generates OpenType layout classes at runtime, so declarations in shared `.pyi` files and observed runtime objects need separate checks. `ttfautohint.options.UserOptions` is a static-only type used under `TYPE_CHECKING`.
