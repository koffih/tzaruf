# Tzaruf Architecture Overview

## 🏗️ High-Level Architecture

Tzaruf follows a layered architecture with clear separation of concerns:

```
┌─────────────────────────────────────────────────┐
│              Client Layer                        │
│  CLI │ Python SDK │ REST API │ Docker           │
└───────────────┬─────────────────────────────────┘
                │
┌───────────────▼─────────────────────────────────┐
│           Forge Core Engine                      │
│  ┌──────────────────────────────────────────┐  │
│  │   Conversion Pipeline Manager             │  │
│  │ • Detection • Validation • Preprocessing  │  │
│  │ • Conversion • Postprocessing             │  │
│  └──────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────┐  │
│  │      PDF Merger                           │  │
│  │ • Multiple PDF merging                    │  │
│  │ • Encrypted PDF handling                  │  │
│  └──────────────────────────────────────────┘  │
└───────────────┬─────────────────────────────────┘
                │
┌───────────────▼─────────────────────────────────┐
│            Converter Layer                       │
│  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ │
│  │ PDF  │ │ Word │ │Excel │ │Image │ │ etc  │ │
│  │      │ │      │ │      │ │+ OCR │ │      │ │
│  └──────┘ └──────┘ └──────┘ └──────┘ └──────┘ │
└───────────────┬─────────────────────────────────┘
                │
┌───────────────▼─────────────────────────────────┐
│         OCR & Processing Layer                   │
│  ┌────────────┐ ┌──────────┐ ┌──────────────┐ │
│  │ Tesseract  │ │ EasyOCR  │ │ Ensemble     │ │
│  │ (Industry  │ │ (Deep    │ │ (Multi-      │ │
│  │  Standard) │ │ Learning)│ │  Engine)     │ │
│  └────────────┘ └──────────┘ └──────────────┘ │
└─────────────────────────────────────────────────┘
```

## 📦 Core Components

### 1. Forge - Main Entry Point

The `Forge` class is the primary interface for all operations:

```python
from tzaruf import Forge

forge = Forge()
result = forge.convert("input.docx", "output.pdf")
```

**Responsibilities:**
- High-level API
- Configuration management
- Pipeline orchestration
- Error handling

### 2. Conversion Pipeline

The pipeline implements the **Chain of Responsibility** pattern:

```
Input File
    ↓
[MIME Detection]
    ↓
[Validation]
    ↓
[Preprocessing]*
    ↓
[Converter Selection] (Factory Pattern)
    ↓
[Conversion]
    ↓
[Postprocessing]*
    ↓
Output File
```

### 3. Converter Strategy

Each format has its own converter implementing `ConverterStrategy`:

```python
class ConverterStrategy(ABC):
    @abstractmethod
    async def convert(
        self, 
        input_path: Path, 
        output_path: Path, 
        config: ForgeConfig
    ) -> ConversionResult:
        pass
```

**Design Pattern**: Strategy Pattern
**Benefits**:
- Easy to add new formats
- Format-specific optimizations
- Testable in isolation

### 4. OCR Engine

Multiple OCR engines with a common interface:

```python
class OCREngine(ABC):
    @abstractmethod
    async def recognize(
        self, 
        image_path: Path
    ) -> OCRResult:
        pass
```

**Ensemble Mode**: Uses multiple engines and votes for best result

## 🎨 Design Patterns

### 1. Strategy Pattern
**Where**: Converter implementations
**Why**: Different conversion strategies for different formats

### 2. Factory Pattern
**Where**: `ConverterFactory`
**Why**: Dynamic converter instantiation based on MIME type

### 3. Chain of Responsibility
**Where**: Preprocessing/postprocessing pipeline
**Why**: Flexible processing steps

### 4. Observer Pattern
**Where**: Progress tracking (future)
**Why**: Async progress updates

## 🔄 Data Flow

### Simple Conversion

