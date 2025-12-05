from flask import Flask, render_template, request, jsonify
import requests
import re
import os

app = Flask(__name__)

class MetarParser:
    def __init__(self, metar_string):
        self.metar = metar_string.strip()
        self.parts = self.metar.split()
        self.index = 0

    def parse(self):
        if not self.metar:
            return "No METAR data available."

        result = []

        try:
            if self.parts[0] == 'METAR' or self.parts[0] == 'SPECI':
                self.index += 1

            station = self.parts[self.index] if self.index < len(self.parts) else None
            if station:
                result.append(f"Weather report for {station}.")
                self.index += 1

            if self.index < len(self.parts) and re.match(r'^\d{6}Z$', self.parts[self.index]):
                self.index += 1

            wind = self.parse_wind()
            if wind:
                result.append(wind)

            visibility = self.parse_visibility()
            if visibility:
                result.append(visibility)

            self.skip_rvr()

            weather = self.parse_weather()
            if weather:
                result.append(weather)

            clouds = self.parse_clouds()
            if clouds:
                result.append(clouds)

            temp_dewpoint = self.parse_temperature()
            if temp_dewpoint:
                result.append(temp_dewpoint)

            altimeter = self.parse_altimeter()
            if altimeter:
                result.append(altimeter)

            return " ".join(result)
        except Exception as e:
            return f"Weather data received: {self.metar}"

    def parse_wind(self):
        if self.index >= len(self.parts):
            return None

        wind_pattern = r'^(\d{3}|VRB)(\d{2,3})(G(\d{2,3}))?(KT|MPS|KMH)?$'
        match = re.match(wind_pattern, self.parts[self.index])

        if match:
            self.index += 1
            direction = match.group(1)
            speed = int(match.group(2))
            gust = match.group(4)
            unit = match.group(5) or 'KT'

            if direction == 'VRB':
                dir_text = "variable direction"
            elif direction == '000':
                return "Winds are calm."
            else:
                dir_degrees = int(direction)
                dir_text = self.degrees_to_direction(dir_degrees)

            speed_text = f"{speed} knots" if unit == 'KT' else f"{speed} {unit}"

            wind_text = f"Winds are from the {dir_text} at {speed_text}"

            if gust:
                wind_text += f", gusting to {gust} knots"

            return wind_text + "."

        return None

    def degrees_to_direction(self, degrees):
        directions = ['north', 'north-northeast', 'northeast', 'east-northeast',
                     'east', 'east-southeast', 'southeast', 'south-southeast',
                     'south', 'south-southwest', 'southwest', 'west-southwest',
                     'west', 'west-northwest', 'northwest', 'north-northwest']
        index = round(degrees / 22.5) % 16
        return directions[index]

    def parse_visibility(self):
        if self.index >= len(self.parts):
            return None

        part = self.parts[self.index]

        if part == 'CAVOK':
            self.index += 1
            return "Visibility is greater than 10 kilometers, no clouds below 5000 feet, and no significant weather."

        if re.match(r'^\d+SM$', part):
            self.index += 1
            vis = part.replace('SM', '')
            return f"Visibility is {vis} statute miles."

        if re.match(r'^\d{4}$', part) and int(part) <= 9999:
            self.index += 1
            vis_meters = int(part)
            if vis_meters == 9999:
                return "Visibility is greater than 10 kilometers."
            else:
                vis_km = vis_meters / 1000
                return f"Visibility is {vis_km:.1f} kilometers."

        if re.match(r'^\d+/\d+SM$', part):
            self.index += 1
            return f"Visibility is {part.replace('SM', '')} statute miles."

        return None

    def skip_rvr(self):
        while self.index < len(self.parts):
            part = self.parts[self.index]
            if re.match(r'^R\d+[LCR]?/[PM]?\d+', part):
                self.index += 1
            else:
                break

    def parse_weather(self):
        weather_codes = {
            'RA': 'rain', 'SN': 'snow', 'FG': 'fog', 'BR': 'mist',
            'HZ': 'haze', 'DZ': 'drizzle', 'SG': 'snow grains',
            'PL': 'ice pellets', 'GR': 'hail', 'GS': 'small hail',
            'TS': 'thunderstorm', 'SH': 'showers', 'FZ': 'freezing',
            'BL': 'blowing', 'MI': 'shallow', 'BC': 'patches',
            'DR': 'drifting', 'PR': 'partial', 'VA': 'volcanic ash',
            'DU': 'dust', 'SA': 'sand', 'FC': 'funnel cloud'
        }

        intensity = {'-': 'light', '+': 'heavy', 'VC': 'in the vicinity'}

        weather_descriptions = []

        while self.index < len(self.parts):
            part = self.parts[self.index]

            if not re.match(r'^[\+\-]?[A-Z]{2,}$', part) or len(part) > 8:
                break

            prefix = ''
            if part[0] in ['+', '-']:
                prefix = intensity.get(part[0], '') + ' '
                part = part[1:]

            if part.startswith('VC'):
                prefix = intensity['VC'] + ' '
                part = part[2:]

            decoded = []
            i = 0
            while i < len(part):
                code = part[i:i+2]
                if code in weather_codes:
                    decoded.append(weather_codes[code])
                    i += 2
                else:
                    i += 1

            if decoded:
                weather_descriptions.append(prefix + ' '.join(decoded))
                self.index += 1
            else:
                break

        if weather_descriptions:
            return "Current weather: " + ", ".join(weather_descriptions) + "."

        return None

    def parse_clouds(self):
        cloud_codes = {
            'SKC': 'sky clear',
            'CLR': 'clear',
            'FEW': 'few clouds',
            'SCT': 'scattered clouds',
            'BKN': 'broken clouds',
            'OVC': 'overcast',
            'VV': 'vertical visibility'
        }

        cloud_descriptions = []

        while self.index < len(self.parts):
            part = self.parts[self.index]

            if part in ['SKC', 'CLR', 'NSC', 'NCD']:
                self.index += 1
                return "Sky is clear."

            match = re.match(r'^(FEW|SCT|BKN|OVC|VV)(\d{3})', part)
            if match:
                self.index += 1
                cover = match.group(1)
                height = int(match.group(2)) * 100

                cover_text = cloud_codes.get(cover, cover)
                cloud_descriptions.append(f"{cover_text} at {height:,} feet")
            else:
                break

        if cloud_descriptions:
            return "Cloud coverage: " + ", ".join(cloud_descriptions) + "."

        return None

    def parse_temperature(self):
        if self.index >= len(self.parts):
            return None

        temp_pattern = r'^(M?\d{2})/(M?\d{2})$'
        match = re.match(temp_pattern, self.parts[self.index])

        if match:
            self.index += 1
            temp_str = match.group(1)
            dewpoint_str = match.group(2)

            temp_c = int(temp_str.replace('M', '-'))
            dewpoint_c = int(dewpoint_str.replace('M', '-'))

            temp_f = round(temp_c * 9/5 + 32)
            dewpoint_f = round(dewpoint_c * 9/5 + 32)

            return f"Temperature is {temp_f}°F ({temp_c}°C) with a dew point of {dewpoint_f}°F ({dewpoint_c}°C)."

        return None

    def parse_altimeter(self):
        if self.index >= len(self.parts):
            return None

        altimeter_pattern = r'^A(\d{4})$'
        match = re.match(altimeter_pattern, self.parts[self.index])

        if match:
            self.index += 1
            alt_value = match.group(1)
            alt_inches = f"{alt_value[:2]}.{alt_value[2:]}"
            return f"Altimeter setting is {alt_inches} inches of mercury."

        qnh_pattern = r'^Q(\d{4})$'
        match = re.match(qnh_pattern, self.parts[self.index])

        if match:
            self.index += 1
            qnh_value = match.group(1)
            return f"Altimeter setting is {qnh_value} hectopascals."

        return None


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/get_metar', methods=['POST'])
def get_metar():
    try:
        airport_code = request.json.get('airport_code', '').strip().upper()

        if not airport_code:
            return jsonify({'error': 'Please enter an airport code.'}), 400

        if not re.match(r'^[A-Z]{3,4}$', airport_code):
            return jsonify({'error': 'Please enter a valid airport code (3-4 letters).'}), 400

        url = f'https://aviationweather.gov/api/data/metar?ids={airport_code}&format=raw'

        response = requests.get(url, timeout=10)
        response.raise_for_status()

        metar_data = response.text.strip()

        if not metar_data or 'No METAR' in metar_data:
            return jsonify({'error': f'No METAR data found for airport code {airport_code}.'}), 404

        parser = MetarParser(metar_data)
        readable_weather = parser.parse()

        return jsonify({
            'raw_metar': metar_data,
            'readable': readable_weather
        })

    except requests.exceptions.Timeout:
        return jsonify({'error': 'Request timed out. Please try again.'}), 504
    except requests.exceptions.RequestException as e:
        return jsonify({'error': 'Unable to fetch weather data. Please try again later.'}), 503
    except Exception as e:
        return jsonify({'error': 'An error occurred while processing your request.'}), 500


if __name__ == '__main__':
    debug_mode = os.environ.get('FLASK_DEBUG', 'False').lower() in ('true', '1', 't')
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=debug_mode, host='0.0.0.0', port=port)
