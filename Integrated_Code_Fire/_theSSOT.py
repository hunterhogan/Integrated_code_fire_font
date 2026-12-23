from __future__ import annotations

from fontTools import subset
from hunterMakesPy import errorL33T, PackageSettings as humpy_PackageSettings
from hunterMakesPy.semiotics import inclusive
from itertools import chain
from pathlib import Path
from typing import Final
import dataclasses
import socket

#======== Eliminate hardcoding, typically with a dynamic process or adding the value to `settingsPackage`. ========
fontVersionHARDCODED: float = 0.017
# TODO version update? ^^^^^^^^^^^^

# NOTE Each pair names the first and the last Unicode block of a span of consecutive blocks.
blocksExcludeHARDCODED: tuple[tuple[str, str], ...] = (
	('Basic Latin', 'Georgian')
	, ('Ethiopic', 'Supplemental Punctuation')
	, ('Alphabetic Presentation Forms', 'Alphabetic Presentation Forms')
)

# NOTE HarfBuzz applies these features of JuliaMono by default.
featureTagsAutomaticHARDCODED: frozenset[str] = frozenset(['calt', 'ccmp', 'fina', 'init', 'locl', 'medi', 'rlig', 'rtlm'])
# NOTE Fira Code defines these tags with other meanings, so the features of JuliaMono need free tags.
featureTagsJuliaMonoHARDCODED: dict[str, str] = {
	'ss01': 'cv41', 'ss02': 'cv42', 'ss03': 'cv43', 'ss04': 'cv44', 'ss05': 'cv45',
	'ss06': 'cv46', 'ss07': 'cv47', 'ss08': 'cv48', 'ss09': 'cv49', 'ss10': 'cv50',
	'cv01': 'cv51', 'cv02': 'cv52', 'cv03': 'cv53', 'cv04': 'cv54',
	'cv05': 'cv55', 'cv06': 'cv56', 'cv07': 'cv57', 'cv08': 'cv58',
}
featureTagsVerticalHARDCODED: frozenset[str] = frozenset(['vert', 'vrt2'])
unicodesExcludeHARDCODED: frozenset[int] = frozenset(range(ord('\N{FULLWIDTH EXCLAMATION MARK}'), ord('\N{FULLWIDTH TILDE}') + inclusive))
unicodesJuliaMonoHARDCODED: frozenset[int] = frozenset(chain(
	range(ord('\N{CIRCLED NUMBER TEN ON BLACK SQUARE}'), ord('\N{CIRCLED NUMBER EIGHTY ON BLACK SQUARE}') + inclusive)
	, range(ord('\N{DIGIT ZERO FULL STOP}'), ord('\N{DINGBAT NEGATIVE CIRCLED SANS-SERIF DIGIT ZERO}') + inclusive)
	, range(ord('\N{PARENTHESIZED LATIN CAPITAL LETTER A}'), ord('\N{CIRCLED WZ}') + inclusive)
	, range(ord('\N{SQUARED LATIN CAPITAL LETTER A}'), ord('\N{NEGATIVE CIRCLED LATIN CAPITAL LETTER Z}') + inclusive)
	, range(ord('\N{NEGATIVE SQUARED LATIN CAPITAL LETTER A}'), ord('\N{NEGATIVE SQUARED SA}') + inclusive)
	, range(ord('\N{NEGATIVE SQUARED WC}'), ord('\N{SQUARE DJ}') + inclusive)
	, range(ord('\N{SQUARED THREE D}'), ord('\N{SQUARED FIVE POINT ONE}') + inclusive)
))
unicodesWidthHalfHARDCODED: frozenset[int] = frozenset(chain(
	[ord('\N{IDEOGRAPHIC HALF FILL SPACE}')]
	, range(ord('\N{HALFWIDTH HANGUL FILLER}'), ord('\N{HALFWIDTH HANGUL LETTER I}') + inclusive)
))

languagesHARDCODED: dict[str, str] = {
	'Hong_Kong': 'zh-Hant'
	, 'Japan': 'ja'
	, 'Korea': 'ko'
	, 'Simplified_Chinese': 'zh'
	, 'Taiwan': 'zh-Hant'
}

subsetOptionsHARDCODED: subset.Options = subset.Options(
	bidi_closure=False
	, drop_tables=['vhea', 'vmtx', 'VORG']
	, glyph_names=False
	, layout_features='*'
	, name_IDs=''
	, passthrough_tables=True
	, retain_all_variation_sequences=True
	, symbol_cmap=True
)

subsetOptionsSymbolsHARDCODED: subset.Options = subset.Options(
	bidi_closure=False
	, glyph_names=True
	, hinting=False
	, layout_features='*'
	, retain_all_variation_sequences=True
)

