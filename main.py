from flask import Flask, render_template, request, session, redirect, url_for
import requests
import logging

app = Flask(__name__)
app.secret_key = "temp-secret-key"   # Needed for session history

API_KEY = "a2c0c162b7fdd67214f88d77b722774d"   # Your OpenWeatherMap API key
logging.basicConfig(level=logging.DEBUG)


@app.route('/', methods=['GET', 'POST'])
def index():
    weather_data = None
    error_msg = None

    # Create temporary history list
    if 'history' not in session:
        session['history'] = []

    if request.method == 'POST':
        city = request.form.get('city', '').strip()
        app.logger.debug("Received city: %s", city)

        if not city:
            error_msg = "Please enter a city name."
        else:
            try:
                url = (
                    f"https://api.openweathermap.org/data/2.5/weather?"
                    f"q={city}&appid={API_KEY}&units=metric"
                )
                resp = requests.get(url, timeout=10)

                if resp.status_code == 200:
                    data = resp.json()

                    if 'main' in data and 'weather' in data and data['weather']:
                        weather_data = {
                            'city': data.get('name', city),
                            'country': data.get('sys', {}).get('country', ''),
                            'temperature': data.get('main', {}).get('temp'),
                            'description': data['weather'][0].get('description', '').title(),
                            'icon': data['weather'][0].get('icon', '')
                        }

                        # Add to history (no duplicates, max 5)
                        history = session['history']
                        if weather_data['city'] not in history:
                            history.insert(0, weather_data['city'])
                        session['history'] = history[:5]

                    else:
                        error_msg = "Unexpected API response."

                elif resp.status_code == 404:
                    error_msg = f"City '{city}' not found."

                else:
                    error_msg = "Weather API error occurred."

            except requests.exceptions.RequestException as e:
                error_msg = f"Network error while contacting weather API: {e}"

    return render_template(
        'index.html',
        weather=weather_data,
        error=error_msg,
        history=session['history']
    )


# 🔹 Route to clear all history
@app.route('/clear-history')
def clear_history():
    session['history'] = []
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)
