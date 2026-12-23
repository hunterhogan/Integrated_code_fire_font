"""Grade prepared, subset, and merged fonts.

(AI generated docstring)

The build calls `inspectorGradesWestern`, `inspectorGradesCJK`, and `inspectorGradesMerged` after
it saves each font, so problems appear while the build runs. Each grade writes its findings to
standard output and returns the most severe FontBakery status. The module entry point runs the
checks that are slow or that only inform.

Contents
--------
Functions
	inspectorComparesShaping
		Compare the HarfBuzz shaping of text in a font and in its source font.
	inspectorGradesAdvanceWidths
		Find advance widths that do not fit the one-cell and two-cell grid.
	inspectorGradesCJK
		Grade one prepared CJK font with TrueType outlines.
	inspectorGradesMerged
		Grade one merged font against its western, CJK, and JuliaMono sources.
	inspectorGradesSideBearings
		Find TrueType glyphs whose left side bearing differs from the outline.
	inspectorGradesWestern
		Grade one prepared western font.
	inspectorRunsFontBakery
		Run selected FontBakery checks on fonts.
"""
from __future__ import annotations

from fontbakery.checkrunner import CheckRunner
from fontbakery.configuration import Configuration
from fontbakery.fonts_profile import get_module, profile_factory, setup_context
from fontbakery.reporters.terminal import TerminalReporter
from fontbakery.status import ERROR, FAIL, FATAL, INFO, PASS, WARN
from fontTools.ttLib import TTFont
from functools import partial
from Integrated_Code_Fire import settingsPackage
from Integrated_Code_Fire.archivist import archivistGetsLocales, archivistGetsUnicodes
from Integrated_Code_Fire.logistics import valetGetsWesternFontPathFilename
from itertools import chain, compress, product as CartesianProduct, starmap
from more_itertools import consume
from operator import attrgetter, eq, itemgetter, ne
from typing import TYPE_CHECKING
from unicodedata import is_normalized
from warnings import filterwarnings
import sys
import uharfbuzz

if TYPE_CHECKING:
	from collections.abc import Iterable, Sequence
	from fontbakery.status import Status
	from pathlib import Path

def inspectorRunsFontBakery(listPathFilenames: Iterable[Path], boxOfCheckIDs: Sequence[str] | None, *, succinct: bool = True) -> Status:
	"""Run selected FontBakery checks on fonts.

	(AI generated docstring)

	Parameters
	----------
	listPathFilenames : Iterable[Path]
		Fonts to check in one FontBakery run. Checks of one font run once per font; FontBakery
		also runs its family checks across all of the fonts.
	boxOfCheckIDs : Sequence[str] | None
		FontBakery check identifiers from the universal profile, or `None` for every check in the
		profile.
	succinct : bool = True
		Write one line per result. `False` also writes each message, such as the sizes that
		`hinting_impact` measures.

	Returns
	-------
	status : Status
		The most severe status, or `PASS` if no check reports a result. FontBakery writes results
		of `INFO` or worse to standard output.
	"""
	filterwarnings('ignore', message=r'Failed to load fontbakery\.checks\.vendorspecific\.googlefonts\.glyphsets\.shape_languages: ', category=UserWarning)
	checkRunner: CheckRunner = CheckRunner(profile_factory(get_module('fontbakery.profiles.universal'))
		, setup_context(list(map(str, listPathFilenames)))
		, Configuration(explicit_checks=boxOfCheckIDs))
	terminalReporter: TerminalReporter = TerminalReporter(runner=checkRunner, loglevels=[INFO, WARN, FAIL, FATAL, ERROR], succinct=succinct, print_progress=False)
	checkRunner.run([terminalReporter])
	return terminalReporter.worst_check_status or PASS

