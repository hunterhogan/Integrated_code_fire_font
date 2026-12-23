"""Prepare CJK horizontal metrics and combine prepared TrueType fonts.

(AI generated docstring)

You can retain selected CJK characters, scale their font coordinates, and adjust horizontal
advance widths and side bearing values. Font merging combines already prepared TrueType fonts;
character selection, mapping changes, and metadata updates belong to other operations.

Contents
--------
Functions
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
		Retain the JuliaMono symbols that the western and CJK fonts do not map.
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
from fontTools.ttLib.tables import otTables
from functools import partial
from humpy_cytoolz import compose
from hunterMakesPy import raiseIfNone
from Integrated_Code_Fire import settingsPackage
from Integrated_Code_Fire.archivist import (
	archivistGetsGlyphNamesVerticalOnly, archivistMakesUnicodes, archivistMakesUnicodesCJK, archivistMakesUnicodesSymbols)
from itertools import chain, product as CartesianProduct, repeat, starmap
from more_itertools import consume
from operator import attrgetter, eq, itemgetter, methodcaller
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING
import uharfbuzz

if TYPE_CHECKING:
	from collections.abc import Iterable
	from fontTools.cffLib import CharStrings, PrivateDict
	from fontTools.misc.psCharStrings import T2CharString
	from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
	from fontTools.ttLib.tables._g_l_y_f import Glyph
	from fontTools.ttLib.tables.DefaultTable import DefaultTable
	from fontTools.ttLib.ttGlyphSet import _TTGlyphSet
	from typing import Literal

def machinistSubsetsSymbols(fontSymbols: TTFont, unicodesExisting: frozenset[int], subsetOptions: subset.Options, fontWestern: TTFont) -> None:
	"""Retain the symbols that an open JuliaMono font contributes, and fit them to the western font.

	Parameters
	----------
	fontSymbols : TTFont
		Open JuliaMono font to subset in place.
	unicodesExisting : frozenset[int]
		Code points of the western and CJK fonts.
	subsetOptions : subset.Options
		FontTools options controlling retained glyphs, layout features, and tables.
	fontWestern : TTFont
		Western font supplying the em size and text metrics.

	See Also
	--------
	`Integrated_Code_Fire.archivist.archivistMakesUnicodesSymbols`
		Select the retained code points.
	"""
	subsetter: subset.Subsetter = subset.Subsetter(subsetOptions)
	subsetter.populate(unicodes=archivistMakesUnicodesSymbols(archivistMakesUnicodes(fontSymbols), unicodesExisting))
	subsetter.subset(fontSymbols)
	unitsPerEm: int = fontWestern['head'].unitsPerEm
	if fontSymbols['head'].unitsPerEm != unitsPerEm:
		scaleUpem.scale_upem(fontSymbols, unitsPerEm)
	fontSymbols['maxp'].recalc(fontSymbols)
	boxOfMetricsText: tuple[str, ...] = ('sTypoAscender', 'sTypoDescender', 'sTypoLineGap', 'sxHeight', 'sCapHeight')
	metricsText: dict[str, int] = dict(zip(boxOfMetricsText, attrgetter(*boxOfMetricsText)(fontWestern['OS/2']), strict=True))
	yMin, yMax = attrgetter('yMin', 'yMax')(fontSymbols['head'])
	vars(fontSymbols['OS/2']).update(metricsText, usWinAscent=max(0, yMax), usWinDescent=max(0, -yMin))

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
	subsetter: subset.Subsetter = subset.Subsetter(subset.Options(
		glyph_names=True, layout_features='*', layout_scripts=layoutScripts, name_IDs=['*'],
		name_languages=['*'], name_legacy=True, notdef_outline=True, passthrough_tables=True))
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

	Feature Records
	---------------
	`Merger` appends the feature records of each font, so `machinistSortsFeatureRecords` sorts them
	by feature tag, as the OpenType specification recommends.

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
	headFlagsHinting: int = 0b0001_1100
	boxOfFonts: list[TTFont] = list(map(TTFont, pathFilenamesFonts))
	consume(map(partial(_alignScripts, boxOfFonts), ['GSUB', 'GPOS']))
	with TemporaryDirectory() as directory:
		pathFilenamesMerge: list[Path] = list(map(Path(directory).joinpath, map('{}.ttf'.format, range(len(boxOfFonts)))))
		consume(map(TTFont.save, boxOfFonts, pathFilenamesMerge, strict=True))
		ttFont: TTFont = Merger().merge(pathFilenamesMerge)
	ttFontFirst: TTFont = boxOfFonts[0]
	ttFont['head'].flags = (ttFont['head'].flags & ~headFlagsHinting) | (ttFontFirst['head'].flags & headFlagsHinting)
	ttFont['OS/2'].xAvgCharWidth = ttFontFirst['OS/2'].xAvgCharWidth
	_copyFeatureParams(ttFont, ttFontFirst)
	machinistSortsFeatureRecords(ttFont)
	return ttFont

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

def _copyFeatureParams(ttFont: TTFont, ttFontFirst: TTFont) -> None:
	lookupFeatureParams: dict[str, otTables.FeatureParams | None] = dict(map(attrgetter('FeatureTag', 'Feature.FeatureParams')
		, ttFontFirst['GSUB'].table.FeatureList.FeatureRecord))
	featureRecords: list[otTables.FeatureRecord] = ttFont['GSUB'].table.FeatureList.FeatureRecord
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
