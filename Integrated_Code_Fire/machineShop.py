"""Prepare CJK horizontal metrics and combine prepared TrueType fonts.

(AI generated docstring)

You can retain selected CJK characters, scale their font coordinates, and adjust horizontal
advance widths and side bearing values. Font merging combines already prepared TrueType fonts;
character selection, mapping changes, and metadata updates belong to other operations.

Contents
--------
Functions
	machinistMergesSymbols
		Add the characters and features of a prepared JuliaMono font to a prepared western font.
	machinistMergesTTFFonts
		Combine prepared TrueType fonts into one open font.
	machinistModifiesSideBearings
		Center each CJK glyph in a full-width or half-width cell of an open font.
	machinistNarrowsGlyphs
		Map each selected code point to its own one-cell glyph in an open TrueType CJK font.
	machinistRemovesFeatures
		Remove features from the layout tables of an open font.
	machinistSortsFeatureRecords
		Sort the feature records of the layout tables of an open font by feature tag.
	machinistSubsetsCID
		Retain selected CJK characters and apply the configured scale and spacing.
	machinistSubsetsLocale
		Keep the mapped CJK repertoire and the substitutions of one locale's language.
	machinistSubsetsSymbols
		Retain the JuliaMono characters that the CJK font does not map.
"""
from __future__ import annotations

from copy import deepcopy
from fontTools import subset
from fontTools.merge import Merger
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import scaleUpem, TTFont
from fontTools.ttLib.reorderGlyphs import reorderGlyphs
from fontTools.ttLib.tables import otTables
from functools import partial
from humpyToolz import complement, compose, filterKey, filterValue
from hunterMakesPy import raiseIfNone
from Integrated_Code_Fire import settingsPackage
from Integrated_Code_Fire.archivist import archivistGetsGlyphNamesVerticalOnly, archivistMakesUnicodes, archivistMakesUnicodesCJK
from itertools import chain, compress, filterfalse, product as CartesianProduct, repeat, starmap
from more_itertools import consume
from operator import attrgetter, eq, itemgetter, methodcaller
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING
import uharfbuzz

if TYPE_CHECKING:
	from collections.abc import Iterable, Mapping, Sequence
	from fontTools.cffLib import CharStrings, PrivateDict
	from fontTools.misc.psCharStrings import T2CharString
	from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
	from fontTools.ttLib.tables._g_l_y_f import Glyph
	from fontTools.ttLib.tables.DefaultTable import DefaultTable
	from fontTools.ttLib.tables.otBase import BaseTable
	from fontTools.ttLib.ttGlyphSet import _TTGlyphSet
	from typing import Any, Literal

def machinistSubsetsSymbols(fontSymbols: TTFont, unicodesCJK: frozenset[int], subsetOptions: subset.Options, fontWestern: TTFont) -> None:
	"""Retain the characters that the CJK font does not map, and fit them to the western font.

	(AI generated docstring)

	You can prepare JuliaMono for `machinistMergesSymbols`, which gives the western font priority. The
	subset retains the characters that the western font also maps, because layout rules of JuliaMono
	use them. The features in `settingsPackage.featureTagsAutomatic` are changed so that they do not
	replace glyphs in text that has only characters of the western font. The features in
	`settingsPackage.featureTagsJuliaMono` receive new tags, because the western font uses the former
	tags for other features.

	Parameters
	----------
	fontSymbols : TTFont
		Open JuliaMono font to subset in place.
	unicodesCJK : frozenset[int]
		Code points of the CJK font, which the subset must not map.
	subsetOptions : subset.Options
		FontTools options controlling retained glyphs, layout features, and tables.
	fontWestern : TTFont
		Western font that has priority and supplies the em size and the vertical metrics.
	"""
	_yieldLookups(fontSymbols, archivistMakesUnicodes(fontWestern))
	subsetter: subset.Subsetter = subset.Subsetter(subsetOptions)
	subsetter.populate(unicodes=archivistMakesUnicodes(fontSymbols) - unicodesCJK)
	subsetter.subset(fontSymbols)
	consume(map(_renameFeature, _getFeatureRecords(fontSymbols, 'GSUB', 'GPOS')))
	machinistSortsFeatureRecords(fontSymbols)
	unitsPerEm: int = fontWestern['head'].unitsPerEm
	if fontSymbols['head'].unitsPerEm != unitsPerEm:
		scaleUpem.scale_upem(fontSymbols, unitsPerEm)
	fontSymbols['maxp'].recalc(fontSymbols)
	consume(starmap(partial(_copyMetrics, fontWestern, fontSymbols), [
		('OS/2', ('sTypoAscender', 'sTypoDescender', 'sTypoLineGap', 'sxHeight', 'sCapHeight', 'usWinAscent', 'usWinDescent'))
		, ('hhea', ('ascent', 'descent', 'lineGap'))
	]))

