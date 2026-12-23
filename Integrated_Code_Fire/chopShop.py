"""Prepare western fonts, compile and subset CJK fonts, and subset JuliaMono for Integrated Code 火.

(AI generated docstring)

You can populate the warehouse with western fonts, CJK subsets, and JuliaMono subsets ready to
merge. Western preparation applies configured character mappings and optional scaling. CJK
preparation compiles source fonts, retains the stored character selections, and adjusts
horizontal spacing. JuliaMono preparation retains every character that the CJK subset does not map,
including the characters that the western font also maps.

Contents
--------
Functions
	castCID
		Compile CJK source fonts for selected locales, styles, and weights.
	getAutohintArguments
		Obtain the `ttfautohint` option arguments from a Fira Code build script.
	prepareGlyphs
		Store western fonts with the configured mappings and em size.
	subsetCID
		Store CJK subsets with TrueType or CFF outlines.
	subsetSymbols
		Store JuliaMono subsets for the active locales, styles, and weights.
"""
from __future__ import annotations

from afdko.otf2ttf import otf_to_ttf
from concurrent.futures import as_completed, Future, ProcessPoolExecutor
from fontTools.ttLib import scaleUpem, TTFont
from hunterMakesPy.parseParameters import defineConcurrencyLimit
from Integrated_Code_Fire import (
	LocaleIn, PackageSettings, pathFilenameFiraCode_build_ttfDEFAULT, pathFilenameFiraCodeGlyphsDEFAULT, pathRootAdobeHanDEFAULT,
	pathRootJuliaMonoDEFAULT, settingsPackage, subsetOptionsDEFAULT, subsetOptionsSymbolsDEFAULT, WeightIn)
from Integrated_Code_Fire.archivist import archivistGetsLocales, archivistGetsUnicodes, archivistGetsWeights, archivistMakesFilenameStem
from Integrated_Code_Fire.foundry import smithyCasts_afdko, smithyCastsFromGlyphs
from Integrated_Code_Fire.logistics import (
	valetClonesRepository, valetCopiesToWorkbench, valetGetsWesternFontPathFilename, valetRemovesFiles, valetRemovesWorkbench)
from Integrated_Code_Fire.machineShop import machinistNarrowsGlyphs, machinistSubsetsCID, machinistSubsetsSymbols
from Integrated_Code_Fire.qualityControl import inspectorGradesAdvanceWidths, inspectorGradesCJK, inspectorGradesWestern
from itertools import chain, product as CartesianProduct
from more_itertools import consume
from operator import attrgetter, methodcaller
from tqdm import tqdm
from typing import TYPE_CHECKING
import io
import shlex
import ttfautohint

if TYPE_CHECKING:
	from collections.abc import Iterable, Sequence
	from fontTools import subset
	from pathlib import Path

def getAutohintArguments(textBuild_ttf: str) -> list[str]:
	"""Obtain the `ttfautohint` option arguments from a Fira Code build script.

	(AI generated docstring)

	Parameters
	----------
	textBuild_ttf : str
		Text of Fira Code `script/build_ttf.sh`.

	Returns
	-------
	autohintArguments : list[str]
		Arguments of the first line that begins with `ttfautohint `, without the command and the
		input and output file arguments that end the line.
	"""
	return shlex.split(next(filter(methodcaller('startswith', 'ttfautohint '), map(str.strip, textBuild_ttf.splitlines()))))[1:-2]

