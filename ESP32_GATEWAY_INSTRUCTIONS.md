# ESP32 Bluetooth Beacon Gateway - Implementation Guide

Build an ESP32-based gateway that detects BLE beacons and reports them to the Beacon Detection System.

## Table of Contents

1. [Hardware Requirements](#hardware-requirements)
2. [Software Setup](#software-setup)
3. [Code Implementation](#code-implementation)
4. [Gateway Configuration](#gateway-configuration)
5. [Testing](#testing)
6. [Troubleshooting](#troubleshooting)

---

## Hardware Requirements

### Components Needed

- **ESP32 Development Board** (e.g., ESP32-DEVKIT-V1)
  - Built-in WiFi and Bluetooth LE
  - USB micro-B port for programming
  - 3.3V operating voltage
  
- **Micro USB Cable** (for programming and power)

- **Power Supply**
  - USB power adapter (5V, 1A minimum)
  - Or battery (LiPo 3.7V-4.2V with charging circuit)

### Optional Components

- LED (for status indication)
- Push button (for reset/configuration)
- Resistors (220Ω for LED current limiting)

### Network Requirements

- WiFi network (2.4GHz or 5GHz)
- Access to Beacon Server (http://server-ip:5000)
- Stable connection (gateway should reconnect automatically if WiFi drops)

---

## Software Setup

### Option 1: Arduino IDE (Recommended for Beginners)

#### Step 1: Install Arduino IDE

Download from: https://www.arduino.cc/en/software

#### Step 2: Add ESP32 Board Support

1. Open Arduino IDE
2. Go to **File → Preferences**
3. In "Additional boards manager URLs", add:
   ```
   https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
   ```
4. Click **OK**
5. Go to **Tools → Board → Boards Manager**
6. Search for "ESP32"
7. Install "esp32" by Espressif Systems (latest version)

#### Step 3: Select Board and Port

1. Go to **Tools → Board → ESP32 Arduino**
2. Select: **ESP32 Dev Module**
3. Go to **Tools → Port** and select the COM port where ESP32 is connected
4. Set other settings:
   - **Flash Freq**: 80 MHz
   - **Upload Speed**: 921600
   - **Flash Size**: 4MB

#### Step 4: Install Required Libraries

1. Go to **Sketch → Include Library → Manage Libraries**
2. Install these libraries:
   - **WiFi** (built-in, no install needed)
   - **ArduinoJson** (by Benoit Blanchon) - v6.x or higher
   - **BLEDevice** (built-in with ESP32 core)

### Option 2: PlatformIO (Advanced)

#### Step 1: Install PlatformIO CLI

```bash
pip install platformio
```

#### Step 2: Create New Project

```bash
platformio init --board esp32dev --framework espidf
```

#### Step 3: Add Dependencies to platformio.ini

```ini
[env:esp32dev]
platform = espressif32
board = esp32dev
framework = espidf
lib_deps = 
    bblanchon/ArduinoJson@^6.20.0
```

---

## Code Implementation

### Complete ESP32 Gateway Sketch

Create a new file in Arduino IDE: **File → New → Save As**

Name it: `esp32_beacon_gateway.ino`

```cpp
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <BLEDevice.h>
#include <BLEUtils.h>
#include <BLEScan.h>
#include <BLEAdvertisedDevice.h>
#include <time.h>

// ============================================================================
// CONFIGURATION - EDIT THESE VALUES
// ============================================================================

// WiFi Configuration
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

// Server Configuration
const char* serverUrl = "http://192.168.1.100:5000/api/beacon-event";
const char* gatewayId = "GATEWAY_ENTRANCE";  // Must match gateway_id in database
const char* gatewayMac = "AA:BB:CC:DD:EE:01"; // Gateway MAC address

// Bluetooth Scan Configuration
#define SCAN_DURATION 10       // Scan duration in seconds
#define SCAN_INTERVAL 15       // Interval between scans in seconds
#define RSSI_FILTER -80        // Only report beacons stronger than this RSSI

// ============================================================================
// GLOBAL VARIABLES
// ============================================================================

BLEScan* pBLEScan;
int scanCount = 0;
unsigned long lastScanTime = 0;
unsigned long wifiLastCheckTime = 0;

// ============================================================================
// SETUP - Runs once at startup
// ============================================================================

void setup() {
  Serial.begin(115200);
  delay(1000);
  
  Serial.println("\n\n");
  Serial.println("╔════════════════════════════════════════════════════════════╗");
  Serial.println("║         ESP32 BEACON GATEWAY - STARTING UP                ║");
  Serial.println("╚════════════════════════════════════════════════════════════╝");
  
  // Initialize LED pin if you're using one
  pinMode(2, OUTPUT);  // GPIO 2 is typically the built-in LED
  
  // Initialize BLE
  initBLE();
  
  // Connect to WiFi
  connectToWiFi();
  
  // Set time (needed for accurate timestamps)
  configTime(0, 0, "pool.ntp.org", "time.nist.gov");
  
  Serial.println("[OK] System initialized and ready to scan");
}

// ============================================================================
// MAIN LOOP
// ============================================================================

void loop() {
  // Check WiFi connection every 30 seconds
  if (millis() - wifiLastCheckTime > 30000) {
    if (WiFi.status() != WL_CONNECTED) {
      Serial.println("[ERROR] WiFi disconnected, attempting reconnect...");
      connectToWiFi();
    }
    wifiLastCheckTime = millis();
  }
  
  // Perform BLE scan at regular intervals
  if (millis() - lastScanTime > SCAN_INTERVAL * 1000) {
    performBLEScan();
    lastScanTime = millis();
  }
  
  delay(1000);  // Check every 1 second
}

// ============================================================================
// BLE FUNCTIONS
// ============================================================================

void initBLE() {
  Serial.println("[*] Initializing BLE...");
  BLEDevice::init("");
  pBLEScan = BLEDevice::getScan();
  pBLEScan->setAdvertisedDeviceCallbacks(new MyAdvertisedDeviceCallbacks(), false);
  pBLEScan->setActiveScan(true);
  pBLEScan->setInterval(100);
  pBLEScan->setWindow(99);
  Serial.println("[OK] BLE initialized");
}

void performBLEScan() {
  scanCount++;
  Serial.println("\n" + String("═══════════════════════════════════════════════════════════"));
  Serial.println("[*] BLE Scan #" + String(scanCount) + " starting (duration: " + String(SCAN_DURATION) + "s)");
  
  BLEScanResults foundDevices = pBLEScan->start(SCAN_DURATION, false);
  
  Serial.println("[*] Scan complete - found " + String(foundDevices.getCount()) + " devices");
  pBLEScan->clearResults();
}

class MyAdvertisedDeviceCallbacks : public BLEAdvertisedDeviceCallbacks {
  void onResult(BLEAdvertisedDevice advertisedDevice) {
    int rssi = advertisedDevice.getRSSI();
    
    // Filter by RSSI strength
    if (rssi < RSSI_FILTER) {
      return;
    }
    
    String macAddress = advertisedDevice.getAddress().toString().c_str();
    
    // Try to extract UUID if advertising as iBeacon or standard BLE device
    String uuid = extractUUID(advertisedDevice);
    
    // Only report if we found a UUID
    if (uuid.length() > 0) {
      Serial.println("  [+] Device found:");
      Serial.println("      MAC: " + macAddress);
      Serial.println("      UUID: " + uuid);
      Serial.println("      RSSI: " + String(rssi) + " dBm");
      
      // Send to server
      sendBeaconToServer(macAddress, uuid, rssi);
    }
  }
};

// Extract UUID from BLE advertisement
String extractUUID(BLEAdvertisedDevice device) {
  // If device has name with UUID pattern, extract it
  String devName = String(device.getName().c_str());
  
  // Check if it has standard UUID format (36 characters with dashes)
  if (devName.length() == 36 && devName.indexOf("-") != -1) {
    return devName;
  }
  
  // Try to extract from manufacturer data (iBeacon format)
  // Format: 4c000215 + 16-byte UUID + 2-byte major + 2-byte minor + 1-byte TX
  std::string mfgData = device.getManufacturerData();
  if (mfgData.length() >= 21) {
    // This is likely an iBeacon
    uint8_t* data = (uint8_t*)mfgData.c_str();
    if (data[0] == 0x4c && data[1] == 0x00) {  // Apple manufacturer ID
      // Extract 16-byte UUID
      char uuidStr[37];
      sprintf(uuidStr, "%02x%02x%02x%02x-%02x%02x-%02x%02x-%02x%02x-%02x%02x%02x%02x%02x%02x",
        data[2], data[3], data[4], data[5],
        data[6], data[7],
        data[8], data[9],
        data[10], data[11],
        data[12], data[13], data[14], data[15], data[16], data[17]);
      return String(uuidStr);
    }
  }
  
  // If no UUID found, don't report this device
  return "";
}

// ============================================================================
// WiFi FUNCTIONS
// ============================================================================

void connectToWiFi() {
  Serial.println("[*] Connecting to WiFi: " + String(ssid));
  
  WiFi.mode(WIFI_STA);
  WiFi.begin(ssid, password);
  
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 20) {
    delay(500);
    Serial.print(".");
    attempts++;
  }
  
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\n[OK] WiFi connected");
    Serial.println("    IP: " + WiFi.localIP().toString());
    Serial.println("    Signal: " + String(WiFi.RSSI()) + " dBm");
  } else {
    Serial.println("\n[ERROR] Failed to connect to WiFi");
    Serial.println("    Check SSID and password");
  }
}

// ============================================================================
// HTTP FUNCTIONS
// ============================================================================

void sendBeaconToServer(String macAddress, String uuid, int rssi) {
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("[ERROR] WiFi not connected, skipping send");
    return;
  }
  
  HTTPClient http;
  
  // Build JSON payload
  StaticJsonDocument<256> doc;
  doc["mac_address"] = macAddress;
  doc["uuid"] = uuid;
  doc["gateway_id"] = gatewayId;
  doc["rssi"] = rssi;
  doc["timestamp"] = getISO8601Timestamp();
  
  String payload;
  serializeJson(doc, payload);
  
  // Send POST request
  http.begin(serverUrl);
  http.addHeader("Content-Type", "application/json");
  
  Serial.println("[*] Sending to server: " + String(serverUrl));
  
  int httpCode = http.POST(payload);
  
  if (httpCode == HTTP_CODE_OK) {
    String response = http.getString();
    Serial.println("[OK] Server response: " + response);
    digitalWrite(2, HIGH);  // LED on
    delay(100);
    digitalWrite(2, LOW);   // LED off
  } else {
    Serial.println("[ERROR] HTTP error: " + String(httpCode));
    Serial.println("    Response: " + http.getString());
  }
  
  http.end();
}

// ============================================================================
// TIME FUNCTIONS
// ============================================================================

String getISO8601Timestamp() {
  time_t now = time(nullptr);
  struct tm* timeinfo = localtime(&now);
  
  char buffer[25];
  strftime(buffer, sizeof(buffer), "%Y-%m-%dT%H:%M:%S", timeinfo);
  
  return String(buffer);
}

// ============================================================================
// END OF CODE
// ============================================================================
```

---

## Gateway Configuration

### Step 1: Configure WiFi Credentials

Edit these lines in the code:

```cpp
const char* ssid = "YOUR_WIFI_SSID";           // Your WiFi network name
const char* password = "YOUR_WIFI_PASSWORD";    // Your WiFi password
```

### Step 2: Configure Server Address

Edit this line to match your Beacon Server:

```cpp
const char* serverUrl = "http://192.168.1.100:5000/api/beacon-event";
//                            ↑ Change to your server IP/hostname
```

**Finding your server IP:**
```bash
# On Raspberry Pi running the server:
hostname -I
# Example output: 192.168.1.100

# From ESP32 serial monitor, check if it can ping:
# [OK] WiFi connected
#     IP: 192.168.1.105
```

### Step 3: Configure Gateway ID

Edit this line to match a gateway in your database:

```cpp
const char* gatewayId = "GATEWAY_ENTRANCE";
```

**Valid gateway IDs from sample data:**
- `GATEWAY_ENTRANCE`
- `GATEWAY_CLASSROOM_A`
- `GATEWAY_LIBRARY`

Or add new ones via the dashboard.

### Step 4: Configure Scan Settings

Adjust these for your use case:

```cpp
#define SCAN_DURATION 10       // How long to scan (seconds)
#define SCAN_INTERVAL 15       // Time between scans (seconds)
#define RSSI_FILTER -80        // Minimum signal strength (dBm)
```

**RSSI Values Guide:**
- `-40 dBm`: Very close (1-2 meters)
- `-60 dBm`: Close (5-10 meters)
- `-80 dBm`: Medium distance (15-30 meters)
- `-100 dBm`: Far away (very weak signal)

**Recommendations:**
- Classroom/entrance: `-70` to `-80` dBm
- Large room: `-80` to `-90` dBm
- Outdoor: `-90` to `-100` dBm

---

## Testing

### Step 1: Upload Code to ESP32

1. Connect ESP32 to computer via USB
2. In Arduino IDE, click **Sketch → Upload** (or Ctrl+U)
3. Wait for "Leaving... Hard resetting via RTS pin" message

### Step 2: Monitor Serial Output

1. Click **Tools → Serial Monitor** (or Ctrl+Shift+M)
2. Set baud rate to **115200** (bottom right)
3. Reset ESP32 by pressing the "EN" button

**Expected output:**

```
╔════════════════════════════════════════════════════════════╗
║         ESP32 BEACON GATEWAY - STARTING UP                ║
╚════════════════════════════════════════════════════════════╝
[*] Initializing BLE...
[OK] BLE initialized
[*] Connecting to WiFi: MyNetwork
.....
[OK] WiFi connected
    IP: 192.168.1.105
    Signal: -42 dBm
[OK] System initialized and ready to scan

═══════════════════════════════════════════════════════════
[*] BLE Scan #1 starting (duration: 10s)
[*] Scan complete - found 3 devices
  [+] Device found:
      MAC: aa:bb:cc:dd:ee:01
      UUID: 550e8400-e29b-41d4-a716-446655440001
      RSSI: -45 dBm
[*] Sending to server: http://192.168.1.100:5000/api/beacon-event
[OK] Server response: {"log_id":80,"ok":true}
```

### Step 3: Verify in Dashboard

1. Open browser: `http://server-ip:5000`
2. Go to **Live Monitoring**
3. You should see beacon events appearing in real-time

### Step 4: Check Reports

1. Go to **Reports → Daily Attendance**
2. Select date and verify students are detected

---

## Adding Student Beacons

Students need to wear/carry BLE beacon devices that advertise their UUID.

### Option 1: Use Commercial iBeacons

Products like Estimote, AltBeacon, etc.

**Setup:**
1. Configure beacon with UUID from student record
2. Set major/minor codes (optional)
3. Place in student's locker/bag

### Option 2: Use Mobile App

Apps like "iBeacon Simulator" (iOS) or "BLE Beacon" (Android) can emulate beacons.

**Setup:**
1. Install app on student's phone
2. Enter UUID: `550e8400-e29b-41d4-a716-446655440001` (example)
3. Keep app running in background

### Option 3: Create Custom Beacon with Arduino

Use another Arduino/ESP32 as beacon:

```cpp
#include <BLEDevice.h>
#include <BLEUtils.h>
#include <BLEServer.h>

void setup() {
  BLEDevice::init("Beacon");
  BLEServer *pServer = BLEDevice::createServer();
  
  BLEAdvertising *pAdvertising = BLEDevice::getAdvertising();
  pAdvertising->setScanResponseData(new BLEAdvertisementData());
  pAdvertising->start();
}

void loop() {
  delay(1000);
}
```

---

## Troubleshooting

### Issue: "WiFi disconnected" in Serial Monitor

**Solution:**
- Check SSID and password spelling
- Verify WiFi is 2.4GHz (some routers default to 5GHz)
- Increase WiFi power: `WiFi.setTxPower(WIFI_POWER_19_5dBm);`

### Issue: "No devices found" during BLE scan

**Solution:**
- Verify beacons are powered on and broadcasting
- Check RSSI filter isn't too high (use -100 for testing)
- Move beacons closer to ESP32
- Try increasing `SCAN_DURATION` to 20-30 seconds

### Issue: "HTTP error" when sending to server

**Solution:**
- Verify server URL is correct
- Check server is running: `curl http://192.168.1.100:5000/`
- Verify ESP32 can ping server: Add this to code:
  ```cpp
  if (WiFi.hostByName("192.168.1.100", ipaddr)) {
    Serial.println("DNS resolution successful");
  }
  ```
- Check firewall isn't blocking port 5000

### Issue: "Unknown student UUID" error from server

**Solution:**
- Verify UUID matches exactly in database
- In Dashboard, go to Students and check the UUID
- Make sure beacon is broadcasting that exact UUID

### Issue: "MAC address mismatch" error

**Solution:**
- This means the student record has a different MAC address stored
- Update student MAC in Dashboard to match beacon's MAC
- Or re-register the student

### Issue: ESP32 keeps rebooting

**Solution:**
- Check USB power supply (needs stable 5V)
- Try different USB cable
- Try lower WiFi TX power: `WiFi.setTxPower(WIFI_POWER_7dBm);`

---

## Next Steps

1. **Deploy multiple gateways** for better coverage
2. **Calibrate RSSI** for your physical space
3. **Optimize scan intervals** based on detection accuracy needed
4. **Add battery power** and deep sleep for portability
5. **Monitor logs** for system health

## Support

For issues:
1. Check Serial Monitor output
2. Verify configuration values
3. Consult [Espressif ESP32 Docs](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/)
4. Check [Arduino BLE Examples](https://github.com/espressif/arduino-esp32/tree/master/libraries/BLE)

---

**Last Updated:** January 2026
**Compatible with:** Beacon Detection System v1.0
