<img width="1530" height="998" alt="image" src="https://github.com/user-attachments/assets/09d37c34-63a7-4f30-b519-107a63e1c38d" />


# Engine Health Monitor

Live vehicle health readings, plain-language diagnosis of what is wrong, what to do right now, and the nearest repair shops. It is built to help a driver decide whether it is safe to keep driving and where to go, not to replace a mechanic.

## Important

This tool gives guidance from simple thresholds. It is not a substitute for a professional inspection. If a reading looks dangerous, stop safely and call for help, whatever the app says.

## Features

- **Live gauges** for coolant temperature, oil pressure, battery voltage, tyre pressure, brake fluid, and fuel.
- **Plain-language diagnosis** for each problem: severity, likely cause, what to do right now, and the permanent fix.
- **Clear decision banner:** STOP (do not drive, arrange a tow), GO TO GARAGE (drive directly, do not stop for long), CAUTION, or ALL CLEAR.
- **Photo input (optional):** read values from a photo of a gauge or part label using OCR.
- **Nearest repair shops** from OpenStreetMap, using your location, within 10 km. No API key needed.

## Thresholds

Rules live in `backend/app/rules.py`. The defaults are typical starting points, not manufacturer specifications. Check your vehicle's service manual and change the values to match.

## Tech stack

- **Backend:** Python, FastAPI
- **Frontend:** React, Vite
- **Optional OCR:** Tesseract with pytesseract and pillow
- **Garage data:** OpenStreetMap through the Overpass API

## Project layout

```
Engine_Health_Montior/
├── backend/
│   ├── app/
│   │   ├── main.py       # API routes
│   │   ├── rules.py      # Thresholds and diagnosis
│   │   ├── ocr.py        # Reads values from photos
│   │   └── garages.py    # Nearby repair shops
│   └── requirements.txt
└── frontend/
    ├── src/App.jsx       # Gauges, diagnosis, garages
    ├── src/styles.css
    ├── index.html
    ├── package.json
    └── vite.config.js
```

## Run it locally

You need Python 3.10+ and Node.js 18+.

### 1. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

API docs: http://127.0.0.1:8000/docs

### 2. Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. Both servers must be running.

### Optional: photo reading

Install Tesseract on your machine, then:

```bash
pip install pytesseract pillow
```

Without these, the photo option returns a clear message and the sliders still work.

## API

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Service status and labels |
| POST | `/analyze` | Diagnose readings and return the decision |
| POST | `/analyze-image` | Read values from a photo, then diagnose |
| GET | `/garages?lat&lon&radius_km` | Nearby repair shops |

## Limits

- Thresholds are generic. Vehicles differ, so tune them for your car.
- Readings from the sliders are for testing. Connect a real OBD-II reader or sensor feed for live vehicle data (a planned step).
- Garage data depends on how complete OpenStreetMap is for your area, and the public Overpass server can be slow.

## Roadmap

- Live OBD-II input from a Bluetooth or USB reader
- Trend alerts (for example, coolant creeping up over a trip)
- Save a vehicle's history and service records
- Share your location and a fault summary with a garage

## License

Private project. All rights reserved.