def _copyMetrics(fontWestern: TTFont, fontSymbols: TTFont, tableTag: str, boxOfMetrics: tuple[str, ...]) -> None:
	vars(fontSymbols[tableTag]).update(zip(boxOfMetrics, attrgetter(*boxOfMetrics)(fontWestern[tableTag]), strict=True))

def _getFeatureRecords(ttFont: TTFont, *tableTags: str) -> list[otTables.FeatureRecord]:
	return list(chain.from_iterable(map(attrgetter('table.FeatureList.FeatureRecord'), map(ttFont.__getitem__, tableTags))))

def _yieldLookups(fontSymbols: TTFont, unicodesWestern: frozenset[int]) -> None:
	cmap: dict[int, str] = raiseIfNone(fontSymbols.getBestCmap())
	glyphNames: frozenset[str] = frozenset(map(cmap.__getitem__, unicodesWestern.intersection(cmap)))
	boxOf次Lookup: frozenset[int] = frozenset(chain.from_iterable(map(attrgetter('Feature.LookupListIndex')
		, filter(compose(settingsPackage.featureTagsAutomatic.__contains__, attrgetter('FeatureTag')), _getFeatureRecords(fontSymbols, 'GSUB')))))
	consume(map(partial(_yieldLookup, glyphNames), map(fontSymbols['GSUB'].table.LookupList.Lookup.__getitem__, boxOf次Lookup)))

def _yieldLookup(glyphNames: frozenset[str], lookup: Any) -> None:
	lookup.SubTable = list(chain.from_iterable(map(partial(_yieldSubTable, glyphNames), lookup.SubTable)))
	lookup.SubTableCount = len(lookup.SubTable)

def _yieldSubTable(glyphNames: frozenset[str], subTable: Any) -> list[BaseTable]:
	if hasattr(subTable, 'mapping'):
		subTable.mapping = filterKey(complement(glyphNames.__contains__), subTable.mapping)
	elif hasattr(subTable, 'ligatures'):
		subTable.ligatures = dict(starmap(partial(_yieldLigatures, glyphNames), subTable.ligatures.items()))
	elif hasattr(subTable, 'ChainSubRuleSet'):
		consume(map(partial(_yieldRules, glyphNames), compress(subTable.ChainSubRuleSet, map(glyphNames.__contains__, subTable.Coverage.glyphs))))
	else:
		# NOTE The first subtable that matches ends the lookup, so a copy without substitutions keeps the western glyphs.
		subTableWestern: Any = deepcopy(subTable)
		vars(subTableWestern).update(SubstLookupRecord=[], SubstCount=0)
		coverages: list[otTables.Coverage] = [*subTableWestern.BacktrackCoverage, *subTableWestern.InputCoverage, *subTableWestern.LookAheadCoverage]
		consume(map(setattr, coverages, repeat('glyphs'), map(list, map(partial(filter, glyphNames.__contains__), map(attrgetter('glyphs'), coverages)))))
		if all(map(attrgetter('glyphs'), coverages)):
			return [subTableWestern, subTable]
	return [subTable]

def _yieldLigatures(glyphNames: frozenset[str], glyphName: str, ligatures: list[BaseTable]) -> tuple[str, list[BaseTable]]:
	if glyphName in glyphNames:
		return glyphName, list(filterfalse(compose(glyphNames.issuperset, attrgetter('Component')), ligatures))
	return glyphName, ligatures

def _yieldRules(glyphNames: frozenset[str], ruleSet: Any) -> None:
	ruleSet.ChainSubRule = list(filterfalse(compose(glyphNames.issuperset, chain.from_iterable, attrgetter('Backtrack', 'Input', 'LookAhead')), ruleSet.ChainSubRule))
	ruleSet.ChainSubRuleCount = len(ruleSet.ChainSubRule)