#======== Subclass `hunterMakesPy.PackageSettings` to add package-specific settings. ========

@dataclasses.dataclass
class PackageSettings(humpy_PackageSettings):
	"""Configure font metadata, character coverage, dimensions, and build directories."""
	achVendID: Final[str] = '1INT'
	blocksExclude: tuple[tuple[str, str], ...] = blocksExcludeHARDCODED
	cmapUpdates: dict[int, str] = dataclasses.field(default_factory=dict[int, str])
	featureTagsAutomatic: frozenset[str] = featureTagsAutomaticHARDCODED
	featureTagsJuliaMono: dict[str, str] = dataclasses.field(default_factory=featureTagsJuliaMonoHARDCODED.copy)
	featureTagsVertical: frozenset[str] = featureTagsVerticalHARDCODED
	fontFamily: Final[str] = 'Integrated Code 火'
	fontVersion: float = errorL33T
	languages: dict[str, str] = dataclasses.field(default_factory=languagesHARDCODED.copy)
	theLocales: frozenset[str] = frozenset(['Hong_Kong', 'Japan', 'Korea', 'Simplified_Chinese', 'Taiwan'])
	theStyles: frozenset[str | None] = frozenset(['Italic', None])
	theWeights: frozenset[str] = frozenset(['Bold', 'ExtraLight', 'SemiBold', 'Light', 'Medium', 'Retina', 'Regular'])
	unicodesExclude: frozenset[int] = unicodesExcludeHARDCODED
	unicodesJuliaMono: frozenset[int] = unicodesJuliaMonoHARDCODED
	unicodesWidthHalf: frozenset[int] = unicodesWidthHalfHARDCODED
	unitsPerEm: int = 2000
	width: int = 2400

	fontFamilyASCII: str = dataclasses.field(init=False)

	pathRoot: Path = dataclasses.field(init=False)
	pathAssets: Path = dataclasses.field(init=False)
	pathWarehouse: Path = dataclasses.field(init=False)
	pathWorkbench: Path = dataclasses.field(init=False)
	pathWorkbenchFonts: Path = dataclasses.field(init=False)

	def __post_init__(self, identifierPackageFALLBACK: str) -> None:
		super().__post_init__(identifierPackageFALLBACK)

		self.pathRoot = self.pathPackage.parent
		self.pathAssets = self.pathRoot / 'assets'
		self.pathWarehouse = self.pathRoot / 'warehouse'
		self.pathWorkbench = self.pathRoot / 'workbench'
		self.pathWorkbenchFonts = self.pathWorkbench / 'fonts'

		self.fontFamilyASCII = self.fontFamily.replace('火', 'Fire')

#-------- Package settings. ---------------------------------------------

fontVersion: float = fontVersionHARDCODED
settingsPackage = PackageSettings('Integrated_Code_Fire'
	, fontVersion=fontVersion
	, cmapUpdates={0x22EF: 'ellipsis'}
	, theLocales=frozenset(['Hong_Kong', 'Japan', 'Korea', 'Simplified_Chinese', 'Taiwan'])
	, theStyles=frozenset([None])
	, theWeights=frozenset(['Bold', 'SemiBold', 'Light', 'Medium', 'Retina', 'Regular'])
)

if socket.gethostname() == 'duda':
	pathRootRepositoriesDEFAULT: Path = Path('/clones')
else:
	# NOTE I assume you, the user, cloned this repository to the same parent directory as other repositories.
	pathRootRepositoriesDEFAULT = settingsPackage.pathRoot.parent

pathRootRepositories: Path = pathRootRepositoriesDEFAULT

lookupURLRepository: dict[str, str] = {
	'FiraCode': 'https://github.com/hunterhogan/FiraCode.git',
	'juliamono': 'https://github.com/cormullion/juliamono.git',
	'source-han-mono': 'https://github.com/adobe-fonts/source-han-mono.git',
}

pathFilenameFiraCode_build_ttfDEFAULT: Path = pathRootRepositories / 'FiraCode' / 'script' / 'build_ttf.sh'
pathFilenameFiraCodeGlyphsDEFAULT: Path = pathRootRepositories / 'FiraCode' / 'FiraCode.glyphs'
pathRootAdobeHanDEFAULT: Path = pathRootRepositories / "source-han-mono"
pathRootJuliaMonoDEFAULT: Path = pathRootRepositories / 'juliamono'

subsetOptionsDEFAULT: subset.Options = subsetOptionsHARDCODED
subsetOptionsSymbolsDEFAULT: subset.Options = subsetOptionsSymbolsHARDCODED
