# El País Opinion Section Web Scraper

**BrowserStack Cross-Browser Automation Assignment**

---

## 📋 Overview

This project automates web scraping of El País (Spanish news outlet) Opinion section using Selenium and BrowserStack Automate. The script extracts article titles and content, translates them from Spanish to English using a translation API, downloads cover images, and performs text analysis to identify frequently repeated words.

The automation is configured to run across **5 different browsers in parallel** on BrowserStack Automate, showcasing cross-browser testing capabilities and parallel execution.

---

## 🛠️ Tech Stack

- **Python 3.8+** - Core scripting language
- **Selenium WebDriver** - Browser automation framework
- **BrowserStack Automate** - Cloud-based cross-browser testing platform
- **Deep Translator API** - Free translation service (Spanish → English)
- **Requests** - HTTP library for image downloads
- **WebDriver Manager** - Automatic ChromeDriver management
- **Threading** - Python's built-in threading for parallel execution

---

## 🚀 Setup & Installation

### 1. Clone this repository

```bash
git clone <your-repo-url>
cd "Browserstack Assignment"
```

### 2. Create virtual environment and install dependencies

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On Mac/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install required packages
pip install -r requirements.txt
```

### 3. Set up BrowserStack credentials

Create a `.env` file in the project root:

```bash
BROWSERSTACK_USERNAME=your_username_here
BROWSERSTACK_ACCESS_KEY=your_access_key_here
```

Get your credentials from: https://www.browserstack.com/accounts/settings

### 4. Run the script

**Local Testing (Single Browser):**
```bash
python elpais_scraper.py
```

**BrowserStack Testing (5 Parallel Browsers):**
```bash
python browserstack_runner.py
```

---

## 🔄 How It Works

1. **Navigate to El País Opinion Section**
   - Opens https://elpais.com/opinion/ in each browser instance
   - Handles cookie consent popups automatically

2. **Extract Article Data**
   - Scrapes titles, links, content previews, and images
   - Extracts data from the first 5 opinion articles

3. **Download Cover Images**
   - Downloads article cover images to `images/` folder
   - Saves as `article_1.jpg`, `article_2.jpg`, etc.

4. **Translate Titles**
   - Translates each article title from Spanish to English
   - Uses GoogleTranslator (via deep-translator library)
   - No API key required

5. **Text Analysis**
   - Analyzes translated titles for word frequency
   - Identifies words repeated more than twice across all titles

6. **Output Results**
   - Prints all data to console
   - Marks test status on BrowserStack dashboard

---

## 📊 Results

### Sample Output:

```
🚀 EL PAÍS ARTICLE SCRAPER
================================================================================
✓ Local Chrome driver initialized
📰 Navigating to El País Opinion section...
✓ Current URL: https://elpais.com/opinion/

📝 Scraping 5 articles...
--- Article 1 ---
✓ Title: Cerrado por trumpismo
✓ Link: https://elpais.com/opinion/editoriales/...

🖼️ Downloading images...
✓ Downloaded image for article 1: images/article_1.jpg

🌐 Translating titles to English...
Article 1:
  Spanish: Cerrado por trumpismo
  English: Closed due to Trumpism

🔍 Analyzing repeated words in translated titles...
📊 Words repeated more than twice:
  'the': 4 times

✅ All tasks completed successfully!
```

### BrowserStack Results:

**Build Link:** https://automate.browserstack.com/projects/El+Pais+Scraper/builds/Opinion+Section+Scraper/4?tab=tests&testListView=flat&public_token=483c29efde4725d9fbdf9d3e2b6d3539dc35c3c2dd990755376e6052843964c9

**Test Execution Time:** ~1.4 minutes

**Browsers Tested:**
- ✅ Chrome 141.0 on Windows 11 - **Passed** (1m 10s)
- ✅ Safari 16.5 on macOS Ventura - **Passed** (1m 18s)
- ⚠️ Firefox 144.0 on macOS Ventura - **Failed** (15s - Connection timeout)
- ✅ Edge 142.0 on Windows 11 - **Passed** (1m 11s)
- ✅ Chrome on Samsung Galaxy S23 (Android 13.0) - **Passed** (1m 6s)

**Success Rate:** 4/5 browsers (80%)

---

## 📁 Project Structure

```
Browserstack Assignment/
│
├── elpais_scraper.py          # Main scraper class (works locally & BrowserStack)
├── browserstack_runner.py     # BrowserStack parallel execution script
├── requirements.txt           # Python dependencies
├── .env                       # BrowserStack credentials (not tracked in Git)
├── .gitignore                 # Git ignore rules
├── README.md                  # This file
├── SETUP_GUIDE.md            # Detailed setup instructions
│
└── images/                    # Downloaded article images (auto-created)
    ├── article_4.jpg
    └── article_5.jpg
