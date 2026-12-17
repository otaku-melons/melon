# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

For visual categorization of changes emojis are used in accordance with [gitmoji](https://gitmoji.dev).

## [1.0.0-rc.9]

### ✨ Added
- Ephemeral chapter data.
- Remaining time for parsing calculation based on progress and start time.
- HTML elements can return `None` if has no content (used for filtering empty elements).
- `HyperTextParser` parse paragraphs from `<span>` HTML tags by default.
- Disabled warning for URL like paragraphs.
- Already parsed titles genres and tags processing.
- Models for titles formats.
- Full classificator script validation before processing run.
- Store only best image parser option.
- Using cutter to process downloaded via `melon get` command images.
- Set several another names at once for person.
- Images migration if used descriptive file name changed.
- Option for skipping empty titles saving.

### 🎨 Changed
- Utils `mksrc` and `process` united into `classificator` supergroup.
- Chapter merged only if has content.
- Chapters numbering migrated to `float | int` types, `str` denied.

### 🔥 Removed
- Parsers manifests.

### 🐛 Fixed
- Anchors causes errors about footnotes without ID.
- Method `split()` from `HyperTextParser` clears processed tag content.
- Chapter type property parsing if `None`.
- Excessive chapter data merging.
- Interprinig of `None` values in deprecated HTML elements.

## [1.0.0-rc.8] - 2026-12-04

### ✨ Added
- Parser configs directory property to parser operator.
- Amending signals.
- Options **purge** and **ignorecase** for classificator scripts.
- Command `mkscr` for generation classificator sources file.
- Sources for classificator.
- More colors in parsers list.
- Fecther for responses validation with [pydantic](https://github.com/pydantic/PYDANTIC) models.
- Getters for source attributes (can be used for build classificator register).
- Available attributes getters printed in parsers list.
- Due to classification process one attribute can mutate into several attributes.
- Boolean-interpretable chapter header parsing result. 
- Loading environment options without prefixes from `.env` file.
- Slugs updating in collection file if changed during parsing.
- Switch synchronization mode in collector.
- Parsers and extensions configs separated by directories.
- Title attributes register.
- Image can be renamed in struct.
- Parsing error portal.
- Paid chapters blocker in base parser.
- Title attributes processing after parsing.
- Age limit check (21 or less).
- Sorting title attributes.

### 🎨 Changed
- CLI point `urun` renamed into `util`.
- Title ID now used as filename by default.
- Option `MELON_JSON_ATOMIC_WRITE` renamed to `MELON_ATOMIC_WRITE`.
- If `MELON_USE_CACHE` option enabled scannind title directory disabled.
- Moved into SDK `ChapterHeaderParser` and unified.
- Util `ClassificatorsProcessor` refactored to work with parsers scripts instead global.
- Chapters types renamed with lower case.
- Settings reworked with [pydantic](https://github.com/pydantic/PYDANTIC) models.
- All parsers and extensions now is Python packages and can be managed with packages managers.
- Extensions now fully separated from parsers and can be run only on parsings steps through registered methods.

### 🔥 Removed
- Command `urun classify`.
- Current working directory import.
- CLI parsers packages manager (some functions saved in `pm`).
- Assistant for elements initialization.
- Linter.

### 🐛 Fixed
- Potential non-default images parents directories creation.
- Identical footnotes ID.
- Some sequences in title data dictionary not cleared before setters called.

## [1.0.0-rc.7] - 2026-11-07

### ✨ Added
- Dependencies check mechanism and `pxm deps` command.
- Print original and new parser version while `pxm update`.
- Manifest update method.
- Print warning if repository for installed parser not found.
- Exception `ParserNotInstalled` if parser required, not installed, but found in repositories.
- Module `sdk` to improve parsers developers experience.
- New abstract HTML parser with **HTML to Melon elements** features.
- Extended extensions run options (force and statement check).
- Images downloading levels.
- Method for images downloading from data structs.
- Title data now has method for many branches set. 
- Parent parser version specification.
- Title ID now printed after main data parsed.
- Source operator method for determining content type by title slug.
- Show correct message if parser found only in repositories.

### 🎨 Changed
- Manifest now parsed with [pydantic](https://github.com/pydantic/PYDANTIC) model and [dublib](https://github.com/dub1401/dublib) validators
- Modules `words_dictionary` and `chapter_header_parser` separated into own module `sdk`.
- Reworked all HTML elements. There are separated into `core.html` module.
- Use [Rich](https://github.com/textualize/rich) as ANSI styles render backend.
- Footnotes reworked as unnumerated elements.
- Big refactoring of base parser and presets.

### 🔥 Removed
- Directives, version and content types in manifest.
- Function `ChackLanguageCode()` replaced by `dublib.validators`.
- Dependency from `prettytable`.

### 🐛 Fixed
- Parser always required for `sigen` command.
- Compatibility with `EbookLib>=0.21`.
- Deprecated tables style for `prettytable`.

## [1.0.0-rc.6] - 2026-10-23

### ✨ Added
- Now extensions can create CLI handlers.
- Command `melon run` for running extensions CLI.
- Method `set_extra_data()` for title data.
- Universal method `run_extension()` for source operator (can run extensions by name as `BaseExtension`).
- Parser linter.
- Extensions activation states manager.
- Chapters amending progress.
- Message if chapter is empty after amending.
- Melon environment option `MELON_TEMPLATE_URL` to parser template Git repository.
- New exception `ExtensionAlreadyExistsError`.
- New commands `pxm init parser` and `pxm init extension` with TUI development assistant.

### 🎨 Changed
- Extensions options settings no more appears in parser config if extension doesn't provide options.
- Extensions operator moved into parser operator property.
- Extensions now must use [pydantic](https://github.com/pydantic/PYDANTIC) models for options typing.
- Unified `amend()` methods of parsers.
- Updated syntax to newer Python versions.
- Melon environment option `MELON_REPOS_URL` renamed to `MELON_REPOS`.
- Manifests now validated with [pydantic](https://github.com/pydantic/PYDANTIC).
- Property `parser_version` replaced to manifest `version`.
- All exceptions renamed with **N818** [Ruff](https://github.com/astral-sh/ruff) rule.
- Melon environment options now parsed with [pydantic-settings](https://github.com/pydantic/pydantic-settings).
- Melon version now determined by Python package version.

### 🗑️ Deprecated
- Source operator extension property replaced by extension operator. 

### 🔥 Removed
- Property `parser_settings` for extensions (reason is invariant typing issue).

### 🐛 Fixed
- Many spelling issues with [typos](https://pypi.org/project/typos).