def prepareGlyphs(listPathFilenamesTTFont: Iterable[Path], autohintArguments: Sequence[str], *, CPUlimit: bool | float | int | None = 1) -> Iterable[Path]:
	"""Prepare western fonts with the configured character mappings and em size.

	(AI generated docstring)

	Parameters
	----------
	listPathFilenamesTTFont : Iterable[Path]
		Compiled western fonts. Input stems follow the source directory name and a hyphen, then
		the weight label; output filenames retain the weight label and extension.
	autohintArguments : Sequence[str]
		Option arguments of the `ttfautohint` command, normally from `getAutohintArguments`.
	CPUlimit : bool | float | int | None = 1
		Accepted concurrency setting. Preparation remains sequential regardless of this value.

	Returns
	-------
	listPathFilenames : frozenset[Path]
		Prepared font paths under `warehouse/western` for an em size of `2000`, or under
		`warehouse/scaled` for another configured em size.

	See Also
	--------
	`Integrated_Code_Fire.logistics.valetGetsWesternFontPathFilename`
		Obtain the prepared paths for the active weights.

	Character Mappings
	------------------
	The western fonts receive `settingsPackage.cmapUpdates`. The supplied configuration maps
	U+22EF (`⋯`) to the existing `"ellipsis"` glyph, also used for U+2026 (`…`).

	Hinting
	-------
	`ttfautohint` hints each prepared font after the character mappings and em size change, so the
	hints describe the final outlines. Each font also sets `head.flags` bit 3, which forces integer
	ppem values, as hinted fonts require. Merging retains the hints of the first font only, so the
	western font must precede the CJK font in the merge.

	File Replacement
	----------------
	Prepared files with matching weight names are replaced. The input files are retained.

	Quality Control
	---------------
	`Integrated_Code_Fire.qualityControl.inspectorGradesWestern` grades each saved font and writes
	its findings to standard output. The findings do not stop the build.
	"""
	_workersMaximum: int = defineConcurrencyLimit(limit=CPUlimit)

	headFlagsIntegerPPEM: int = 0b0000_1000
	listPathFilenames: list[Path] = []

	if settingsPackage.unitsPerEm == 2000:
		pathWrite: Path = settingsPackage.pathWarehouse / 'western'
	else:
		pathWrite: Path = settingsPackage.pathWarehouse / 'scaled'
	pathWrite.mkdir(parents=True, exist_ok=True)

	for pathFilename in listPathFilenamesTTFont:
		ttFont: TTFont = TTFont(pathFilename)
		consume(map(methodcaller('update', settingsPackage.cmapUpdates), map(attrgetter('cmap'), ttFont['cmap'].tables)))
		if settingsPackage.unitsPerEm != 2000:
			scaleUpem.scale_upem(ttFont, settingsPackage.unitsPerEm)
		ttFont['head'].flags |= headFlagsIntegerPPEM
		weight: str = pathFilename.stem.removeprefix(f"{pathFilename.parent.name}-")
		pathFilenameWrite: Path = pathWrite / f"{weight}{pathFilename.suffix}"
		bufferUnhinted: io.BytesIO = io.BytesIO()
		ttFont.save(bufferUnhinted)
		pathFilenameWrite.write_bytes(ttfautohint.run(autohintArguments, input=bufferUnhinted.getvalue(), capture_output=True, check=True).stdout)
		inspectorGradesWestern(pathFilenameWrite)
		listPathFilenames.append(pathFilenameWrite)

	return frozenset(listPathFilenames)

def castCID(pathRootCID: Path, fontFamilyCID: str = 'SourceHanMono', theLocales: Iterable[str] | None = None, theStyles: Iterable[str | None] | None = None, theWeights: Iterable[str] | None = None, *, CPUlimit: bool | float | int | None = 1) -> frozenset[Path]:
	"""Compile CJK source fonts for selected locales, styles, and weights.

	(AI generated docstring)

	Parameters
	----------
	pathRootCID : Path
		Source checkout containing CID font source files, normally Source Han Mono.
	fontFamilyCID : str = 'SourceHanMono'
		Source family label used in filenames and compilation settings.
	theLocales : Iterable[str]
		Locale keys. Defaults to the locales in a fresh `PackageSettings`.
	theStyles : Iterable[str | None]
		Styles, with an element of `None` selecting upright style. Defaults to upright and
		italic styles in a fresh `PackageSettings`.
	theWeights : Iterable[str]
		Weight keys. Defaults to all seven weights in a fresh `PackageSettings`.
	CPUlimit : bool | float | int | None = 1
		Worker limit. Positive integers select workers; negative integers reserve CPUs.
		Fractions select proportions to use or reserve. `None`, `False`, and `0` use all CPUs;
		`True` selects one worker. The effective limit is at least one worker.

	Returns
	-------
	listPathFilenames : frozenset[Path]
		Compiled OTF font paths under `settingsPackage.pathWorkbench / fontFamilyCID`.

	See Also
	--------
	`subsetCID`
		Retain the required CJK characters after compilation and staging.
	`Integrated_Code_Fire.logistics.valetCopiesToWorkbench`
		Stage the compiled fonts where `subsetCID` expects them.

	Selection Defaults
	------------------
	Omitting any selection, or supplying `None`, enables class defaults for each omitted or
	empty selection. Nonempty supplied selections are retained. If all three selections are
	supplied, empty selections remain empty.

	File Replacement
	----------------
	The output directory is created and compiled fonts with matching filenames are replaced.
	"""
	workersMaximum: int = defineConcurrencyLimit(limit=CPUlimit)

	if (theLocales is None) or (theStyles is None) or (theWeights is None):
		settings = PackageSettings(settingsPackage.identifierPackage)
		theLocales = theLocales or settings.theLocales
		theStyles = theStyles or settings.theStyles
		theWeights = theWeights or settings.theWeights

	return frozenset(smithyCasts_afdko(pathRootCID, theLocales, theStyles, theWeights, fontFamilyCID, CPUlimit=workersMaximum))

