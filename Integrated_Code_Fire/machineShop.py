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
	machinistRemovesFeatures
		Remove features from the layout tables of an open font.
	machinistSortsFeatureRecords
		Sort the feature records of the layout tables of an open font by feature tag.
	machinistSubsetsCID
		Retain selected CJK characters and apply the configured scale and spacing.
"""
from __future__ import annotations

from fontTools import subset
from fontTools.merge import Merger
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import scaleUpem, TTFont
from humpy_cytoolz import keyfilter
from hunterMakesPy import raiseIfNone
from Integrated_Code_Fire import headFlagsHinting, settingsPackage
from Integrated_Code_Fire.archivist import archivistGetsGlyphNamesVerticalOnly, archivistMakesUnicodes, archivistMakesUnicodesCJK
from itertools import chain
from more_itertools import consume
from operator import attrgetter, methodcaller
from typing import TYPE_CHECKING
import regex

if TYPE_CHECKING:
	from collections.abc import Iterable
	from fontTools.cffLib import CharStrings, PrivateDict
	from fontTools.misc.psCharStrings import T2CharString
	from fontTools.ttLib.tables import otTables
	from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
	from fontTools.ttLib.tables.DefaultTable import DefaultTable
	from fontTools.ttLib.ttGlyphSet import _TTGlyphSet
	from pathlib import Path
	from typing import Literal

def machinistSubsetsMath(fontMath: TTFont, unicodesExisting: frozenset[int], fontWestern: TTFont) -> None:
	"""Keep unmapped standalone math symbols and scale the open JuliaMono font.

	Parameters
	----------
	fontMath : TTFont
		Open JuliaMono font to subset in place.
	unicodesExisting : frozenset[int]
		Code points provided by the western and CJK fonts.
	fontWestern : TTFont
		Western font supplying the coordinate scale and text metrics.
	"""
	subsetter: subset.Subsetter = subset.Subsetter(subset.Options(
		bidi_closure=False, glyph_names=True, hinting=False, layout_features=[]))
	mathSymbol: regex.Pattern[str] = regex.compile(r'(?V1)[\p{Math}--[\p{M}\p{Cf}]]')
	unicodes: frozenset[int] = archivistMakesUnicodes(fontMath) - unicodesExisting
	subsetter.populate(unicodes=filter(lambda unicode: mathSymbol.fullmatch(chr(unicode)), unicodes))
	subsetter.subset(fontMath)
	unitsPerEm: int = fontWestern['head'].unitsPerEm
	if fontMath['head'].unitsPerEm != unitsPerEm:
		scaleUpem.scale_upem(fontMath, unitsPerEm)
	fontMath['maxp'].recalc(fontMath)
	boxOfMetricsText: tuple[str, ...] = ('sTypoAscender', 'sTypoDescender', 'sTypoLineGap', 'sxHeight', 'sCapHeight')
	metricsText: dict[str, int] = dict(zip(boxOfMetricsText, attrgetter(*boxOfMetricsText)(fontWestern['OS/2']), strict=True))
	yMin, yMax = attrgetter('yMin', 'yMax')(fontMath['head'])
	vars(fontMath['OS/2']).update(metricsText, usWinAscent=max(0, yMax), usWinDescent=max(0, -yMin))

def machinistSubsetsLocale(fontCJK: TTFont, languageOpenType: str) -> None:
	"""Keep the mapped CJK repertoire and the selected locale's substitutions.

	Parameters
	----------
	fontCJK : TTFont
		Open prepared CJK font to subset in place.
	languageOpenType : str
		OpenType language system tag of the locale.
	"""
	scriptTags: tuple[str, ...] = tuple(map(attrgetter('ScriptTag'), fontCJK['GSUB'].table.ScriptList.ScriptRecord))
	layoutScripts: list[str] = [*map('{}.dflt'.format, scriptTags), *map(f'{{}}.{languageOpenType}'.format, scriptTags)]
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

	Character Selection
	-------------------
	The excluded code points are removed from the character map before subsetting, and the subset
	requests the remaining code points. The subset therefore omits every excluded code point, even
	one whose glyph a retained code point shares, and even one that a closure of the subsetter, such
	as the bidi mirroring closure, would otherwise add.

	The vertical features are also removed before subsetting. Otherwise, the subsetter would retain
	each vertical glyph form that a vertical feature substitutes for a retained glyph.
	"""
	ttFont: TTFont = TTFont(pathFilename)
	unicodesCJK: frozenset[int] = archivistMakesUnicodesCJK(ttFont['cmap'].buildReversed(), unicodesWestern
		, archivistGetsGlyphNamesVerticalOnly(ttFont))
	machinistRemovesFeatures(ttFont, settingsPackage.featureTagsVertical)
	# NOTE The bidi mirroring closure of `subset.Subsetter` adds the mirror of each requested code point that the font maps,
	# such as U+2245 for U+224C. A code point that the font no longer maps cannot return.
	for cmapSubtable in ttFont['cmap'].tables:
		cmapSubtable.cmap = keyfilter(unicodesCJK.__contains__, cmapSubtable.cmap)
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
	ttFont: TTFont = Merger().merge(pathFilenamesFonts)
	with TTFont(pathFilenamesFonts[0], lazy=True) as ttFontFirst:
		ttFont['head'].flags = (ttFont['head'].flags & ~headFlagsHinting) | (ttFontFirst['head'].flags & headFlagsHinting)
	machinistSortsFeatureRecords(ttFont)
	return ttFont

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
					# NOTE `0xFFFF` means the language system has no required feature.
					if langSys.ReqFeatureIndex != 0xFFFF:
						langSys.ReqFeatureIndex = indexSortedFromIndex[langSys.ReqFeatureIndex]

			featureVariations: otTables.FeatureVariations | None = getattr(table, 'FeatureVariations', None)
			if featureVariations is not None:
				for featureVariationRecord in featureVariations.FeatureVariationRecord:
					substitutionRecords: list[otTables.FeatureTableSubstitutionRecord] = featureVariationRecord.FeatureTableSubstitution.SubstitutionRecord
					for substitutionRecord in substitutionRecords:
						substitutionRecord.FeatureIndex = indexSortedFromIndex[substitutionRecord.FeatureIndex]
					substitutionRecords.sort(key=attrgetter('FeatureIndex'))
