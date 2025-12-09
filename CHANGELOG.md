# Changelog

All notable changes to Tzaruf will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial release preparation
- Documentation improvements
- Performance optimizations

## [0.1.0] - 2024-12-09

### Added
- **Core Features**
  - Document conversion engine with Strategy pattern
  - PDF merging capabilities
  - Cross-platform support (Linux, macOS, Windows)
  
- **Format Support**
  - PDF processing and optimization
  - Word documents (.doc, .docx) via python-docx and mammoth
  - Excel spreadsheets (.xls, .xlsx) via openpyxl
  - Images (JPEG, PNG, TIFF, GIF, BMP, WEBP) via Pillow
  
- **OCR Features**
  - Tesseract OCR integration
  - EasyOCR integration (deep learning)
  - Ensemble OCR (multi-engine voting)
  - 100+ languages supported
  - Searchable PDF generation
  
- **Advanced Features**
  - Intelligent MIME type detection
  - Automatic file format conversion
  - Batch processing with parallel execution
  - PDF compression and optimization
  - Encrypted PDF handling
  - Metadata extraction and preservation
  
- **Developer Experience**
  - Comprehensive type hints
  - Structured logging with structlog
  - Pydantic models for validation
  - Async/await support
  - Progress tracking
  
- **Testing & Quality**
  - 90%+ test coverage target
  - Unit and integration tests
  - Pre-commit hooks (black, isort, ruff, mypy)
  - Security scanning (bandit)
  - CI/CD with GitHub Actions
  
- **Documentation**
  - Comprehensive README with examples
  - API documentation
  - Usage guides
  - Contributing guidelines
  - Architecture documentation
  
- **Deployment**
  - Docker support
  - Docker Compose configuration
  - Poetry for dependency management

### Changed
- N/A (initial release)

### Deprecated
- N/A (initial release)

### Removed
- N/A (initial release)

### Fixed
- N/A (initial release)

### Security
- Input sanitization
- File type validation via magic bytes
- Sandboxed execution where possible
- No telemetry or data collection

## [0.0.1] - 2024-12-01 [YANKED]

### Added
- Initial project setup
- Basic structure

---

## Release Notes

### Version 0.1.0 - "Forge"

This is the initial public release of Tzaruf, providing a solid foundation for
professional document conversion and PDF operations.

**Highlights:**
- 🔥 Cross-platform pure Python implementation
- 🤖 Multi-engine OCR with ensemble voting
- 📄 15+ document formats supported
- 🚀 Production-ready with comprehensive testing
- 🐳 Docker support for easy deployment

**Next Steps:**
- API REST FastAPI integration
- Additional format support (EPUB, Markdown, HTML)
- Table extraction improvements
- Cloud storage integration (S3, GCS)
- Performance benchmarks

---

[Unreleased]: https://github.com/tzaruf/tzaruf/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/tzaruf/tzaruf/releases/tag/v0.1.0
[0.0.1]: https://github.com/tzaruf/tzaruf/releases/tag/v0.0.1