def _renameFeature(featureRecord: otTables.FeatureRecord) -> None:
	featureTag: str = settingsPackage.featureTagsJuliaMono.get(featureRecord.FeatureTag, featureRecord.FeatureTag)
	if featureTag != featureRecord.FeatureTag:
		featureRecord.FeatureTag = featureTag
		if featureRecord.Feature.FeatureParams:
			featureParams: otTables.FeatureParamsCharacterVariants = otTables.FeatureParamsCharacterVariants()
			vars(featureParams).update(Format=0, FeatUILabelNameID=featureRecord.Feature.FeatureParams.UINameID, FeatUITooltipTextNameID=0
				, SampleTextNameID=0, NumNamedParameters=0, FirstParamUILabelNameID=0, CharCount=0, Character=[])
			featureRecord.Feature.FeatureParams = featureParams

def machinistNarrowsGlyphs(ttFont: TTFont, unicodesWidthHalf: frozenset[int], width: int) -> None:
	"""Map each selected code point to its own one-cell glyph in an open TrueType CJK font.

	Parameters
	----------
	ttFont : TTFont
		Open CJK font with TrueType outlines, each centered in its cell.
	unicodesWidthHalf : frozenset[int]
		Code points to receive one-cell glyphs. Code points that the font does not map are ignored.
	width : int
		Advance width of a full-width cell. A half-width cell is `width // 2`.

	Input Mutation
	--------------
	Each mapped code point in `unicodesWidthHalf` is mapped to a new glyph, named `uni` and its
	hexadecimal code point, with the advance `width // 2`. The new glyph copies the outline of the
	former glyph, centered in the half-width cell, and an outline wider than the half-width cell
	is also halved horizontally. The former glyphs remain for the other code points and the layout
	features that use them. The font remains open and is not saved.
	"""
	cmap: dict[int, str] = raiseIfNone(ttFont.getBestCmap())
	unicodes: frozenset[int] = unicodesWidthHalf.intersection(cmap)
	lookupGlyphNames: dict[int, str] = dict(zip(unicodes, map('uni{:04X}'.format, unicodes), strict=True))
	ttFont.setGlyphOrder([*ttFont.getGlyphOrder(), *lookupGlyphNames.values()])
	consume(map(partial(_narrowGlyph, ttFont, width), map(cmap.__getitem__, lookupGlyphNames), lookupGlyphNames.values(), strict=True))
	consume(map(methodcaller('update', lookupGlyphNames), map(attrgetter('cmap'), filter(methodcaller('isUnicode'), ttFont['cmap'].tables))))

def _narrowGlyph(ttFont: TTFont, width: int, glyphNameSource: str, glyphName: str) -> None:
	widthHalf: int = width // 2
	glyphSet: _TTGlyphSet = ttFont.getGlyphSet()
	boundsPen: BoundsPen = BoundsPen(glyphSet)
	glyphSet[glyphNameSource].draw(boundsPen)
	xMin, _yMin, xMax, _yMax = boundsPen.bounds or (0, 0, 0, 0)
	scale: float = 1
	if widthHalf < xMax - xMin:
		scale = 1 / 2
	pen: TTGlyphPen = TTGlyphPen()
	glyphSet[glyphNameSource].draw(TransformPen(pen, (scale, 0, 0, 1, (widthHalf - scale * width) / 2, 0)))
	glyph: Glyph = pen.glyph()
	glyph.recalcBounds(ttFont['glyf'])
	ttFont['glyf'][glyphName] = glyph
	ttFont['hmtx'][glyphName] = (widthHalf, glyph.xMin)

def _makeOptionsSubset(layoutScripts: list[str]) -> subset.Options:
	return subset.Options(
		glyph_names=True, layout_features='*', layout_scripts=layoutScripts, name_IDs=['*'],
		name_languages=['*'], name_legacy=True, notdef_outline=True, passthrough_tables=True, retain_all_variation_sequences=True)

def machinistSubsetsLocale(fontCJK: TTFont, BCP47: str) -> None:
	"""Keep the mapped CJK repertoire and the substitutions of one locale's language.

	Parameters
	----------
	fontCJK : TTFont
		Open prepared CJK font to subset in place.
	BCP47 : str
		BCP 47 language tag of the locale. Each script keeps its default language system and each
		language system whose OpenType tag `uharfbuzz.ot_tag_to_language` maps to `BCP47`.
	"""
	scriptRecords: list[otTables.ScriptRecord] = fontCJK['GSUB'].table.ScriptList.ScriptRecord
	languageTags: frozenset[str] = frozenset(filter(compose(partial(eq, BCP47.casefold()), uharfbuzz.ot_tag_to_language, str)
		, map(attrgetter('LangSysTag'), chain.from_iterable(map(attrgetter('Script.LangSysRecord'), scriptRecords)))))
	layoutScripts: list[str] = list(map('.'.join, CartesianProduct(map(attrgetter('ScriptTag'), scriptRecords), ['dflt', *languageTags])))
	subsetter: subset.Subsetter = subset.Subsetter(_makeOptionsSubset(layoutScripts))
	unicodes: set[int] = set(archivistMakesUnicodes(fontCJK))
	cmapVariation: CmapSubtable | None = fontCJK['cmap'].getcmap(0, 5)
	if cmapVariation is not None:
		unicodes.update(cmapVariation.uvsDict)
	subsetter.populate(unicodes=unicodes)
	subsetter.subset(fontCJK)