def subsetCID(subsetOptions: subset.Options, fontFamilyCID: str = 'SourceHanMono'
			, theLocales: Iterable[str] | None = None, theStyles: Iterable[str | None] | None = None, theWeights: Iterable[str] | None = None
			, fontFormat: str = 'ttf', *, CPUlimit: bool | float | int | None = 1) -> frozenset[Path]:
	"""Store CJK font subsets with the selected characters and horizontal spacing.

	(AI generated docstring)

	You can prepare the CJK contribution to merged fonts. Each subset retains the characters that
	`Integrated_Code_Fire.archivist.archivistMakesUnicodesCJK` selects from the font's own character
	map. The input fonts must already be staged in `settingsPackage.pathWorkbenchFonts`, and the
	prepared western fonts of the active weights must already be in the warehouse, because the CJK
	subsets omit every character that the western fonts map.

	Parameters
	----------
	subsetOptions : subset.Options
		FontTools options controlling retained glyphs, layout features, names, and tables.
	fontFamilyCID : str = 'SourceHanMono'
		Family label of the staged font filenames.
	theLocales : Iterable[str]
		Locale keys. Defaults to the locales in a fresh `PackageSettings`.
	theStyles : Iterable[str | None]
		Styles, with an element of `None` selecting upright style. Defaults to upright and
		italic styles in a fresh `PackageSettings`.
	theWeights : Iterable[str]
		Weight keys. Defaults to all seven weights in a fresh `PackageSettings`.
	fontFormat : {'ttf', 'otf'} = 'ttf'
		Output format, also the format of the prepared western fonts. `"otf"` retains CFF outlines;
		`"ttf"` converts to TrueType outlines.
	CPUlimit : bool | float | int | None = 1
		Worker limit. Positive integers select workers; negative integers reserve CPUs.
		Fractions select proportions to use or reserve. `None`, `False`, and `0` use all CPUs;
		`True` selects one worker. The effective limit is at least one worker.

	Returns
	-------
	listPathFilenames : frozenset[Path]
		Prepared subset paths under `settingsPackage.pathWarehouse / 'CID'`.

	See Also
	--------
	`castCID`
		Compile the CJK input fonts before staging and subsetting.
	`Integrated_Code_Fire.go.goMerge`
		Combine the prepared TrueType subsets with western fonts.

	Selection Defaults
	------------------
	Omitting any selection, or supplying `None`, enables class defaults for each omitted or
	empty selection. Nonempty supplied selections are retained. If all three selections are
	supplied, empty selections remain empty.

	File Replacement
	----------------
	The warehouse CJK directory is created and subset files with matching names are replaced.
	The staged input fonts are retained.
	"""
	if (theLocales is None) or (theStyles is None) or (theWeights is None):
		settings = PackageSettings(settingsPackage.identifierPackage)
		theLocales = theLocales or settings.theLocales
		theStyles = theStyles or settings.theStyles
		theWeights = theWeights or settings.theWeights

	unicodesWestern: frozenset[int] = frozenset(chain.from_iterable(map(archivistGetsUnicodes, valetGetsWesternFontPathFilename(fontFormat).values())))
	dictionaryLocales: dict[str, LocaleIn] = archivistGetsLocales()
	dictionaryWeights: dict[str, WeightIn] = archivistGetsWeights()

	pathCID: Path = settingsPackage.pathWarehouse / 'CID'
	pathCID.mkdir(parents=True, exist_ok=True)
	listClaimTickets: list[Future[Path]] = []
	listPathFilenames: list[Path] = []
	workersMaximum: int = defineConcurrencyLimit(limit=CPUlimit)

	if fontFormat == 'otf':
		functionSubsetCID = _cid
	else:
		functionSubsetCID = _cidTOttf

	with ProcessPoolExecutor(workersMaximum) as concurrencyManager:
		for locale, style, weight in CartesianProduct(theLocales, theStyles, theWeights):
			localeIn: LocaleIn = dictionaryLocales[locale]
			weightIn: WeightIn = dictionaryWeights[weight]

			listClaimTickets.append(concurrencyManager.submit(
					functionSubsetCID
					, settingsPackage.pathWorkbenchFonts / f"{archivistMakesFilenameStem(fontFamilyCID, localeIn.ascii, style, weightIn.fontFamilyCID)}.otf"
					, unicodesWestern
					, subsetOptions
					, pathCID / f"{archivistMakesFilenameStem(None, localeIn.ascii, style, weightIn.fontFamilyCID)}.{fontFormat}"
				))

		listPathFilenames.extend(claimTicket.result() for claimTicket in tqdm(as_completed(listClaimTickets), total=len(listClaimTickets), desc=f"Subsetting {fontFamilyCID}"))
	return frozenset(listPathFilenames)

