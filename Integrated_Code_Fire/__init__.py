"""Build Integrated Code 火 programming fonts with Fira Code and regional CJK glyphs.

(AI generated docstring)

You can prepare Fira Code and Source Han Mono fonts, combine their glyphs, and produce
locale-specific font archives. The supplied build settings select five locales and six upright
weights. Installing this Python package provides build tools; font users can install the release
font files directly.

Modules
-------
archivist
	Select characters and manage locale names, weight names, filenames, and font metadata.
chopShop
	Prepare western fonts, compile and subset CJK fonts, and subset JuliaMono symbols.
foundry
	Compile Glyphs source and PostScript CID font source.
go
	Merge prepared fonts and package release archives.
logistics
	Copy intermediate files, package archives, and remove temporary files.
machineShop
	Subset CJK fonts, change horizontal metrics, and merge TrueType fonts.
qualityControl
	Check prepared, subset, and merged fonts during and after the build.

Contents
--------
Types
	LocaleIn
		Store matching locale identifiers for the font families and source files.
	PackageSettings
		Configure font metadata, character selections, dimensions, and build directories.
	WeightIn
		Store matching weight identifiers for the font families and source files.
Settings
	lookupURLRepository
		Map the directory name of each font source repository to its clone URL.
	pathFilenameFiraCode_build_ttfDEFAULT
		Locate the expected Fira Code TrueType build script.
	pathFilenameFiraCodeGlyphsDEFAULT
		Locate the expected Fira Code Glyphs source file.
	pathRootAdobeHanDEFAULT
		Locate the expected Source Han Mono source checkout.
	pathRootJuliaMonoDEFAULT
		Locate the expected JuliaMono checkout.
	settingsPackage
		Provide the active configuration shared by the build operations.
	subsetOptionsDEFAULT
		Provide the shared CJK subsetting options.
	subsetOptionsSymbolsDEFAULT
		Provide the JuliaMono subsetting options.
"""
from __future__ import annotations

from Integrated_Code_Fire._theTypes import LocaleIn as LocaleIn, WeightIn as WeightIn

# isort: split
from Integrated_Code_Fire._theSSOT import (
	lookupURLRepository as lookupURLRepository, PackageSettings as PackageSettings,
	pathFilenameFiraCode_build_ttfDEFAULT as pathFilenameFiraCode_build_ttfDEFAULT,
	pathFilenameFiraCodeGlyphsDEFAULT as pathFilenameFiraCodeGlyphsDEFAULT, pathRootAdobeHanDEFAULT as pathRootAdobeHanDEFAULT,
	pathRootJuliaMonoDEFAULT as pathRootJuliaMonoDEFAULT, settingsPackage as settingsPackage, subsetOptionsDEFAULT as subsetOptionsDEFAULT,
	subsetOptionsSymbolsDEFAULT as subsetOptionsSymbolsDEFAULT)