def machinistSubsetsCID(pathFilename: Path, unicodesWestern: Iterable[int], subsetOptions: subset.Options) -> TTFont:
	"""Retain the CJK characters the merged font needs and prepare their em size and metrics.

	(AI generated docstring)

	Parameters
	----------
	pathFilename : Path
		CJK font with CFF outlines and the expected source dimensions.
	unicodesWestern : Iterable[int]
		Code points of the western fonts, which the CJK font must not map.
	subsetOptions : subset.Options
		FontTools options controlling retained layout features, names, and tables.

	Returns
	-------
	ttFont : TTFont
		Open subset font with the configured em size and horizontal spacing. The caller saves
		and closes the font. The source file is retained.

	See Also
	--------
	`Integrated_Code_Fire.archivist.archivistMakesUnicodesCJK`
		Select the retained code points from the font's own character map and vertical glyph forms.
	`machinistModifiesSideBearings`
		Inspect the horizontal spacing adjustment applied after subsetting.
	`machinistRemovesFeatures`
		Inspect the removal of the vertical features before subsetting.

	Vertical Forms
	--------------
	The vertical features are removed before subsetting. Otherwise, the subsetter would retain each
	vertical glyph form that a vertical feature substitutes for a retained glyph.
	"""
	ttFont: TTFont = TTFont(pathFilename)
	unicodesCJK: frozenset[int] = archivistMakesUnicodesCJK(ttFont['cmap'].buildReversed(), unicodesWestern
		, archivistGetsGlyphNamesVerticalOnly(ttFont))
	machinistRemovesFeatures(ttFont, settingsPackage.featureTagsVertical)
	subsetter: subset.Subsetter = subset.Subsetter(subsetOptions)
	subsetter.populate(unicodes=unicodesCJK)
	subsetter.subset(ttFont)
	if settingsPackage.unitsPerEm != 1000:
		scaleUpem.scale_upem(ttFont, settingsPackage.unitsPerEm)
	machinistModifiesSideBearings(ttFont, settingsPackage.width)
	return ttFont

def machinistModifiesSideBearings(ttFont: TTFont, width: int) -> None:
	"""Center each CJK glyph in a full-width or half-width cell of an open CFF font.

	(AI generated docstring)

	Parameters
	----------
	ttFont : TTFont
		Open CJK font with CFF outlines whose horizontal metrics and outlines are to change.
	width : int
		Advance width of a full-width cell. A half-width cell is `width // 2`.

	Input Mutation
	--------------
	Glyphs with an advance of one em receive the full-width cell; other glyphs with an advance
	receive the half-width cell. Each outline moves horizontally by half the change in advance,
	and the left side bearing moves with it. Zero-width glyphs retain their metrics and outlines.
	The font remains open and is not saved.
	"""
	charStrings: CharStrings = ttFont['CFF '].cff.topDictIndex[0].CharStrings
	glyphSet: _TTGlyphSet = ttFont.getGlyphSet()
	unitsPerEm: int = ttFont['head'].unitsPerEm
	for glyphName, glyph in glyphSet.items():
		if glyph.width != 0:
			widthCell: int = width
			if glyph.width < unitsPerEm:
				widthCell //= 2
			addend: int = (widthCell - glyph.width) // 2

			ttFont['hmtx'][glyphName] = (widthCell, glyph.lsb + addend)

			# NOTE In a CID-keyed font, each glyph has the `private` of its own font dictionary, and the new charstring needs it.
			charString: T2CharString = charStrings[glyphName]
			private: PrivateDict = raiseIfNone(charString.private)
			# NOTE `T2CharStringPen` writes its width as is, but a charstring stores its width as the difference from `nominalWidthX`.
			pen: T2CharStringPen = T2CharStringPen(widthCell - raiseIfNone(private.nominalWidthX), None)
			glyph.draw(TransformPen(pen, (1, 0, 0, 1, addend, 0)))
			charStrings[glyphName] = pen.getCharString(private, charString.globalSubrs)

