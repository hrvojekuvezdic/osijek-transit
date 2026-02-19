const map = L.map('map').setView([45.5550, 18.6955], 13); // 45.5550, 18.6955 is the center of Osijek

L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
  attribution: '© OpenStreetMap contributors',
  maxZoom: 19
}).addTo(map);

const vehicleMarkers = {};
const vehicleData = {};
const routeLines = {};

const tramIcon = L.divIcon({
  className: 'custom-tram-icon',
  html: '<div style="background: #0d6efd; color: white; padding: 8px 14px; border-radius: 50%; font-weight: bold; border: 3px solid white; box-shadow: 0 3px 10px rgba(0,0,0,0.4); font-size: 1.2rem; display: flex; align-items: center; justify-content: center;">🚊</div>',
  iconSize: [50, 50],
  iconAnchor: [25, 25],
  popupAnchor: [0, -25]
});

async function loadRouteForLine(lineNumber) {
  try {
    const response = await fetch(`/lines/api/routes/${lineNumber}/`);
    const data = await response.json();

    console.log(`API response for line ${lineNumber}:`, data);

    if (data.routes) {
      console.log(`Found ${data.routes.length} routes`);

      data.routes.forEach(route => {
        console.log(`Route direction: ${route.direction}, waypoints: ${route.waypoints.length}`);

        const coordinates = route.waypoints.map(wp => [wp.lat, wp.lng]);

        console.log(`First coordinate:`, coordinates[0]);

        const color = route.direction === 'OUTBOUND' ? '#0d6efd' : '#dc3545';

        const polyline = L.polyline(coordinates, {
          color: color,
          weight: 4,
          opacity: 0.6
        }).addTo(map);

        console.log(`✓ Polyline added to map`);

        polyline.bindPopup(`<b>Linija ${lineNumber}</b><br>${route.direction}`);

        if (!routeLines[lineNumber]) {
          routeLines[lineNumber] = [];
        }
        routeLines[lineNumber].push(polyline);
      });

      console.log(`✓ Loaded route for line ${lineNumber}`);
    } else {
      console.log(`No routes found for line ${lineNumber}`);
    }
  } catch (error) {
    console.error(`Failed to load route for line ${lineNumber}:`, error);
  }
}
const socket = new WebSocket(`ws://${window.location.host}/ws/vehicle-tracking/`);

socket.onopen = function() {
  console.log('✓ Connected to vehicle tracking');
};

socket.onmessage = function(e) {
  const data = JSON.parse(e.data);
  console.log('RECEIVED:', data);

  if (data.type === 'initial_positions') {
    console.log(`Received ${data.count} vehicles`);

    const uniqueLines = new Set();

    data.vehicles.forEach(vehicle => {
      if (vehicle.latitude && vehicle.longitude) {
        updateVehicle(vehicle);
        uniqueLines.add(vehicle.line);
      }
    });

    uniqueLines.forEach(lineNumber => {
      loadRouteForLine(lineNumber);
    });

    updateStats();
  }
  else if (data.type === 'vehicle_update') {
    console.log('UPDATING VEHICLE:', data.vehicle_id);
    updateVehicle(data);
    updateStats();
  }
};

socket.onerror = function(error) {
  console.error('WebSocket error:', error);
};

socket.onclose = function() {
  console.log('✗ Connection closed');
};

function updateVehicle(vehicle) {
  const vehicleId = vehicle.vehicle_id;
  const lat = vehicle.latitude;
  const lng = vehicle.longitude;

  vehicleData[vehicleId] = vehicle;

  if (!vehicleMarkers[vehicleId]) {
    const marker = L.marker([lat, lng], {icon: tramIcon}).addTo(map);

    marker.bindPopup(createPopupContent(vehicle));

    vehicleMarkers[vehicleId] = marker;

    console.log(`✓ Added ${vehicleId} to map`);
  } else {
    const marker = vehicleMarkers[vehicleId];
    marker.setLatLng([lat, lng]);
    marker.setPopupContent(createPopupContent(vehicle));
  }

  updateVehicleList();
}

function createPopupContent(vehicle) {
  return `
    <div style="text-align: center; min-width: 150px;">
      <h6 class="mb-2"><strong>🚊 ${vehicle.vehicle_id}</strong></h6>
      <div class="mb-2">
        <span class="badge" style="background-color: #0d6efd;">Linija ${vehicle.line}</span>
      </div>
      <small class="text-muted">${vehicle.line_name}</small>
      <hr class="my-2">
      <div style="text-align: left;">
        <strong>Vozač:</strong> ${vehicle.driver}<br>
        <strong>Brzina:</strong> ${Math.round(vehicle.speed)} km/h<br>
        <strong>Smjer:</strong> ${vehicle.direction === "OUTBOUND" ? "POLAZAK" : "DOLAZAK"}<br>
        <strong>Status:</strong> <span class="badge bg-success">${vehicle.status === "ACTIVE" ? "AKTIVAN" : "NEAKTIVAN"}</span>
      </div>
    </div>
  `;
}

function updateVehicleList() {
  const listDiv = document.getElementById('vehicle-list');

  if (Object.keys(vehicleData).length === 0) {
    return;
  }

  listDiv.innerHTML = '';

  Object.values(vehicleData).forEach(vehicle => {
    const col = document.createElement('div');
    col.className = 'col-md-6 col-lg-4 mb-3';

    col.innerHTML = `
      <div class="card vehicle-card h-100" onclick="focusVehicle('${vehicle.vehicle_id}')">
        <div class="card-body">
          <div class="d-flex justify-content-between align-items-start mb-2">
            <div>
              <h6 class="card-title mb-1">
                🚊 ${vehicle.vehicle_id}
              </h6>
              <span class="badge" style="background-color: ${vehicle.line_color};">Linija ${vehicle.line}</span>
            </div>
            <span class="badge bg-success speed-badge">${Math.round(vehicle.speed)} km/h</span>
          </div>
          <p class="card-text small text-muted mb-2">${vehicle.line_name}</p>
          <div class="d-flex justify-content-between align-items-center">
            <small class="text-muted">
              ${vehicle.direction === "OUTBOUND" ? '<i class="bi bi-arrow-up-circle"></i> POLAZAK' : '<i class="bi bi-arrow-down-circle"></i> DOLAZAK'}
            </small>
            <button class="btn btn-sm btn-outline-primary" onclick="focusVehicle('${vehicle.vehicle_id}'); event.stopPropagation();">
              <i class="bi bi-geo-alt-fill"></i> Prikaži
            </button>
          </div>
        </div>
      </div>
    `;

    listDiv.appendChild(col);
  });
}

function focusVehicle(vehicleId) {
  const marker = vehicleMarkers[vehicleId];
  if (marker) {
    document.getElementById('map').scrollIntoView({
      behavior: 'smooth',
      block: 'start'
    });

    setTimeout(() => {
      map.setView(marker.getLatLng(), 16, {
        animate: true,
        duration: 0.5
      });
      marker.openPopup();
    }, 500);
  }
}

function updateStats() {
  const vehicles = Object.values(vehicleData);

  document.getElementById('active-vehicles-count').textContent = vehicles.length;

  const speeds = vehicles.map(v => v.speed);
  const avgSpeed = speeds.length > 0
      ? Math.round(speeds.reduce((a, b) => a + b, 0) / speeds.length)
      : 0;
  document.getElementById('avg-speed').textContent = avgSpeed;

  const activeLines = new Set(vehicles.map(v => v.line));
  document.getElementById('active-lines').textContent = activeLines.size;
}