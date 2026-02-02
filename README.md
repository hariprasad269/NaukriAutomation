# Naukri Job Application Automation

Automated script to apply for jobs on Naukri.com with anti-ban measures to keep your account safe.

## Features

- ✅ Secure login with credentials from `.env` file
- ✅ Automatic navigation to recommended jobs
- ✅ Selects and applies to first 5 jobs
- ✅ Anti-detection measures to prevent account bans
- ✅ Human-like behavior with random delays
- ✅ Session persistence

## Prerequisites

- Python 3.7 or higher
- Google Chrome browser
- ChromeDriver (or use webdriver-manager)

## Installation

1. **Clone or download this repository**

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables:**
   - Copy `.env.example` to `.env`
   - Edit `.env` and add your credentials:
```env
NAUKRI_EMAIL=your_email@example.com
NAUKRI_PASSWORD=your_password
NAUKRI_NAME=Your Name
NAUKRI_MOBILE=1234567890
```

## Usage

Run the automation script:
```bash
python naukri_automation.py
```

The script will:
1. Open Chrome browser
2. Login to Naukri with your credentials
3. Navigate to recommended jobs page
4. Select first 5 jobs
5. Click Apply button
6. Handle any popups

## Anti-Ban Measures

The script includes several features to avoid detection:
- Random delays between actions (1-3 seconds)
- Human-like typing with character-by-character delays
- User-agent spoofing
- Automation flags disabled
- Scrolls to elements before clicking
- Natural mouse movements

## Troubleshooting

### ChromeDriver Issues
If you get ChromeDriver errors:
- Download ChromeDriver from https://chromedriver.chromium.org/
- Make sure it matches your Chrome version
- Add it to your PATH or place it in the project directory

### Login Fails
- Check your credentials in `.env`
- Make sure 2FA is disabled (if applicable)
- Verify the login page hasn't changed

### Can't Find Elements
- Naukri may have updated their website
- Check the browser console for errors
- The script includes fallback selectors, but you may need to update them

### Account Concerns
- Start with small batches (1-2 applications)
- Add longer delays if needed
- Don't run too frequently (once per day recommended)

## File Structure

```
Naukri/
├── naukri_automation.py  # Main automation script
├── .env                  # Your credentials (not in git)
├── .env.example          # Template for credentials
├── requirements.txt      # Python dependencies
├── .gitignore           # Git ignore file
└── README.md            # This file
```

## Important Notes

⚠️ **Use at your own risk**: Automation may violate Naukri's terms of service. Use responsibly and don't abuse the system.

⚠️ **Account Safety**: 
- Don't apply to too many jobs at once
- Add delays between runs
- Monitor your account for any warnings

⚠️ **Keep `.env` secure**: Never commit your `.env` file to version control.

## License

This project is for educational purposes only. Use responsibly.