def _cidTOttf(pathFilenameCID: Path, unicodesWestern: frozenset[int], subsetOptions: subset.Options, pathFilenameWrite: Path) -> Path:
	"""I use this worker to save a CJK subset with TrueType outlines and adjusted metrics.

	(AI generated docstring)

	Parameters
	----------
	pathFilenameCID : Path
		Staged CJK font with CFF outlines.
	unicodesWestern : frozenset[int]
		Code points of the western fonts, which the subset must not map.
	subsetOptions : subset.Options
		FontTools subsetting options.
	pathFilenameWrite : Path
		Destination TTF file in the prepared CJK warehouse.

	Returns
	-------
	pathFilenameWrite : Path
		Path to the saved font. The font is closed after saving.

	File Replacement
	----------------
	The output file is replaced with the subset. The outline conversion keeps the advance widths
	from CJK preparation and sets each left side bearing from the converted outline. Then each code
	point in `settingsPackage.unicodesWidthHalf` receives its own one-cell glyph.

	Quality Control
	---------------
	`Integrated_Code_Fire.qualityControl.inspectorGradesCJK` grades the saved font and writes its
	findings to standard output. The findings do not stop the build.
	"""
	fontCID: TTFont = machinistSubsetsCID(pathFilenameCID, unicodesWestern, subsetOptions)
	otf_to_ttf(fontCID)
	machinistNarrowsGlyphs(fontCID, settingsPackage.unicodesWidthHalf, settingsPackage.width)
	fontCID.save(pathFilenameWrite)
	fontCID.close()
	inspectorGradesCJK(pathFilenameWrite)
	return pathFilenameWrite

def _cid(pathFilenameCID: Path, unicodesWestern: frozenset[int], subsetOptions: subset.Options, pathFilenameWrite: Path) -> Path:
	"""I use this worker to save a CJK subset while retaining CFF outlines.

	(AI generated docstring)

	Parameters
	----------
	pathFilenameCID : Path
		Staged CJK font with CFF outlines.
	unicodesWestern : frozenset[int]
		Code points of the western fonts, which the subset must not map.
	subsetOptions : subset.Options
		FontTools subsetting options.
	pathFilenameWrite : Path
		Destination OTF file in the prepared CJK warehouse.

	Returns
	-------
	pathFilenameWrite : Path
		Path to the saved font. The font is closed after saving.

	File Replacement
	----------------
	The output file is replaced with the subset and its adjusted horizontal metrics.

	Quality Control
	---------------
	`Integrated_Code_Fire.qualityControl.inspectorGradesAdvanceWidths` grades the saved font and
	writes its findings to standard output. The findings do not stop the build.
	"""
	fontCID: TTFont = machinistSubsetsCID(pathFilenameCID, unicodesWestern, subsetOptions)
	fontCID.save(pathFilenameWrite)
	fontCID.close()
	inspectorGradesAdvanceWidths(pathFilenameWrite, settingsPackage.width)
	return pathFilenameWrite