def machinistMergesTTFFonts(*pathFilenamesFonts: Path) -> TTFont:
	"""Combine prepared TrueType font files into one open font.

	(AI generated docstring)

	Parameters
	----------
	*pathFilenamesFonts : Path
		Fonts to combine, in merge order. Supply fonts with compatible em sizes and TrueType
		outlines. Character coverage and spacing should already be prepared.

	Returns
	-------
	ttFont : TTFont
		Merged font containing glyphs and layout data from the inputs. The caller sets release
		metadata, saves the font, and closes the font. Input files are retained.

	Scripts and Languages
	---------------------
	A shaper applies only the features of one script and language system to each run of text, and
	`Merger` merges only the systems that each font defines. Before the merge, every input font
	therefore receives each script and language system that any input font defines in the same layout
	table. A new script copies the `DFLT` script of the font, and a new language system copies the
	default language system of the script. As a result, the ligatures of a western font also form in
	a run of CJK text. The changed fonts are saved as temporary copies, which are removed after the
	merge.

	Average Width
	-------------
	The merged font keeps `OS/2.xAvgCharWidth` of the first font. `Merger` would calculate the mean of
	all glyphs, which is not the width of one cell.

	Feature Records
	---------------
	`Merger` appends the feature records of each font, so `machinistSortsFeatureRecords` sorts them
	by feature tag, as the OpenType specification recommends. Each `GSUB` feature that has a name,
	such as a stylistic set, keeps the name from the first input font that names the feature.

	Hinting
	-------
	The merged font keeps the TrueType instructions of the first font only. `Merger` combines bits 2
	and 3 of `head.flags` with AND and bit 4 with OR, so the merged font receives bits 2, 3, and 4
	of the first font instead.

	See Also
	--------
	`Integrated_Code_Fire.go.goMerge`
		Merge the configured western and CJK combinations and save release font files.
	"""
	return _mergeFonts(list(map(TTFont, pathFilenamesFonts)))

def _mergeFonts(boxOfFonts: Sequence[TTFont]) -> TTFont:
	headFlagsHinting: int = 0b0001_1100
	consume(map(partial(_alignScripts, boxOfFonts), ['GSUB', 'GPOS']))
	with TemporaryDirectory() as directory:
		pathFilenamesMerge: list[Path] = list(map(Path(directory).joinpath, map('{}.ttf'.format, range(len(boxOfFonts)))))
		consume(map(TTFont.save, boxOfFonts, pathFilenamesMerge, strict=True))
		ttFont: TTFont = Merger().merge(pathFilenamesMerge)
	ttFontFirst: TTFont = boxOfFonts[0]
	ttFont['head'].flags = (ttFont['head'].flags & ~headFlagsHinting) | (ttFontFirst['head'].flags & headFlagsHinting)
	ttFont['OS/2'].xAvgCharWidth = ttFontFirst['OS/2'].xAvgCharWidth
	_copyFeatureParams(ttFont, boxOfFonts)
	machinistSortsFeatureRecords(ttFont)
	return ttFont

