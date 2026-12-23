<!-- path-sync copy -n hunterhogan -->
# Integrated Code 火

**Fira Code ligatures, with Chinese, Japanese, and Korean on the same grid.**

[![Latest font release](https://img.shields.io/github/v/release/hunterhogan/Integrated_code_fire_font?label=font%20release)][releases]

[Download fonts][releases] · [Choose a variant](#choose-your-variant) · [Install](#install)

Integrated Code 火 combines Fira Code's programming glyphs with regional CJK glyphs from
Source Han Mono. Full-width CJK glyphs occupy two Latin character cells, so code and CJK text
can share a monospaced layout.

![Programming text and five regional CJK samples in Integrated Code 火 Regular.][preview]

- **Five regional variants:** Japanese, Korean, simplified Chinese, Taiwan, and Hong Kong.
- **Six upright weights:** Light, Regular, Retina, Medium, SemiBold, and Bold.
- **Programming ligatures:** Fira Code's combinations for operators and other code punctuation.
- **TrueType fonts:** individual `.ttf` files, packaged by locale.

## Choose your variant

Choose the variant for the glyph forms used in your language or region. Every variant uses the
same western font; the CJK glyph forms differ by locale. You can install more than one variant.

| Language or region            | Family to select in your editor | Download ZIP                                                     |
| ----------------------------- | ------------------------------- | ---------------------------------------------------------------- |
| 日本語 · Japanese             | Integrated Code 火 日本         | [![Download Japan ZIP][zip-japan]][japan]                        |
| 한국어 · Korean               | Integrated Code 火 한국인       | [![Download Korea ZIP][zip-korea]][korea]                        |
| 简体中文 · Simplified Chinese | Integrated Code 火 简化字       | [![Download Simplified Chinese ZIP][zip-simplified]][simplified] |
| 台灣 · Traditional Chinese    | Integrated Code 火 台灣         | [![Download Taiwan ZIP][zip-taiwan]][taiwan]                     |
| 香港 · Hong Kong / Cantonese  | Integrated Code 火 香港         | [![Download Hong Kong ZIP][zip-hongkong]][hongkong]              |

Download the font ZIP from [Releases][releases]. Each locale archive contains the six weights.
GitHub's **Source code** downloads contain the build sources.

## Install

1. Download and extract the ZIP for your locale.
2. Install the `.ttf` files using your operating system's font installer.
3. Select the family name from the table above in your editor or terminal.
4. Enable font ligatures in editors that support them if you want the programming ligatures.

The font ZIP is ready to install. Python and the font build tools are needed only to build your
own font files.

## What to expect

Fira Code supplies the western characters and programming features. Source Han Mono supplies the
selected CJK characters, including regional ideograph forms, kana, and hangul. The font combines
these sources with spacing adjusted for a two-cell CJK width.

[JuliaMono] supplies all of its characters that the other two fonts do not supply, each one cell
wide. Examples are math operators, arrows, mathematical alphabets such as `𝒳` and `𝕜`, superscript
and subscript letters such as `ᵈ` and `ⱼ`, enclosed characters such as `①`, Braille, Arabic, and
Hebrew. If Fira Code and JuliaMono both have a character, the font uses the Fira Code glyph.

The font also includes JuliaMono's ligatures and OpenType features. Fira Code uses some of the same
feature tags for different features, so those JuliaMono features have new tags in this font.

| JuliaMono tag    | Tag in Integrated Code 火 |
| ---------------- | ------------------------- |
| `ss01` to `ss10` | `cv41` to `cv50`          |
| `cv01` to `cv08` | `cv51` to `cv58`          |
| `ss11` to `ss20` | `ss11` to `ss20`          |

By default, text that has only Fira Code characters forms only the Fira Code ligatures. Therefore,
a few JuliaMono ligatures, such as `::<`, do not form.

Ligatures change how supported character combinations appear; the underlying text stays the same.
Editors and terminals differ in their support for ligatures and OpenType features.

The characters `⋯` (U+22EF) and `…` (U+2026) use the same one-cell ellipsis glyph.

The downloads contain upright fonts. Italic, variable-font, and webfont builds are not included in
these locale archives.

## Font origins

Integrated Code 火 brings together these font projects.

- [Fira Mono] → [Fira Code] → [Fira Code HH], the source used for the western fonts.
- [Source Han Sans] and [Source Code Pro] → [Source Han Mono], a pan-CJK relative of
  [Source Han Code JP].
- [JuliaMono], the source of the characters that the other fonts do not supply.

Fira Code is my favorite code-centric font. I also publish compiled Fira Code fonts in
[my fork][Fira Code HH] for people who want Fira Code on its own.

<details><summary>Other programming fonts</summary>

With Chinese, Japanese, and/or Korean glyphs.

- [Maple Mono](https://github.com/subframe7536/maple-font)
- [Sarasa Gothic](https://github.com/be5invis/Sarasa-Gothic)
- [GLG-Mono](https://github.com/junghan0611/GLG-Mono)
- [PlemolJP (プレモル ジェイピー)](https://github.com/yuru7/PlemolJP)
- [Source Han Code JP]

With western glyphs.

- [Fira Code]
- [Fira Code HH]

</details>

<details><summary>Build the font or contribute</summary>

### Set up the build environment

[![Python required for the font build](https://img.shields.io/python/required-version-toml?tomlFilePath=https%3A%2F%2Fraw.githubusercontent.com%2Fhunterhogan%2FIntegrated_code_fire_font%2Fmain%2Fpyproject.toml&label=Python%20for%20build&logo=python)](https://github.com/hunterhogan/Integrated_code_fire_font/blob/main/pyproject.toml)

1. Clone this repository into the same parent directory as your other font checkouts (see below).
   If you have not cloned a repository before, GitHub explains how in
   [Cloning a repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/cloning-a-repository).
2. Install [Python](https://www.python.org/downloads/) 3.14. The virtual environment in the next step must
   use Python 3.14, or the installation stops.
3. Create a virtual environment and install the dependencies, with VS Code or from a terminal.

   **VS Code.** Open `.vscode/Integrated_Code_Fire.code-workspace` with **File > Open Workspace from
   File...** and install the recommended extensions when VS Code offers them. Then run
   **Python: Create Environment** from the Command Palette, choose **Venv** and Python 3.14, and
   select `pyproject.toml` when VS Code asks which dependencies to install.

   **Terminal.** From the repository directory, create and activate the environment, then install
   the project and its dependencies.

   ```bash
   python3.14 -m venv .venv
   source .venv/bin/activate
   pip install -e .
   ```

   On Windows PowerShell, use `py -3.14 -m venv .venv` and `. .\.venv\Scripts\Activate.ps1`.

Preparing the source fonts also requires local checkouts of [Fira Code HH], [Source Han Mono], and
[JuliaMono]. By default, the build expects `FiraCode/FiraCode.glyphs` and the `source-han-mono` and
`juliamono` checkouts under this project's parent directory. `chopShop.py` clones each checkout that
it needs and does not find. Font settings and source locations are in
[Integrated_Code_Fire/_theSSOT.py](Integrated_Code_Fire/_theSSOT.py).

### Build stages

The assembly line separates font preparation, merging, and packaging. Run the stages needed for
the inputs you are changing.

1. **Source compilation and preparation.** Review the build switches in
   [chopShop.py](Integrated_Code_Fire/chopShop.py), then run
   `python Integrated_Code_Fire/chopShop.py`. Western fonts are prepared and hinted under
   `warehouse/western` or `warehouse/scaled`; CJK subsets are prepared under `warehouse/CID`.
   Each CJK subset keeps the characters of its own character map except those excluded:
   characters that the western fonts map, the Unicode blocks in `blocksExclude`, the characters
   in `unicodesExclude` and `unicodesJuliaMono`, and the vertical glyph forms. The build finds the vertical glyph forms
   in the CJK font's own `featureTagsVertical` features, then removes those features so that the
   subset does not keep the glyphs. Change an exclusion in
   [_theSSOT.py](Integrated_Code_Fire/_theSSOT.py). The characters in `unicodesWidthHalf`, which
   Source Han Mono draws two cells wide, receive one-cell glyphs. JuliaMono subsets are
   prepared under `warehouse/symbols`, one for each locale and weight, and scaled to the western
   font. Each JuliaMono subset keeps every JuliaMono character that its CJK subset does not map,
   including the characters that the western font also maps.
2. **Merging and packaging.** Run `python Integrated_Code_Fire/go.py` with the prepared warehouse
   inputs. The merge gives Fira Code priority: Fira Code supplies each character that Fira Code and
   JuliaMono both have. To fit the JuliaMono characters within the TrueType glyph limit, each font
   keeps its mapped CJK characters and its own locale's glyph forms. The active configuration
   selects five locales and six upright weights. Merged fonts go to `workbench/fonts` and locale
   ZIP archives to `assets`. Packaging removes the temporary workbench files.

The build checks the western, CJK, and merged fonts and prints any problems; see
[qualityControl.py](Integrated_Code_Fire/qualityControl.py). Run
`python -m Integrated_Code_Fire.qualityControl` to measure how much hinting adds to the size of each
western font. To also run every check in the FontBakery universal profile, which is slow, change
`doUniversal` to `True` in that file.

[![FontBakery checks](https://img.shields.io/badge/checks-FontBakery-245D99)](https://github.com/fonttools/fontbakery)
[![HarfBuzz shaping](https://img.shields.io/badge/shaping-HarfBuzz-245D99)](https://github.com/harfbuzz/uharfbuzz)

Keep temporary font edits in `workbench`. Changes to the warehouse fonts become persistent inputs
to later builds. Build outputs with matching filenames are replaced.

### Weight matching

| Integrated Code 火 | Fira Code | Source Han Mono |
| ------------------ | --------- | --------------- |
| Light              | Light     | Light           |
| Regular            | Regular   | Regular         |
| Retina             | Retina    | Normal          |
| Medium             | Medium    | Medium          |
| SemiBold           | SemiBold  | Bold            |
| Bold               | Bold      | Heavy           |

Source Han Mono's ExtraLight weight has no matching Fira Code weight and is not selected for the
release fonts. Some preparation functions use the broader defaults of a fresh `PackageSettings`,
including italic styles and ExtraLight. Use explicit selections when you want those functions to
match the active release configuration.

### Contributions

Corrections to the non-English text, improvements to CJK coverage and spacing, smaller font files,
and additional font formats are welcome. [Open an issue][issues] to discuss a change.

</details>

## Licenses and credits

- The font, Integrated Code 火, is available under the [SIL Open Font License, Version 1.1](OFL-1.1),
  with Reserved Font Name "Integrated".
- Files other than the fonts for which I am the copyright holder are available under the
  [Creative Commons Attribution-NonCommercial 4.0 International Public License](LICENSE).
- Source is a trademark of Adobe in the United States and/or other countries.
- Fira Mono is a trademark of The Mozilla Corporation.
- JuliaMono is a Reserved Font Name of [cormullion](https://github.com/cormullion/juliamono).

[![SIL Open Font License](.github/OFLLogoRectColor.png)](OFL-1.1)

<!-- === DO_NOT_EDIT: path-sync hunterhogan === -->
## My recovery

[![2011 August: Homeless since](https://img.shields.io/badge/2011_August-Homeless_since-blue?style=flat)](https://HunterThinks.com/support)
![License: CC BY-NC 4.0](https://img.shields.io/badge/license-CC%20BY--NC%204.0-blue.svg)

By law, authors retain their copyrights unless they grant exceptions. The Creative Commons Attribution-NonCommercial 4.0 International Deed outlines how you may use this work.

The restriction on commercial use (without a license) limits advantage-taking, unjust enrichment, and exploitation. You would be morally wrong if you were to enrich yourself by using this work while I am denied healthcare, housing, security of property, and the safety of my person.

To obtain and retain the right to use this work, you incur the cost of attributing the work to me. Your nominal cost might accrue as a benefit that mitigates my suffering or saves my life.
<!-- === OK_EDIT: path-sync hunterhogan === -->

[releases]: https://github.com/hunterhogan/Integrated_code_fire_font/releases/latest
[japan]: https://github.com/hunterhogan/Integrated_code_fire_font/releases/latest/download/IntegratedCodeFire_Japan.zip
[korea]: https://github.com/hunterhogan/Integrated_code_fire_font/releases/latest/download/IntegratedCodeFire_Korea.zip
[simplified]: https://github.com/hunterhogan/Integrated_code_fire_font/releases/latest/download/IntegratedCodeFire_Simplified_Chinese.zip
[taiwan]: https://github.com/hunterhogan/Integrated_code_fire_font/releases/latest/download/IntegratedCodeFire_Taiwan.zip
[hongkong]: https://github.com/hunterhogan/Integrated_code_fire_font/releases/latest/download/IntegratedCodeFire_Hong_Kong.zip
[issues]: https://github.com/hunterhogan/Integrated_code_fire_font/issues
[Fira Mono]: https://github.com/mozilla/Fira
[Fira Code]: https://github.com/tonsky/FiraCode
[Fira Code HH]: https://github.com/hunterhogan/FiraCode
[JuliaMono]: https://github.com/cormullion/juliamono
[Source Han Sans]: https://github.com/adobe-fonts/source-han-sans
[Source Code Pro]: https://github.com/adobe-fonts/source-code-pro
[Source Han Mono]: https://github.com/adobe-fonts/source-han-mono
[Source Han Code JP]: https://github.com/adobe-fonts/source-han-code-jp

[preview]: .github/font-preview.svg

<!-- ZIP badge icon: Primer Octicons file-zip; source and license in .github/zip-icon.svg and .github/zip-icon.LICENSE. -->
[zip-japan]: https://img.shields.io/badge/-Japan-orange?logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyBmaWxsPSIjZmZmIiB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgdmlld0JveD0iMCAwIDE2IDE2Ij48cGF0aCBkPSJNMy41IDEuNzV2MTEuNWMwIC4wOS4wNDguMTczLjEyNi4yMTdhLjc1Ljc1IDAgMCAxLS43NTIgMS4yOThBMS43NDggMS43NDggMCAwIDEgMiAxMy4yNVYxLjc1QzIgLjc4NCAyLjc4NCAwIDMuNzUgMGg1LjU4NmMuNDY0IDAgLjkwOS4xODUgMS4yMzcuNTEzbDIuOTE0IDIuOTE0Yy4zMjkuMzI4LjUxMy43NzMuNTEzIDEuMjM3djguNTg2QTEuNzUgMS43NSAwIDAgMSAxMi4yNSAxNWgtLjVhLjc1Ljc1IDAgMCAxIDAtMS41aC41YS4yNS4yNSAwIDAgMCAuMjUtLjI1VjQuNjY0YS4yNS4yNSAwIDAgMC0uMDczLS4xNzdMOS41MTMgMS41NzNhLjI1LjI1IDAgMCAwLS4xNzctLjA3M0g3LjI1YS43NS43NSAwIDAgMSAwIDEuNWgtLjVhLjc1Ljc1IDAgMCAxIDAtMS41aC0zYS4yNS4yNSAwIDAgMC0uMjUuMjVabTMuNzUgOC43NWguNWMuOTY2IDAgMS43NS43ODQgMS43NSAxLjc1djNhLjc1Ljc1IDAgMCAxLS43NS43NWgtMi41YS43NS43NSAwIDAgMS0uNzUtLjc1di0zYzAtLjk2Ni43ODQtMS43NSAxLjc1LTEuNzVaTTYgNS4yNWEuNzUuNzUgMCAwIDEgLjc1LS43NWguNWEuNzUuNzUgMCAwIDEgMCAxLjVoLS41QS43NS43NSAwIDAgMSA2IDUuMjVabS43NSAyLjI1aC41YS43NS43NSAwIDAgMSAwIDEuNWgtLjVhLjc1Ljc1IDAgMCAxIDAtMS41Wk04IDYuNzVBLjc1Ljc1IDAgMCAxIDguNzUgNmguNWEuNzUuNzUgMCAwIDEgMCAxLjVoLS41QS43NS43NSAwIDAgMSA4IDYuNzVaTTguNzUgM2guNWEuNzUuNzUgMCAwIDEgMCAxLjVoLS41YS43NS43NSAwIDAgMSAwLTEuNVpNOCA5Ljc1QS43NS43NSAwIDAgMSA4Ljc1IDloLjVhLjc1Ljc1IDAgMCAxIDAgMS41aC0uNUEuNzUuNzUgMCAwIDEgOCA5Ljc1Wm0tMSAyLjV2Mi4yNWgxdi0yLjI1YS4yNS4yNSAwIDAgMC0uMjUtLjI1aC0uNWEuMjUuMjUgMCAwIDAtLjI1LjI1WiIvPjwvc3ZnPg%3D%3D
[zip-korea]: https://img.shields.io/badge/-Korea-orange?logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyBmaWxsPSIjZmZmIiB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgdmlld0JveD0iMCAwIDE2IDE2Ij48cGF0aCBkPSJNMy41IDEuNzV2MTEuNWMwIC4wOS4wNDguMTczLjEyNi4yMTdhLjc1Ljc1IDAgMCAxLS43NTIgMS4yOThBMS43NDggMS43NDggMCAwIDEgMiAxMy4yNVYxLjc1QzIgLjc4NCAyLjc4NCAwIDMuNzUgMGg1LjU4NmMuNDY0IDAgLjkwOS4xODUgMS4yMzcuNTEzbDIuOTE0IDIuOTE0Yy4zMjkuMzI4LjUxMy43NzMuNTEzIDEuMjM3djguNTg2QTEuNzUgMS43NSAwIDAgMSAxMi4yNSAxNWgtLjVhLjc1Ljc1IDAgMCAxIDAtMS41aC41YS4yNS4yNSAwIDAgMCAuMjUtLjI1VjQuNjY0YS4yNS4yNSAwIDAgMC0uMDczLS4xNzdMOS41MTMgMS41NzNhLjI1LjI1IDAgMCAwLS4xNzctLjA3M0g3LjI1YS43NS43NSAwIDAgMSAwIDEuNWgtLjVhLjc1Ljc1IDAgMCAxIDAtMS41aC0zYS4yNS4yNSAwIDAgMC0uMjUuMjVabTMuNzUgOC43NWguNWMuOTY2IDAgMS43NS43ODQgMS43NSAxLjc1djNhLjc1Ljc1IDAgMCAxLS43NS43NWgtMi41YS43NS43NSAwIDAgMS0uNzUtLjc1di0zYzAtLjk2Ni43ODQtMS43NSAxLjc1LTEuNzVaTTYgNS4yNWEuNzUuNzUgMCAwIDEgLjc1LS43NWguNWEuNzUuNzUgMCAwIDEgMCAxLjVoLS41QS43NS43NSAwIDAgMSA2IDUuMjVabS43NSAyLjI1aC41YS43NS43NSAwIDAgMSAwIDEuNWgtLjVhLjc1Ljc1IDAgMCAxIDAtMS41Wk04IDYuNzVBLjc1Ljc1IDAgMCAxIDguNzUgNmguNWEuNzUuNzUgMCAwIDEgMCAxLjVoLS41QS43NS43NSAwIDAgMSA4IDYuNzVaTTguNzUgM2guNWEuNzUuNzUgMCAwIDEgMCAxLjVoLS41YS43NS43NSAwIDAgMSAwLTEuNVpNOCA5Ljc1QS43NS43NSAwIDAgMSA4Ljc1IDloLjVhLjc1Ljc1IDAgMCAxIDAgMS41aC0uNUEuNzUuNzUgMCAwIDEgOCA5Ljc1Wm0tMSAyLjV2Mi4yNWgxdi0yLjI1YS4yNS4yNSAwIDAgMC0uMjUtLjI1aC0uNWEuMjUuMjUgMCAwIDAtLjI1LjI1WiIvPjwvc3ZnPg%3D%3D
[zip-simplified]: https://img.shields.io/badge/-Simplified_Chinese-orange?logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyBmaWxsPSIjZmZmIiB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgdmlld0JveD0iMCAwIDE2IDE2Ij48cGF0aCBkPSJNMy41IDEuNzV2MTEuNWMwIC4wOS4wNDguMTczLjEyNi4yMTdhLjc1Ljc1IDAgMCAxLS43NTIgMS4yOThBMS43NDggMS43NDggMCAwIDEgMiAxMy4yNVYxLjc1QzIgLjc4NCAyLjc4NCAwIDMuNzUgMGg1LjU4NmMuNDY0IDAgLjkwOS4xODUgMS4yMzcuNTEzbDIuOTE0IDIuOTE0Yy4zMjkuMzI4LjUxMy43NzMuNTEzIDEuMjM3djguNTg2QTEuNzUgMS43NSAwIDAgMSAxMi4yNSAxNWgtLjVhLjc1Ljc1IDAgMCAxIDAtMS41aC41YS4yNS4yNSAwIDAgMCAuMjUtLjI1VjQuNjY0YS4yNS4yNSAwIDAgMC0uMDczLS4xNzdMOS41MTMgMS41NzNhLjI1LjI1IDAgMCAwLS4xNzctLjA3M0g3LjI1YS43NS43NSAwIDAgMSAwIDEuNWgtLjVhLjc1Ljc1IDAgMCAxIDAtMS41aC0zYS4yNS4yNSAwIDAgMC0uMjUuMjVabTMuNzUgOC43NWguNWMuOTY2IDAgMS43NS43ODQgMS43NSAxLjc1djNhLjc1Ljc1IDAgMCAxLS43NS43NWgtMi41YS43NS43NSAwIDAgMS0uNzUtLjc1di0zYzAtLjk2Ni43ODQtMS43NSAxLjc1LTEuNzVaTTYgNS4yNWEuNzUuNzUgMCAwIDEgLjc1LS43NWguNWEuNzUuNzUgMCAwIDEgMCAxLjVoLS41QS43NS43NSAwIDAgMSA2IDUuMjVabS43NSAyLjI1aC41YS43NS43NSAwIDAgMSAwIDEuNWgtLjVhLjc1Ljc1IDAgMCAxIDAtMS41Wk04IDYuNzVBLjc1Ljc1IDAgMCAxIDguNzUgNmguNWEuNzUuNzUgMCAwIDEgMCAxLjVoLS41QS43NS43NSAwIDAgMSA4IDYuNzVaTTguNzUgM2guNWEuNzUuNzUgMCAwIDEgMCAxLjVoLS41YS43NS43NSAwIDAgMSAwLTEuNVpNOCA5Ljc1QS43NS43NSAwIDAgMSA4Ljc1IDloLjVhLjc1Ljc1IDAgMCAxIDAgMS41aC0uNUEuNzUuNzUgMCAwIDEgOCA5Ljc1Wm0tMSAyLjV2Mi4yNWgxdi0yLjI1YS4yNS4yNSAwIDAgMC0uMjUtLjI1aC0uNWEuMjUuMjUgMCAwIDAtLjI1LjI1WiIvPjwvc3ZnPg%3D%3D
[zip-taiwan]: https://img.shields.io/badge/-Taiwan-orange?logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyBmaWxsPSIjZmZmIiB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgdmlld0JveD0iMCAwIDE2IDE2Ij48cGF0aCBkPSJNMy41IDEuNzV2MTEuNWMwIC4wOS4wNDguMTczLjEyNi4yMTdhLjc1Ljc1IDAgMCAxLS43NTIgMS4yOThBMS43NDggMS43NDggMCAwIDEgMiAxMy4yNVYxLjc1QzIgLjc4NCAyLjc4NCAwIDMuNzUgMGg1LjU4NmMuNDY0IDAgLjkwOS4xODUgMS4yMzcuNTEzbDIuOTE0IDIuOTE0Yy4zMjkuMzI4LjUxMy43NzMuNTEzIDEuMjM3djguNTg2QTEuNzUgMS43NSAwIDAgMSAxMi4yNSAxNWgtLjVhLjc1Ljc1IDAgMCAxIDAtMS41aC41YS4yNS4yNSAwIDAgMCAuMjUtLjI1VjQuNjY0YS4yNS4yNSAwIDAgMC0uMDczLS4xNzdMOS41MTMgMS41NzNhLjI1LjI1IDAgMCAwLS4xNzctLjA3M0g3LjI1YS43NS43NSAwIDAgMSAwIDEuNWgtLjVhLjc1Ljc1IDAgMCAxIDAtMS41aC0zYS4yNS4yNSAwIDAgMC0uMjUuMjVabTMuNzUgOC43NWguNWMuOTY2IDAgMS43NS43ODQgMS43NSAxLjc1djNhLjc1Ljc1IDAgMCAxLS43NS43NWgtMi41YS43NS43NSAwIDAgMS0uNzUtLjc1di0zYzAtLjk2Ni43ODQtMS43NSAxLjc1LTEuNzVaTTYgNS4yNWEuNzUuNzUgMCAwIDEgLjc1LS43NWguNWEuNzUuNzUgMCAwIDEgMCAxLjVoLS41QS43NS43NSAwIDAgMSA2IDUuMjVabS43NSAyLjI1aC41YS43NS43NSAwIDAgMSAwIDEuNWgtLjVhLjc1Ljc1IDAgMCAxIDAtMS41Wk04IDYuNzVBLjc1Ljc1IDAgMCAxIDguNzUgNmguNWEuNzUuNzUgMCAwIDEgMCAxLjVoLS41QS43NS43NSAwIDAgMSA4IDYuNzVaTTguNzUgM2guNWEuNzUuNzUgMCAwIDEgMCAxLjVoLS41YS43NS43NSAwIDAgMSAwLTEuNVpNOCA5Ljc1QS43NS43NSAwIDAgMSA4Ljc1IDloLjVhLjc1Ljc1IDAgMCAxIDAgMS41aC0uNUEuNzUuNzUgMCAwIDEgOCA5Ljc1Wm0tMSAyLjV2Mi4yNWgxdi0yLjI1YS4yNS4yNSAwIDAgMC0uMjUtLjI1aC0uNWEuMjUuMjUgMCAwIDAtLjI1LjI1WiIvPjwvc3ZnPg%3D%3D
[zip-hongkong]: https://img.shields.io/badge/-Hong_Kong-orange?logo=data%3Aimage%2Fsvg%2Bxml%3Bbase64%2CPHN2ZyBmaWxsPSIjZmZmIiB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgdmlld0JveD0iMCAwIDE2IDE2Ij48cGF0aCBkPSJNMy41IDEuNzV2MTEuNWMwIC4wOS4wNDguMTczLjEyNi4yMTdhLjc1Ljc1IDAgMCAxLS43NTIgMS4yOThBMS43NDggMS43NDggMCAwIDEgMiAxMy4yNVYxLjc1QzIgLjc4NCAyLjc4NCAwIDMuNzUgMGg1LjU4NmMuNDY0IDAgLjkwOS4xODUgMS4yMzcuNTEzbDIuOTE0IDIuOTE0Yy4zMjkuMzI4LjUxMy43NzMuNTEzIDEuMjM3djguNTg2QTEuNzUgMS43NSAwIDAgMSAxMi4yNSAxNWgtLjVhLjc1Ljc1IDAgMCAxIDAtMS41aC41YS4yNS4yNSAwIDAgMCAuMjUtLjI1VjQuNjY0YS4yNS4yNSAwIDAgMC0uMDczLS4xNzdMOS41MTMgMS41NzNhLjI1LjI1IDAgMCAwLS4xNzctLjA3M0g3LjI1YS43NS43NSAwIDAgMSAwIDEuNWgtLjVhLjc1Ljc1IDAgMCAxIDAtMS41aC0zYS4yNS4yNSAwIDAgMC0uMjUuMjVabTMuNzUgOC43NWguNWMuOTY2IDAgMS43NS43ODQgMS43NSAxLjc1djNhLjc1Ljc1IDAgMCAxLS43NS43NWgtMi41YS43NS43NSAwIDAgMS0uNzUtLjc1di0zYzAtLjk2Ni43ODQtMS43NSAxLjc1LTEuNzVaTTYgNS4yNWEuNzUuNzUgMCAwIDEgLjc1LS43NWguNWEuNzUuNzUgMCAwIDEgMCAxLjVoLS41QS43NS43NSAwIDAgMSA2IDUuMjVabS43NSAyLjI1aC41YS43NS43NSAwIDAgMSAwIDEuNWgtLjVhLjc1Ljc1IDAgMCAxIDAtMS41Wk04IDYuNzVBLjc1Ljc1IDAgMCAxIDguNzUgNmguNWEuNzUuNzUgMCAwIDEgMCAxLjVoLS41QS43NS43NSAwIDAgMSA4IDYuNzVaTTguNzUgM2guNWEuNzUuNzUgMCAwIDEgMCAxLjVoLS41YS43NS43NSAwIDAgMSAwLTEuNVpNOCA5Ljc1QS43NS43NSAwIDAgMSA4Ljc1IDloLjVhLjc1Ljc1IDAgMCAxIDAgMS41aC0uNUEuNzUuNzUgMCAwIDEgOCA5Ljc1Wm0tMSAyLjV2Mi4yNWgxdi0yLjI1YS4yNS4yNSAwIDAgMC0uMjUtLjI1aC0uNWEuMjUuMjUgMCAwIDAtLjI1LjI1WiIvPjwvc3ZnPg%3D%3D