def subsetSymbols(pathRootJuliaMono: Path, subsetOptions: subset.Options, fontFormat: str = 'ttf', *, CPUlimit: bool | float | int | None = 1) -> frozenset[Path]:
	"""Store JuliaMono subsets for the active locales, styles, and weights.

	(AI generated docstring)

	You can prepare the JuliaMono contribution to merged fonts. Each subset retains every JuliaMono
	character that its CJK subset does not map, such as math symbols, superscript letters, and the
	code points in `settingsPackage.unicodesJuliaMono`, which the CJK subsets omit. Each subset also
	retains the characters that its western font maps, because
	`Integrated_Code_Fire.machineShop.machinistMergesSymbols` gives the western font priority during
	the merge. The prepared western fonts and CJK subsets must already be in the warehouse.

	Parameters
	----------
	pathRootJuliaMono : Path
		JuliaMono checkout containing the TrueType font files.
	subsetOptions : subset.Options
		FontTools options controlling retained glyphs, layout features, and tables.
	fontFormat : str = 'ttf'
		Extension of the prepared western fonts and CJK subsets. The JuliaMono subsets keep the
		TrueType outlines of JuliaMono and always use the `ttf` extension.
	CPUlimit : bool | float | int | None = 1
		Worker limit. Positive integers select workers; negative integers reserve CPUs.
		Fractions select proportions to use or reserve. `None`, `False`, and `0` use all CPUs;
		`True` selects one worker. The effective limit is at least one worker.

	Returns
	-------
	listPathFilenames : frozenset[Path]
		Prepared subset paths under `settingsPackage.pathWarehouse / 'symbols'`, named by locale,
		style, and western weight.

	See Also
	--------
	`subsetCID`
		Prepare the CJK subsets whose code points the JuliaMono subsets omit.
	`Integrated_Code_Fire.go.goMerge`
		Combine the prepared JuliaMono subsets with the western fonts and CJK subsets.

	Scale and Metrics
	-----------------
	Each subset receives the em size and the vertical metrics of its western font. The western
	weight `"Retina"` uses JuliaMono `"Regular"`.

	File Replacement
	----------------
	The warehouse symbols directory is created and subset files with matching names are replaced.
	"""
	dictionaryLocales: dict[str, LocaleIn] = archivistGetsLocales()
	dictionaryWeights: dict[str, WeightIn] = archivistGetsWeights()
	dictionaryFontsWestern: dict[str, Path] = valetGetsWesternFontPathFilename(fontFormat)

	pathCID: Path = settingsPackage.pathWarehouse / 'CID'
	pathSymbols: Path = settingsPackage.pathWarehouse / 'symbols'
	pathSymbols.mkdir(parents=True, exist_ok=True)
	listClaimTickets: list[Future[Path]] = []
	listPathFilenames: list[Path] = []
	workersMaximum: int = defineConcurrencyLimit(limit=CPUlimit)

	with ProcessPoolExecutor(workersMaximum) as concurrencyManager:
		for locale, style, weight in CartesianProduct(settingsPackage.theLocales, settingsPackage.theStyles, settingsPackage.theWeights):
			localeIn: LocaleIn = dictionaryLocales[locale]
			weightIn: WeightIn = dictionaryWeights[weight]

			weightJuliaMono: str = 'Regular' if weightIn.fontFamilyWestern == 'Retina' else weightIn.fontFamilyWestern

			listClaimTickets.append(concurrencyManager.submit(
					_symbols
					, pathRootJuliaMono / f'JuliaMono-{weightJuliaMono}.ttf'
					, dictionaryFontsWestern[weightIn.fontFamilyWestern]
					, pathCID / f"{archivistMakesFilenameStem(None, localeIn.ascii, style, weightIn.fontFamilyCID)}.{fontFormat}"
					, subsetOptions
					, pathSymbols / f"{archivistMakesFilenameStem(None, localeIn.ascii, style, weightIn.fontFamilyWestern)}.ttf"
				))

		listPathFilenames.extend(claimTicket.result() for claimTicket in tqdm(as_completed(listClaimTickets), total=len(listClaimTickets), desc="Subsetting JuliaMono"))
	return frozenset(listPathFilenames)