def machinistMergesSymbols(pathFilenameWestern: Path, pathFilenameSymbols: Path) -> TTFont:
	"""Add the characters and features of a prepared JuliaMono font to a prepared western font.

	The western font has priority. It supplies each character that both fonts map, and the layout
	rules of JuliaMono that name such a character use the western glyph.

	Parameters
	----------
	pathFilenameWestern : Path
		Prepared western font.
	pathFilenameSymbols : Path
		Prepared JuliaMono subset from `machinistSubsetsSymbols`.

	Returns
	-------
	ttFont : TTFont
		Open western font with the glyphs, features, and feature names of both fonts. The caller saves
		and closes the font.

	Lookup Order
	------------
	A shaper applies lookups in order. In `GSUB`, the first match prevents later matches, so for an
	optional feature that both fonts have, the western lookups precede the JuliaMono lookups. The
	other JuliaMono lookups are first, because the western ligatures would otherwise replace their
	input. Those of the features in `settingsPackage.featureTagsAutomatic` do not change text that has
	only western characters: see `machinistSubsetsSymbols`. In `GPOS`, the last match prevails, so the
	western lookups are last.
	"""
	fontWestern: TTFont = TTFont(pathFilenameWestern)
	fontSymbols: TTFont = TTFont(pathFilenameSymbols)
	unicodesWestern: frozenset[int] = archivistMakesUnicodes(fontWestern)
	glyphNamesUnused: frozenset[str] = frozenset(map(raiseIfNone(fontSymbols.getBestCmap()).__getitem__, unicodesWestern & archivistMakesUnicodes(fontSymbols)))
	lookupGlyphNames: dict[str, str] = _makeLookupGlyphNames(fontWestern, fontSymbols)
	consume(map(partial(_moveFeatureName, fontSymbols, fontWestern)
		, filter(None, map(attrgetter('Feature.FeatureParams'), _getFeatureRecords(fontSymbols, 'GSUB', 'GPOS')))))
	consume(starmap(dict[int, str].pop, CartesianProduct(
		map(attrgetter('cmap'), filter(methodcaller('isUnicode'), fontSymbols['cmap'].tables)), unicodesWestern, [None])))
	consume(map(methodcaller('prune_lookups'), starmap(TTFont.__getitem__, CartesianProduct([fontWestern, fontSymbols], ['GSUB', 'GPOS']))))
	lookupPriorities: dict[str, list[int]] = {
		'GSUB': _makePriorities(fontWestern, fontSymbols)
		, 'GPOS': [1] * len(fontWestern['GPOS'].table.LookupList.Lookup) + [0] * len(fontSymbols['GPOS'].table.LookupList.Lookup)
	}

	with TemporaryDirectory() as directory:
		pathFilenameMerge: Path = Path(directory) / 'merge.ttf'
		_mergeFonts([fontWestern, fontSymbols]).save(pathFilenameMerge)
		ttFont: TTFont = TTFont(pathFilenameMerge, lazy=False)
	glyphOrder: list[str] = ttFont.getGlyphOrder()
	glyphOrderSymbols: list[str] = glyphOrder[len(fontWestern.getGlyphOrder()):None]
	consume(map(partial(_renameGlyphs, dict(zip(glyphOrderSymbols, map(lookupGlyphNames.get, fontSymbols.getGlyphOrder(), glyphOrderSymbols, strict=True), strict=True)))
		, [ttFont['GDEF'].table.MarkGlyphSetsDef, ttFont['GSUB'].table.LookupList, ttFont['GPOS'].table.LookupList]))
	reorderGlyphs(ttFont, glyphOrder)
	consume(starmap(partial(_sortLookups, ttFont), lookupPriorities.items()))

	subsetter: subset.Subsetter = subset.Subsetter(_makeOptionsSubset(['*']))
	subsetter.populate(unicodes=archivistMakesUnicodes(ttFont), glyphs=frozenset(glyphOrder).difference(
		compress(glyphOrderSymbols, map(glyphNamesUnused.__contains__, fontSymbols.getGlyphOrder()))))
	subsetter.subset(ttFont)
	return ttFont

def _makeLookupGlyphNames(fontWestern: TTFont, fontSymbols: TTFont) -> dict[str, str]:
	cmap: dict[int, str] = raiseIfNone(fontSymbols.getBestCmap())
	cmapWestern: dict[int, str] = raiseIfNone(fontWestern.getBestCmap())
	unicodes: frozenset[int] = frozenset(cmap).intersection(cmapWestern).difference(settingsPackage.cmapUpdates)
	marksUnpositioned: frozenset[str] = _getGlyphNamesMark(fontWestern) - _getGlyphNamesPositioned(fontWestern)
	return filterValue(complement(marksUnpositioned.__contains__)
		, dict(zip(map(cmap.__getitem__, unicodes), map(cmapWestern.__getitem__, unicodes), strict=True)))

def _getGlyphNamesMark(ttFont: TTFont) -> frozenset[str]:
	glyphClassMark: int = 3
	return frozenset(filterValue(partial(eq, glyphClassMark), ttFont['GDEF'].table.GlyphClassDef.classDefs))

def _getGlyphNamesPositioned(ttFont: TTFont) -> frozenset[str]:
	lookupTypeMarkBase: int = 4
	return frozenset(chain.from_iterable(map(attrgetter('MarkCoverage.glyphs'), chain.from_iterable(map(attrgetter('SubTable')
		, filter(compose(partial(eq, lookupTypeMarkBase), attrgetter('LookupType')), ttFont['GPOS'].table.LookupList.Lookup))))))

def _moveFeatureName(fontSymbols: TTFont, fontWestern: TTFont, featureParams: otTables.FeatureParams) -> None:
	attributeNameID: str = 'UINameID'
	if hasattr(featureParams, 'FeatUILabelNameID'):
		attributeNameID = 'FeatUILabelNameID'
	name: str = raiseIfNone(fontSymbols['name'].getDebugName(getattr(featureParams, attributeNameID)))
	setattr(featureParams, attributeNameID, fontWestern['name'].addMultilingualName({'en': name}, mac=False, minNameID=256))