def inspectorGradesAdvanceWidths(pathFilename: Path, width: int) -> Status:
	"""Find advance widths that do not fit the one-cell and two-cell grid.

	(AI generated docstring)

	Parameters
	----------
	pathFilename : Path
		Font to check.
	width : int
		Advance width of a two-cell glyph, normally `settingsPackage.width`. A one-cell glyph is
		`width // 2`.

	Returns
	-------
	status : Status
		`FAIL` if any advance width is not 0, `width // 2`, or `width`; otherwise `PASS`.
	"""
	with TTFont(pathFilename, lazy=True) as ttFont:
		advanceWidths: frozenset[int] = frozenset(map(itemgetter(0), ttFont['hmtx'].metrics.values())) - {0, width // 2, width}
	if advanceWidths:
		message: str = f"{pathFilename.name}: I found `{sorted(advanceWidths) = }`, but each advance width must be 0, {width // 2}, or {width}."
		sys.stdout.write(f"{message}\n")
		return FAIL
	return PASS

def inspectorGradesSideBearings(pathFilename: Path) -> Status:
	"""Find TrueType glyphs whose left side bearing differs from the outline.

	(AI generated docstring)

	Parameters
	----------
	pathFilename : Path
		Font with TrueType outlines.

	Returns
	-------
	status : Status
		`FAIL` if the `hmtx` left side bearing of a glyph with an outline differs from the `glyf`
		minimum x coordinate; otherwise `PASS`. Renderers disagree about where such glyphs belong.
	"""
	with TTFont(pathFilename, lazy=True) as ttFont:
		glyphNames: list[str] = list(compress(ttFont.getGlyphOrder(), map(attrgetter('numberOfContours'), map(ttFont['glyf'].__getitem__, ttFont.getGlyphOrder()))))
		glyphNamesMismatched: list[str] = list(compress(glyphNames, map(ne
			, map(attrgetter('xMin'), map(ttFont['glyf'].__getitem__, glyphNames))
			, map(itemgetter(1), map(ttFont['hmtx'].__getitem__, glyphNames))
			, strict=True)))
	if glyphNamesMismatched:
		message: str = f"{pathFilename.name}: I found {len(glyphNamesMismatched)} glyphs, such as `{glyphNamesMismatched[0:5] = }`, whose left side bearing differs from the outline minimum x."
		sys.stdout.write(f"{message}\n")
		return FAIL
	return PASS

def _shapeText(pathFilename: Path, text: str, script: str | None = None, language: str | None = None) -> list[tuple[str, tuple[int, int, int, int]]]:
	"""I use this helper to shape `text` as one run with HarfBuzz default features.

	(AI generated docstring)

	Returns
	-------
	glyphsShaped : list[tuple[str, tuple[int, int, int, int]]]
		One `(glyph name, (x offset, y offset, x advance, y advance))` pair per shaped glyph, in
		buffer order. Glyph names, not glyph IDs, because merging renumbers glyphs.
	"""
	font: uharfbuzz.Font = uharfbuzz.Font(uharfbuzz.Face(uharfbuzz.Blob.from_file_path(str(pathFilename))))
	buffer: uharfbuzz.Buffer = uharfbuzz.Buffer()
	buffer.add_str(text)
	consume(starmap(partial(setattr, buffer), filter(itemgetter(1), [('script', script), ('language', language)])))
	buffer.guess_segment_properties()
	uharfbuzz.shape(font, buffer)
	return list(zip(map(font.glyph_to_string, map(attrgetter('codepoint'), buffer.glyph_infos)), map(attrgetter('position'), buffer.glyph_positions or []), strict=True))

def inspectorComparesShaping(pathFilename: Path, pathFilenameSource: Path, text: str, script: str | None = None, language: str | None = None) -> Status:
	"""Compare the HarfBuzz shaping of text in a font and in its source font.

	(AI generated docstring)

	Parameters
	----------
	pathFilename : Path
		Font to check, normally a merged font.
	pathFilenameSource : Path
		Font that contributed the glyphs and layout for `text`.
	text : str
		Text to shape as one run.
	script : str | None = None
		ISO 15924 script code of the run, such as `"Hani"`. `None` lets HarfBuzz guess from `text`.
	language : str | None = None
		BCP 47 language tag of the run, such as `"ja"`. `None` uses the HarfBuzz default language.

	Returns
	-------
	status : Status
		`FAIL` if any glyph name, advance, or offset differs; otherwise `PASS`.
	"""
	glyphsShaped: list[tuple[str, tuple[int, int, int, int]]] = _shapeText(pathFilename, text, script, language)
	glyphsSource: list[tuple[str, tuple[int, int, int, int]]] = _shapeText(pathFilenameSource, text, script, language)
	if glyphsShaped != glyphsSource:
		glyphsDiffering: list[tuple[tuple[str, tuple[int, int, int, int]], tuple[str, tuple[int, int, int, int]]]] = list(
			compress(zip(glyphsShaped, glyphsSource, strict=False), map(ne, glyphsShaped, glyphsSource, strict=False)))
		message: str = f"{pathFilename.name}: With `{script = }` and `{language = }`, I shaped {len(text)} characters into {len(glyphsShaped)} glyphs, but `{pathFilenameSource}` shapes them into {len(glyphsSource)} glyphs, and {len(glyphsDiffering)} paired glyphs differ, such as `{glyphsDiffering[0:3] = }` as (shaped, source) pairs of (glyph name, (x offset, y offset, x advance, y advance))."
		sys.stdout.write(f"{message}\n")
		return FAIL
	return PASS

def _getSequences(pathFilename: Path) -> list[str]:
	with TTFont(pathFilename, lazy=True) as ttFont:
		uvsDict: dict[int, list[tuple[int, str | None]]] = getattr(ttFont['cmap'].getcmap(0, 5), 'uvsDict', {})
		return list(chain.from_iterable(starmap(_makeSequences, uvsDict.items())))

def _makeSequences(selector: int, glyphNames: Iterable[tuple[int, str | None]]) -> Iterable[str]:
	return map(''.join, CartesianProduct(map(chr, map(itemgetter(0), filter(itemgetter(1), glyphNames))), [chr(selector)]))

def _gradeSequences(pathFilename: Path) -> Status:
	sequences: list[str] = _getSequences(pathFilename)
	glyphNames: list[str] = list(map(itemgetter(0), _shapeText(pathFilename, ''.join(sequences))))
	glyphNamesDefault: list[str] = list(map(itemgetter(0), _shapeText(pathFilename, ''.join(map(itemgetter(0), sequences)))))
	glyphNamesSame: list[str] = list(compress(glyphNames, map(eq, glyphNames, glyphNamesDefault, strict=False)))
	if glyphNamesSame or not sequences or len(sequences) != len(glyphNames):
		message: str = f"{pathFilename.name}: I found {len(sequences)} variation sequences that have their own glyphs. I shaped them into {len(glyphNames)} glyphs, and {len(glyphNamesSame)} of those are the default glyphs, such as `{glyphNamesSame[0:5] = }`. I expected at least 1 sequence and a different glyph for each."
		sys.stdout.write(f"{message}\n")
		return FAIL
	return PASS

def inspectorGradesWestern(pathFilename: Path) -> Status:
	"""Grade one prepared western font.

	(AI generated docstring)

	Parameters
	----------
	pathFilename : Path
		Prepared and hinted western font with TrueType outlines.

	Returns
	-------
	status : Status
		The most severe status of the FontBakery hinting checks, the advance width grid, and the side
		bearings.
	"""
	boxOfCheckIDs: tuple[str, ...] = ('integer_ppem_if_hinted', 'smart_dropout')
	return max(inspectorRunsFontBakery([pathFilename], boxOfCheckIDs)
		, inspectorGradesAdvanceWidths(pathFilename, settingsPackage.width)
		, inspectorGradesSideBearings(pathFilename)
	)

def inspectorGradesCJK(pathFilename: Path) -> Status:
	"""Grade one prepared CJK font with TrueType outlines.

	(AI generated docstring)

	Parameters
	----------
	pathFilename : Path
		Prepared CJK subset with TrueType outlines.

	Returns
	-------
	status : Status
		The most severe status of the advance width grid, the side bearings, and the variation
		sequences. A variation sequence is a character and a variation selector that together select a
		glyph. The status is `FAIL` if HarfBuzz does not select a different glyph from the default for
		each sequence that has its own glyph, or if the font has no such sequence.
	"""
	return max(inspectorGradesAdvanceWidths(pathFilename, settingsPackage.width)
		, inspectorGradesSideBearings(pathFilename)
		, _gradeSequences(pathFilename)
	)

def inspectorGradesMerged(pathFilename: Path, pathFilenameWestern: Path, pathFilenameCJK: Path, pathFilenameSymbols: Path) -> Status:
	"""Grade one merged font against its western, CJK, and JuliaMono sources.

	(AI generated docstring)

	Parameters
	----------
	pathFilename : Path
		Merged font with release metadata.
	pathFilenameWestern : Path
		Prepared western font, the first font of the merge.
	pathFilenameCJK : Path
		Prepared CJK subset, the second font of the merge.
	pathFilenameSymbols : Path
		Prepared JuliaMono subset, which supplies the characters that the other fonts do not map.

	Returns
	-------
	status : Status
		The most severe status of the FontBakery checks, the advance width grid, the side bearings,
		and the shaping comparisons. The western comparison shapes `textFiraCodeLigatures` and every
		character of the western font. The CJK comparison shapes every character that only the CJK
		font contributes. The variation sequence comparison shapes each sequence that has its own
		glyph in the CJK font. The JuliaMono comparison shapes every character that only JuliaMono
		contributes and that has no Unicode decomposition. `separator` is between the western
		characters and between the JuliaMono characters, because it has positions for the western
		marks and composes with none. The script and language comparisons shape
		`textFiraCodeLigatures` once for each pair of a script in `scripts` and a locale language,
		because an editor can put ligatures in a run of CJK text.
	"""
	boxOfCheckIDs: tuple[str, ...] = (
		'integer_ppem_if_hinted'
		, 'mandatory_glyphs'
		, 'name/family_and_style_max_length'
		, 'name/trailing_spaces'
		, 'opentype/font_version'
		, 'opentype/glyf_unused_data'
		, 'opentype/loca/maxp_num_glyphs'
		, 'opentype/maxadvancewidth'
		, 'opentype/name/empty_records'
		, 'opentype/name/match_familyname_fullfont'
		, 'ots'
		, 'required_tables'
		, 'smart_dropout'
		, 'unique_glyphnames'
		, 'whitespace_widths'
	)
	textFiraCodeLigatures: str = (
		'-> => == === != !== <= >= <=> <!-- --> |> <| ||> www ** *** /* */ // /// :: ::: := =:= ..= .. ... ?. ?? ;; '
		'0xFF 1:2 a*b #{ #[ #( #? #_ ]# {| |} [| |] </ /> </> <> ~~> ~> ~- -~ ~@ <~> <~~ <<- <<= >>= >>- ++ +++ '
		'|||> <||| ||= |= ^= $> <$> <*> <+> <|> && ||'
	)
	scripts: tuple[str, ...] = ('Latn', 'Hani', 'Hira', 'Kana', 'Hang', 'Bopo')
	languages: tuple[str, ...] = tuple(map(attrgetter('BCP47'), archivistGetsLocales().values()))
	separator: str = 'q'
	unicodesWestern: frozenset[int] = archivistGetsUnicodes(pathFilenameWestern)
	unicodesCJK: frozenset[int] = archivistGetsUnicodes(pathFilenameCJK)
	unicodesSymbols: frozenset[int] = archivistGetsUnicodes(pathFilenameSymbols) - unicodesWestern
	return max(inspectorRunsFontBakery([pathFilename], boxOfCheckIDs)
		, inspectorGradesAdvanceWidths(pathFilename, settingsPackage.width)
		, inspectorGradesSideBearings(pathFilename)
		, inspectorComparesShaping(pathFilename, pathFilenameWestern, textFiraCodeLigatures + separator.join(map(chr, unicodesWestern)))
		, inspectorComparesShaping(pathFilename, pathFilenameCJK, ''.join(map(chr, unicodesCJK - unicodesWestern)))
		, inspectorComparesShaping(pathFilename, pathFilenameCJK, ''.join(_getSequences(pathFilenameCJK)))
		, inspectorComparesShaping(pathFilename, pathFilenameSymbols, separator.join(filter(partial(is_normalized, 'NFKD'), map(chr, unicodesSymbols))))
		, *starmap(partial(inspectorComparesShaping, pathFilename, pathFilenameWestern, textFiraCodeLigatures), CartesianProduct(scripts, languages))
	)

if __name__ == '__main__':
	fontFormat: str = 'ttf'

	# Report the file size cost of hinting, which only informs.
	doHintingImpact: bool = True
	# Run the entire FontBakery universal profile, which takes about 5 minutes per merged font and reports
	# problems inherited from Fira Code and Source Han Mono as well.
	doUniversal: bool = False

	listPathFilenamesWestern: list[Path] = [*valetGetsWesternFontPathFilename(fontFormat).values()]

	listStatus: list[Status] = [PASS]

	if doHintingImpact:
		listStatus.append(inspectorRunsFontBakery(listPathFilenamesWestern, ['hinting_impact'], succinct=False))

	if doUniversal:
		# Two runs, so the family checks compare the western fonts with each other and the merged fonts with each other.
		listStatus.extend([inspectorRunsFontBakery(listPathFilenamesWestern, None)
			, inspectorRunsFontBakery(settingsPackage.pathWorkbenchFonts.glob(f"*.{fontFormat}"), None)])

	sys.exit(int(FAIL <= max(listStatus)))
