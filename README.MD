# EE WiFi Auto-Login Script

This Python script automatically detects and logs into EE WiFi captive portals, maintaining a stable internet connection by automatically reconnecting when the connection drops.

## ✨ Features

- **Automatic WiFi Management**: Automatically connects to EE WiFi when available
- **Captive Portal Detection**: Detects when you're redirected to a login portal
- **Auto-Login**: Automatically fills in your EE credentials and submits the login form
- **Connection Monitoring**: Continuously checks internet connectivity
- **Self-Healing**: Resets WiFi adapter and re-attempts login when connection fails
- **Platform**: Designed for Windows

## 📋 Prerequisites

### System Requirements
- **Windows 10/11** (script uses Windows netsh commands)
- **Python 3.13** (not tested on other version)
- **Google Chrome** (for Selenium automation)
- Administrative privileges (for WiFi management commands)

### Python Dependencies
See `requirements.txt` for full list:
- `requests==2.32.5` - For HTTP requests and captive portal detection
- `selenium==4.38.0` - For automating browser login
- `webdriver-manager==4.0.2` - For managing ChromeDriver

## 🚀 Installation

### Step 1: Clone or Download
```bash
# Clone the repository
git clone https://github.com/Lukovitch/EE-WiFi-AutoLogin.git
cd EE-WiFi-AutoLogin
```

Or download the ZIP file and extract it to a folder.

### Step 2: Set Up Python Environment
```bash
# Create a virtual environment (recommended)
python -m venv venv

# Activate the virtual environment on Windows
venv\Scripts\activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure Your Credentials
Edit the `ee-wifi.py` file and update the following variables:

```python
EE_USERNAME = "your.email@example.com"  # Your EE WiFi username/email
EE_PASSWORD = "your_password"           # Your EE WiFi password
TARGET_SSID = "EE WiFi"                 # SSID to connect to (default: "EE WiFi")
```

### Step 5: Install ChromeDriver (Automatic)
The script uses `webdriver-manager` which automatically downloads and manages ChromeDriver. Make sure you have Google Chrome installed.

## 💻 Usage

### Basic Usage
```bash
python ee-wifi.py
```

The script will:
1. Start monitoring your EE WiFi connection
2. Automatically connect to "EE WiFi" when available
3. Detect captive portal logins
4. Automatically log in with your credentials
5. Continuously monitor and maintain the connection

### Command Line Arguments
Currently, the script doesn't support command-line arguments. Configuration is done by editing the variables in the script.

## ⚙️ Configuration Options

You can modify these variables in the script:

| Variable | Description | Default |
|----------|-------------|---------|
| `EE_USERNAME` | Your EE WiFi login email | `"my.address@email.com"` |
| `EE_PASSWORD` | Your EE WiFi password | `"my_password"` |
| `TARGET_SSID` | WiFi network name to auto-connect | `"EE WiFi"` |
| `CHECK_INTERVAL` | How often to check connection (seconds) | `10` |
| `LOGIN_CHECK_URL` | URL to test for captive portal | `"http://captive.apple.com"` |

## 🐛 Troubleshooting

### Common Issues

1. **"ChromeDriver cannot be found"**
   - Make sure Google Chrome is installed
   - Run `pip install webdriver-manager --upgrade`
   - Check internet connection for auto-download

2. **Permission Errors (netsh)**
   - Run the script as Administrator
   - Or grant network configuration permissions

3. **Script doesn't detect WiFi changes**
   - Check if your WiFi interface name is "WiFi"
   - Run `netsh wlan show interfaces` to find your interface name
   - Update `interface_name` parameter in `WifiManager` class if needed

4. **Login fails**
   - Check your EE credentials
   - Update the login form element IDs in `login_to_ee_portal()` function
   - Check screenshots (`portal_screenshot.png`, `after_login.png`)

## 🔒 Security Considerations

⚠️ **Important Security Notes**:

**Password Storage**: Password is stored in plain text in the script.

## 📄 License

This project is provided as-is without warranty. Use at your own risk.