def _makePriorities(fontWestern: TTFont, fontSymbols: TTFont) -> list[int]:
	featureTags: frozenset[str] = frozenset(map(attrgetter('FeatureTag'), _getFeatureRecords(fontWestern, 'GSUB'))) - settingsPackage.featureTagsAutomatic
	boxOf次Lookup: frozenset[int] = frozenset(chain.from_iterable(map(attrgetter('Feature.LookupListIndex')
		, filter(compose(featureTags.__contains__, attrgetter('FeatureTag')), _getFeatureRecords(fontSymbols, 'GSUB')))))
	return [*repeat(1, len(fontWestern['GSUB'].table.LookupList.Lookup))
		, *map((2).__mul__, map(boxOf次Lookup.__contains__, range(len(fontSymbols['GSUB'].table.LookupList.Lookup))))]

def _renameGlyphs(lookupGlyphNames: Mapping[str, str], node: object) -> object:
	if isinstance(node, str):
		return lookupGlyphNames.get(node, node)
	if isinstance(node, list):
		return list(map(partial(_renameGlyphs, lookupGlyphNames), node))
	if isinstance(node, dict):
		return dict(zip(map(partial(_renameGlyphs, lookupGlyphNames), node), map(partial(_renameGlyphs, lookupGlyphNames), node.values()), strict=True))
	if hasattr(node, '__dict__'):
		vars(node).update(zip(vars(node), map(partial(_renameGlyphs, lookupGlyphNames), vars(node).values()), strict=True))
	return node

def _sortLookups(ttFont: TTFont, tableTag: Literal['GSUB', 'GPOS'], priorities: Sequence[int]) -> None:
	table: otTables.GSUB | otTables.GPOS = ttFont[tableTag].table
	#=SIN= sorted: the order of lookups is the order in which a shaper applies them.
	indicesSorted: list[int] = sorted(range(len(priorities)), key=priorities.__getitem__)
	table.LookupList.Lookup[:] = list(map(table.LookupList.Lookup.__getitem__, indicesSorted))
	consume(map(methodcaller('mapLookups', dict(zip(indicesSorted, range(len(priorities)), strict=True))), [table.LookupList, table.FeatureList]))
	#=SIN= sort: the OpenType specification requires each feature to list its lookups in increasing order.
	consume(map(list[int].sort, map(attrgetter('Feature.LookupListIndex'), table.FeatureList.FeatureRecord)))

def _alignScripts(boxOfFonts: Iterable[TTFont], tableTag: str) -> None:
	scriptLists: list[otTables.ScriptList] = list(map(attrgetter('table.ScriptList'), map(itemgetter(tableTag), boxOfFonts)))
	scriptTags: frozenset[str] = frozenset(map(attrgetter('ScriptTag'), chain.from_iterable(map(attrgetter('ScriptRecord'), scriptLists))))
	consume(starmap(_addScript, CartesianProduct(scriptLists, scriptTags)))
	consume(map(partial(_alignLanguages, scriptLists), scriptTags))

def _alignLanguages(scriptLists: Iterable[otTables.ScriptList], scriptTag: str) -> None:
	scripts: list[otTables.Script] = list(map(itemgetter(scriptTag), map(_getLookupScripts, scriptLists)))
	languageTags: frozenset[str] = frozenset(map(attrgetter('LangSysTag'), chain.from_iterable(map(attrgetter('LangSysRecord'), scripts))))
	consume(starmap(_addLanguage, CartesianProduct(filter(attrgetter('DefaultLangSys'), scripts), languageTags)))

def _getLookupScripts(scriptList: otTables.ScriptList) -> dict[str, otTables.Script]:
	return dict(map(attrgetter('ScriptTag', 'Script'), scriptList.ScriptRecord))

def _addScript(scriptList: otTables.ScriptList, scriptTag: str) -> None:
	lookupScripts: dict[str, otTables.Script] = _getLookupScripts(scriptList)
	if scriptTag not in lookupScripts:
		scriptRecord: otTables.ScriptRecord = otTables.ScriptRecord()
		scriptRecord.ScriptTag = scriptTag
		scriptRecord.Script = deepcopy(lookupScripts['DFLT'])
		scriptList.ScriptRecord.append(scriptRecord)