def _symbols(pathFilenameJuliaMono: Path, pathFilenameWestern: Path, pathFilenameCJK: Path, subsetOptions: subset.Options, pathFilenameWrite: Path) -> Path:
	"""I use this worker to save a JuliaMono subset scaled to its western font.

	(AI generated docstring)

	Parameters
	----------
	pathFilenameJuliaMono : Path
		JuliaMono TrueType font to subset.
	pathFilenameWestern : Path
		Prepared western font that has priority and supplies the em size and the vertical metrics.
	pathFilenameCJK : Path
		Prepared CJK subset supplying the excluded code points.
	subsetOptions : subset.Options
		FontTools subsetting options.
	pathFilenameWrite : Path
		Destination TTF file in the prepared symbols warehouse.

	Returns
	-------
	pathFilenameWrite : Path
		Path to the saved font. The font is closed after saving.

	File Replacement
	----------------
	The output file is replaced with the subset. The input files are retained.
	"""
	with TTFont(pathFilenameWestern, lazy=True) as fontWestern, TTFont(pathFilenameJuliaMono, recalcTimestamp=False) as fontSymbols:
		machinistSubsetsSymbols(fontSymbols, archivistGetsUnicodes(pathFilenameCJK), subsetOptions, fontWestern)
		fontSymbols.save(pathFilenameWrite)
	return pathFilenameWrite

if __name__ == "__main__":
	fontFormat: str = 'ttf'
	CPUlimit: int = 1

	doGlyphs = True
	doCID = True
	doSubset = True
	doSymbols = True
	doCleanUp = True

	listPathFilenamesTTFont: Iterable[Path] = frozenset()

	if doGlyphs:
		valetClonesRepository(pathFilenameFiraCodeGlyphsDEFAULT.parent)
		pathTTFont = smithyCastsFromGlyphs(pathFilenameFiraCodeGlyphsDEFAULT, 1, [fontFormat])
		listPathFilenamesTTFont = pathTTFont.glob(f"*.{fontFormat}")
		prepareGlyphs(listPathFilenamesTTFont, getAutohintArguments(pathFilenameFiraCode_build_ttfDEFAULT.read_text(encoding='utf-8')), CPUlimit=CPUlimit)
	else:
		pathTTFont = None

	if doCID:
		listPathFilenamesCID: frozenset[Path] = castCID(valetClonesRepository(pathRootAdobeHanDEFAULT), theStyles=[None], CPUlimit=CPUlimit)
	else:
		listPathFilenamesCID = frozenset((settingsPackage.pathWorkbench / 'SourceHanMono').glob('*.otf'))

	if doSubset:
		listPathFilenamesWorkbench: frozenset[Path] = valetCopiesToWorkbench(listPathFilenamesCID)
		listPathFilenamesSubsetCID: frozenset[Path] = subsetCID(subsetOptionsDEFAULT, theStyles=[None], fontFormat=fontFormat, CPUlimit=CPUlimit)
	else:
		listPathFilenamesWorkbench: frozenset[Path] = frozenset()

	if doSymbols:
		subsetSymbols(valetClonesRepository(pathRootJuliaMonoDEFAULT), subsetOptionsSymbolsDEFAULT, fontFormat=fontFormat, CPUlimit=CPUlimit)

	if doCleanUp:
		if pathTTFont:
			valetRemovesFiles(listPathFilenamesTTFont, pathTTFont)
		valetRemovesFiles(listPathFilenamesCID, next(iter(listPathFilenamesCID)).parent)
		valetRemovesFiles(listPathFilenamesWorkbench, settingsPackage.pathWorkbenchFonts)
		valetRemovesWorkbench()