```
User → Forge.convert()
        ↓
    Pipeline.process()
        ↓
    MimeDetector.detect()
        ↓
    ConverterFactory.get_converter()
        ↓
    Converter.convert()
        ↓
    Return ConversionResult
```

### Merge Operation

```
User → Forge.merge()
        ↓
    [For each non-PDF]
        ↓
    Convert to PDF
        ↓
    [End For]
        ↓
    PDFMerger.merge()
        ↓
    Return MergeResult
```

## 🗄️ Data Models

All models use **Pydantic** for validation:

### ForgeConfig
```python
class ForgeConfig(BaseModel):
    ocr_engine: OCREngine = OCREngine.TESSERACT
    ocr_languages: List[str] = ["eng"]
    compression_quality: int = 85
    # ... more settings
```

### ConversionResult
```python
class ConversionResult(BaseModel):
    success: bool
    input_path: Path
    output_path: Optional[Path]
    pages: Optional[int]
    duration_seconds: float
    # ... metadata
```

## 🔐 Security Architecture

### Input Validation
1. **MIME Detection**: Magic bytes, not extensions
2. **Size Limits**: Configurable max file size
3. **Path Sanitization**: Prevent directory traversal
4. **Format Validation**: Type-specific validation

### Process Isolation
- Non-root execution
- Resource limits
- Sandboxed conversions
- Temporary file cleanup

### No Network
- All processing is local
- No telemetry
- No cloud dependencies (except optional OCR models)

## 🚀 Performance Considerations

### Async/Await
All converters use `async`/`await` for non-blocking I/O:

```python
async def convert(self, ...):
    result = await self.pipeline.process(...)
```

### Parallel Processing
Batch operations use asyncio for parallel execution:

```python
results = await asyncio.gather(
    *[convert_file(f) for f in files]
)
```

### Resource Management
- Configurable worker count
- Memory limits
- Timeout handling
- Connection pooling (for future API)

## 🧪 Testing Strategy

### Unit Tests
- Test each component in isolation
- Mock external dependencies
- Fast execution

### Integration Tests
- Test component interactions
- Use real files
- Slower but comprehensive

### Performance Tests
- Benchmark critical paths
- Memory profiling
- Load testing

## 📊 Monitoring & Logging

### Structured Logging
Using `structlog` for machine-readable logs:

```python
logger.info(
    "Conversion completed",
    input=str(input_path),
    pages=result.pages,
    duration=f"{duration:.2f}s"
)
```

### Metrics (Future)
- Conversion count
- Error rates
- Processing time
- File sizes

## 🔮 Future Architecture

### Planned Additions

1. **API Layer**
   - FastAPI REST API
   - WebSocket for progress
   - Rate limiting
   - Authentication

2. **Queue System**
   - Celery for async processing
   - Redis for state
   - Job prioritization

3. **Storage Backends**
   - S3 integration
   - Google Cloud Storage
   - Azure Blob Storage

4. **Caching**
   - Redis for repeated conversions
   - LRU cache for metadata

## 📝 Architecture Decision Records (ADRs)

### ADR-001: Pure Python Implementation
**Decision**: Use pure Python libraries instead of system dependencies
**Rationale**: Cross-platform compatibility without requiring Microsoft Office
**Status**: Accepted

### ADR-002: Async/Await
**Decision**: Use async/await throughout
**Rationale**: Better performance for I/O-bound operations
**Status**: Accepted

### ADR-003: Pydantic for Validation
**Decision**: Use Pydantic v2 for all data models
**Rationale**: Type safety, validation, serialization
**Status**: Accepted

### ADR-004: Strategy Pattern for Converters
**Decision**: Use Strategy pattern for format converters
**Rationale**: Extensibility and maintainability
**Status**: Accepted

## 🤝 Contributing to Architecture

When proposing architectural changes:

1. Create an ADR document
2. Discuss in GitHub Discussions
3. Get consensus from maintainers
4. Update architecture documentation
5. Implement with tests

---

**Last Updated**: December 2024

