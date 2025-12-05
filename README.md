# METAR Reader

A Flask web application that converts aviation METAR weather reports into easily readable, friendly English.

## Features

- Simple, intuitive web interface
- Real-time METAR data from aviationweather.gov
- Converts technical METAR reports into plain English
- Displays both readable format and raw METAR data
- Supports all airport codes worldwide
- Comprehensive weather parsing including:
  - Wind speed and direction
  - Visibility
  - Weather conditions
  - Cloud coverage
  - Temperature and dew point
  - Altimeter settings

## Installation

1. Clone the repository:
```bash
git clone https://github.com/2ndshiftjim/metar-reader.git
cd metar-reader
```

2. (Optional) Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## Running the Application

### Development Mode

1. Start the Flask application with debug mode:
```bash
export FLASK_DEBUG=True  # On Windows: set FLASK_DEBUG=True
python app.py
```

2. Open your web browser and navigate to:
```
http://localhost:5000
```

3. Enter an airport code (e.g., KJFK, KLAX, KORD, EGLL, LFPG) and click "Get Weather"

### Production Mode

For production deployment, ensure debug mode is off:
```bash
export FLASK_DEBUG=False
export PORT=5000
python app.py
```

## Configuration

The application supports the following environment variables:

- `FLASK_DEBUG`: Set to `True` for development, `False` for production (default: `False`)
- `PORT`: Port number for the application (default: `5000`)

## Example Airport Codes

- **KJFK** - New York JFK International Airport
- **KLAX** - Los Angeles International Airport
- **KORD** - Chicago O'Hare International Airport
- **EGLL** - London Heathrow Airport
- **LFPG** - Paris Charles de Gaulle Airport

## How It Works

1. User enters an airport code
2. Application fetches current METAR data from aviationweather.gov
3. METAR parser converts the technical data into readable English
4. Both readable and raw METAR data are displayed

## Example Output

**Raw METAR:**
```
METAR KJFK 052051Z 05006KT 10SM BKN030 OVC060 M01/M07 A3013
```

**Readable Format:**
```
Weather report for KJFK. Winds are from the northeast at 6 knots.
Visibility is 10 statute miles. Cloud coverage: broken clouds at
3,000 feet, overcast at 6,000 feet. Temperature is 30°F (-1°C)
with a dew point of 19°F (-7°C). Altimeter setting is 30.13 inches
of mercury.
```

## Technologies Used

- **Flask** - Web framework
- **Python requests** - API calls
- **HTML/CSS/JavaScript** - Frontend interface
- **aviationweather.gov API** - METAR data source

## Features in Detail

### Supported METAR Elements

- Station identifier (airport code)
- Date and time
- Wind direction, speed, and gusts
- Visibility (statute miles and meters)
- Runway Visual Range (RVR)
- Weather phenomena (rain, snow, fog, mist, etc.)
- Cloud coverage and heights
- Temperature and dew point (Fahrenheit and Celsius)
- Altimeter settings

### Error Handling

- Invalid airport codes
- Network timeouts
- API unavailability
- Malformed METAR data

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Weather data provided by [Aviation Weather Center](https://aviationweather.gov/)
- METAR format specification from ICAO Annex 3