def _addLanguage(script: otTables.Script, languageTag: str) -> None:
	if languageTag not in map(attrgetter('LangSysTag'), script.LangSysRecord):
		langSysRecord: otTables.LangSysRecord = otTables.LangSysRecord()
		langSysRecord.LangSysTag = languageTag
		langSysRecord.LangSys = deepcopy(raiseIfNone(script.DefaultLangSys))
		script.LangSysRecord.append(langSysRecord)

def _copyFeatureParams(ttFont: TTFont, boxOfFonts: Sequence[TTFont]) -> None:
	lookupFeatureParams: dict[str, otTables.FeatureParams | None] = dict(map(attrgetter('FeatureTag', 'Feature.FeatureParams')
		, filter(attrgetter('Feature.FeatureParams'), chain.from_iterable(starmap(_getFeatureRecords, CartesianProduct(reversed(boxOfFonts), ['GSUB']))))))
	featureRecords: list[otTables.FeatureRecord] = _getFeatureRecords(ttFont, 'GSUB')
	consume(map(setattr, map(attrgetter('Feature'), featureRecords), repeat('FeatureParams')
		, map(lookupFeatureParams.get, map(attrgetter('FeatureTag'), featureRecords))))

def machinistRemovesFeatures(ttFont: TTFont, featureTags: frozenset[str]) -> None:
	"""Remove features from the `GSUB` and `GPOS` tables of an open font.

	(AI generated docstring)

	Parameters
	----------
	ttFont : TTFont
		Open font with `GSUB` and `GPOS` tables.
	featureTags : frozenset[str]
		Tags of the features to remove from both tables.

	Input Mutation
	--------------
	The features are removed for every script and language. The lookups and glyphs that only these
	features use remain until the font is subset. The font remains open and is not saved.
	"""
	layoutTables: tuple[DefaultTable, ...] = (ttFont['GSUB'], ttFont['GPOS'])
	featureTagsFont: frozenset[str] = frozenset(map(attrgetter('FeatureTag')
		, chain.from_iterable(map(attrgetter('table.FeatureList.FeatureRecord'), layoutTables))))
	consume(map(methodcaller('subset_feature_tags', featureTagsFont - featureTags), layoutTables))

def machinistSortsFeatureRecords(ttFont: TTFont) -> None:
	"""Sort the feature records of the `GSUB` and `GPOS` tables of an open font by feature tag.

	(AI generated docstring)

	Parameters
	----------
	ttFont : TTFont
		Open font whose layout tables are to change.

	Input Mutation
	--------------
	Each `FeatureList` is sorted by feature tag; records with the same tag keep their order. Every
	feature index that points into a `FeatureList` follows its record: the indices of the language
	systems and of the feature variations. The features, their lookups, and shaping do not change.
	The font remains open and is not saved.
	"""
	noRequiredFeature: int = 0xFFFF
	tableTags: tuple[Literal['GSUB', 'GPOS'], ...] = ('GSUB', 'GPOS')
	for tableTag in tableTags:
		if tableTag in ttFont:
			table: otTables.GSUB | otTables.GPOS = ttFont[tableTag].table
			featureRecords: list[otTables.FeatureRecord] = table.FeatureList.FeatureRecord
			indicesSorted: list[int] = sorted(range(len(featureRecords)), key=lambda index: featureRecords[index].FeatureTag)
			indexSortedFromIndex: dict[int, int] = dict(zip(indicesSorted, range(len(indicesSorted)), strict=True))
			table.FeatureList.FeatureRecord = [featureRecords[index] for index in indicesSorted]

			for scriptRecord in table.ScriptList.ScriptRecord:
				for langSys in filter(None, [scriptRecord.Script.DefaultLangSys, *map(attrgetter('LangSys'), scriptRecord.Script.LangSysRecord)]):
					langSys.FeatureIndex = sorted(map(indexSortedFromIndex.__getitem__, langSys.FeatureIndex))
					if langSys.ReqFeatureIndex != noRequiredFeature:
						langSys.ReqFeatureIndex = indexSortedFromIndex[langSys.ReqFeatureIndex]

			featureVariations: otTables.FeatureVariations | None = getattr(table, 'FeatureVariations', None)
			if featureVariations is not None:
				for featureVariationRecord in featureVariations.FeatureVariationRecord:
					substitutionRecords: list[otTables.FeatureTableSubstitutionRecord] = featureVariationRecord.FeatureTableSubstitution.SubstitutionRecord
					for substitutionRecord in substitutionRecords:
						substitutionRecord.FeatureIndex = indexSortedFromIndex[substitutionRecord.FeatureIndex]
					substitutionRecords.sort(key=attrgetter('FeatureIndex'))