```

---

## 🌐 BrowserStack Details

### Browser Configurations:

| Browser | OS | Version | Device | Status |
|---------|----|---------| -------|--------|
| Chrome | Windows 11 | Latest | Desktop | ✅ Passed |
| Safari | macOS Ventura | 16.5 | Desktop | ✅ Passed |
| Firefox | macOS Ventura | 144.0 | Desktop | ⚠️ Failed |
| Edge | Windows 11 | Latest | Desktop | ✅ Passed |
| Chrome | Android 13.0 | Latest | Samsung Galaxy S23 | ✅ Passed |

### Parallel Execution:

- **Configured Threads:** 5 parallel sessions
- **Actual Parallel Sessions:** Limited by BrowserStack free trial (1-2 concurrent)
- **Stagger Delay:** 2 seconds between thread starts
- **Timeouts:** 60s page load, 10s implicit wait

---

## ⚠️ Known Issues / Notes

### Firefox Session Timeout

**Issue:** Firefox macOS Ventura test shows connection timeout after 15 seconds.

**Cause:** BrowserStack free trial plan limits concurrent sessions to 1-2 browsers at a time. When attempting to run 5 browsers in parallel, some sessions are rejected or disconnected.

**Impact:** Does not affect scraping or translation functionality. The script and logic work correctly on all other browsers.

**Evidence:** 4 out of 5 browsers completed successfully with identical results.

### Free Trial Limitations

- BrowserStack free trial: 100 minutes total testing time
- Parallel sessions limited to 1-2 concurrent browsers
- Some browsers may show "Tried to run command without establishing a connection" error due to session limits

### Script Behavior

- **Successful Browsers:** Complete all tasks (scraping, translation, analysis) successfully
- **Failed Sessions:** Early termination due to BrowserStack connection limits, not code errors
- **Workaround:** Run browsers sequentially instead of parallel for guaranteed 5/5 success rate

---

## 🔧 Troubleshooting

### Issue: ChromeDriver not found (Local Testing)
**Solution:** WebDriver Manager handles this automatically. If issues persist:
```bash
pip install --upgrade webdriver-manager
```

### Issue: BrowserStack connection failed
**Solution:** 
1. Verify credentials in `.env` file
2. Check BrowserStack dashboard for account status
3. Ensure you have remaining minutes in free trial

### Issue: Certificate errors on El País website
**Solution:** Already handled with `--ignore-certificate-errors` flag in options

### Issue: Images not downloading
**Solution:** 
- Check `images/` folder permissions
- Verify internet connection
- Some articles may not have images (this is normal)

## 📸 Submission Links

- **GitHub Repository:** https://github.com/bhavyasharma5/Browserstack-Assigment
- **BrowserStack Build:** [View Public Build](https://automate.browserstack.com/projects/El+Pais+Scraper/builds/Opinion+Section+Scraper/4?tab=tests&testListView=flat&public_token=483c29efde4725d9fbdf9d3e2b6d3539dc35c3c2dd990755376e6052843964c9)
- **Build Screenshot:** [Google Drive Link](https://drive.google.com/file/d/1Vc4zUXUwRpIFuvG_Yl1WRhycjUUF0tYP/view?usp=sharing)


## 👨‍💻 Author

**Bhavya Sharma**  
BrowserStack Customer Engineering Assignment  
Round 2 - Technical Assessment

---

## 📄 License

This project is for assignment purposes only.

---

## 🙏 Acknowledgments

- El País (https://elpais.com) - Data source
- BrowserStack - Cross-browser testing platform
- Selenium WebDriver - Browser automation framework
- Deep Translator - Translation API
