# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

METAR Reader is a Flask web application that fetches real-time aviation weather reports (METAR) from aviationweather.gov and converts them from technical format into friendly, readable English.

## Running the Application

### Development
```bash
export FLASK_DEBUG=True
python app.py
```
Access at http://localhost:5000

### Production
```bash
export FLASK_DEBUG=False
export PORT=5000
python app.py
```

### Environment Variables
- `FLASK_DEBUG`: Controls debug mode (default: `False`)
- `PORT`: Application port (default: `5000`)

## Architecture

### Core Components

**`app.py`** (320 lines) - Single-file Flask application with two main parts:

1. **MetarParser Class** (lines 8-271): Stateful parser that processes METAR strings sequentially
   - Uses `self.index` to track position while parsing space-delimited METAR tokens
   - Parse order is critical and follows METAR format specification: station → timestamp → wind → visibility → RVR → weather → clouds → temperature → altimeter
   - Each `parse_*()` method advances `self.index` only when it successfully matches its pattern

2. **Flask Routes** (lines 274-314):
   - `GET /` - Serves HTML interface
   - `POST /get_metar` - Accepts airport code, fetches from aviationweather.gov, returns both raw and parsed data

### Parser Design

**Critical Implementation Detail**: The parser must skip Runway Visual Range (RVR) data via `skip_rvr()` (line 133-139) after visibility parsing. RVR data (format: `R18C/P6000FT`) is optional and appears in some airports' METAR reports (notably KCLT). Without skipping RVR, the parser will fail to read subsequent fields.

**Parsing Flow**:
```
METAR string → split on whitespace → sequential token parsing
   ↓
1. Skip "METAR" or "SPECI" prefix
2. Extract station code
3. Skip timestamp (format: 052051Z)
4. Parse wind (including variable/gusts)
5. Parse visibility
6. **Skip RVR data** ← Critical for KCLT and similar airports
7. Parse weather phenomena
8. Parse cloud layers
9. Parse temperature/dewpoint
10. Parse altimeter
```

### Data Flow

```
User Input (airport code)
   ↓
POST /get_metar → Validation (3-4 letters, uppercase)
   ↓
aviationweather.gov API call (10s timeout)
   ↓
Raw METAR string → MetarParser.parse()
   ↓
JSON response: { raw_metar, readable }
   ↓
Frontend displays both formats
```

### Key Conversion Logic

- **Wind direction**: Degrees (0-360) → 16-point compass (app.py:95-101)
- **Temperature**: METAR uses 'M' prefix for negative (M01 = -1°C), converts to both F and C
- **Cloud heights**: METAR reports in hundreds of feet (030 = 3,000 feet)
- **Visibility**: Handles statute miles (10SM), fractional miles (3/4SM), and meters (9999)
- **Weather codes**: Two-letter codes (BR=mist, RA=rain, etc.) with optional intensity (+/-)

## Testing

To test parser with live METAR data:
```bash
python test_metar.py  # Tests KJFK, KLAX, KORD
python debug_kclt.py  # Tests KCLT specifically (RVR edge case)
```

Good test airports:
- **KJFK** - Standard METAR with common elements
- **KCLT** - Contains RVR data (tests skip_rvr functionality)
- **KORD** - Often has gusting winds
- **EGLL** - International (metric visibility)

## External Dependencies

- **aviationweather.gov API**: `https://aviationweather.gov/api/data/metar?ids={CODE}&format=raw`
  - No authentication required
  - Returns raw METAR string
  - 10-second timeout configured (app.py:292)
  - May return "No METAR" for invalid/inactive airports

## Template Structure

`templates/index.html` is a self-contained single-page app with embedded CSS and JavaScript. Uses fetch API for AJAX calls to `/get_metar`.

## Important Notes for Modifications

1. **Parser Index Management**: When adding new parser methods, ensure they advance `self.index` only on successful matches. Failed matches should leave index unchanged for the next parser to try.

2. **RVR Handling**: If modifying the parse order, `skip_rvr()` must remain after visibility parsing and before weather parsing.

3. **Error Handling**: Parser has fallback behavior (line 59-60) that returns raw METAR if parsing fails, ensuring users always see some data.

4. **METAR Format Variations**: Not all fields are present in every METAR. Parser methods return `None` when their field is absent, which is expected behavior.
