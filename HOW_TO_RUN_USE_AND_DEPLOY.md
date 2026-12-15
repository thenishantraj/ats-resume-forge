# ATS Resume Forge — चलाने, इस्तेमाल करने और फ्री में Deploy करने की पूरी गाइड

यह गाइड आपको **ATS Resume Forge** (`ATS_Resume_Forge/`) को अपने Windows लैपटॉप पर चलाने, उससे हर जॉब के लिए 1-पेज ATS Resume बनवाने, और **Hugging Face Spaces** या **Render.com** पर फ्री में Deploy करने का पूरा स्टेप-बाई-स्टेप तरीका बताती है।

---

## 1. अपने Windows लैपटॉप पर कैसे रन करें (Local Setup)

इस प्रोजेक्ट में कोई भारी `.venv` बनाने की ज़रूरत नहीं है। बस ये आसान स्टेप्स फॉलो करें:

### तरीका A: 1-Click Launch (`run.bat` से — सबसे आसान)
1. अपने कंप्यूटर में `c:\Users\nisha\Downloads\ALL project and my cv\ATS_Resume_Forge\` फ़ोल्डर खोलें।
2. **`run.bat`** फ़ाइल पर डबल-क्लिक करें।
3. पहली बार चलने पर यह अपने आप:
   - `requirements.txt` से सिर्फ़ 5 हल्के Python पैकेज (`fastapi`, `uvicorn`, `pydantic`, `python-dotenv`, `httpx`) इंस्टॉल करेगा।
   - `scripts/download_tectonic.py` चलाकर हल्का **`tectonic.exe`** (LaTeX से PDF बनाने वाला सिंगल बाइनरी) `ATS_Resume_Forge/bin/` फ़ोल्डर में डाउनलोड करेगा।
   - सर्वर शुरू करके ब्राउज़र में **`http://localhost:8000`** अपने आप खोल देगा।

### तरीका B: Terminal (PowerShell / CMD) से चलाना
अगर आप टर्मिनल से चलाना चाहते हैं:
```powershell
cd "c:\Users\nisha\Downloads\ALL project and my cv\ATS_Resume_Forge"
python -m pip install -r requirements.txt
python scripts\download_tectonic.py
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```
इसके बाद ब्राउज़र में **`http://localhost:8000`** खोलें।

> **टिप:** अगर किसी कारण से नेटवर्क न हो या `tectonic.exe` डाउनलोड न हो पाए, तब भी ऐप **`.tex` mode** में काम करेगा — आप जनरेट किया हुआ LaTeX कोड **Copy .tex** या **Download .tex** करके सीधे **Overleaf** में पेस्ट करके PDF बना सकते हैं।

---

## 2. इससे काम कैसे करवाएं (Web UI इस्तेमाल करने का तरीका)

ब्राउज़र में `http://localhost:8000` खुलने के बाद:

### स्टेप 1: API Key सेट करें (Optional — लेकिन AI Tailoring के लिए बेस्ट)
- बिना API Key के भी यह ऐप **Offline Deterministic Engine** से पूरी तरह काम करता है।
- लेकिन अगर आप **Gemini** या **Groq AI** से Job Description के हिसाब से स्मार्ट Summary और Bullet Points लिखवाना चाहते हैं:
  1. ऊपर दाईं तरफ **`API Keys`** बटन पर क्लिक करें।
  2. **Preferred Provider** चुनें (`Auto`, `Gemini`, या `Groq`)।
  3. अपनी **Gemini API Key** (`AIza...`) या **Groq API Key** (`gsk_...`) डालें और **Save Settings** दबाएं। *(यह Key सिर्फ़ आपके ब्राउज़र के `localStorage` में सेव रहती है।)*
  - *(वैकल्पिक)* आप चाहें तो `ATS_Resume_Forge/.env.example` को `.env` नाम से कॉपी करके उसमें भी `GEMINI_API_KEY=` या `GROQ_API_KEY=` डाल सकते हैं।

### स्टेप 2: Job Details और Template चुनें (Left Panel)
1. **Target Company:** कंपनी का नाम लिखें (जैसे `Razorpay`, `Zscaler`, `Google`)।
2. **Target Role:** रोल का नाम लिखें (जैसे `Backend Engineer`, `AI/ML Engineer`, `InfoSec Analyst`)।
3. **Template Style:** अपने टारगेट रोल के अनुसार बटन चुनें:
   - **`Backend / SDE`** — FastAPI, Django, MERN, PostgreSQL प्रोजेक्ट्स को प्राथमिकता देता है।
   - **`AI / ML / GenAI`** — IntellectPDF (RAG), LifeOps AI (CrewAI), FraudLens AI, PrepEngine AI को प्राथमिकता देता है।
   - **`InfoSec / Cloud`** — Zscaler ZTCA, JWT/bcrypt/RBAC, और Anomaly Detection को प्राथमिकता देता है।
4. **Job Description (JD):** कंपनी की पूरी Job Description पेस्ट करें (टेस्ट करने के लिए **`Load Sample JD`** पर भी क्लिक कर सकते हैं)।
5. **`Tailor & Compile 1-Page Resume`** बटन दबाएं।

### स्टेप 3: ATS Score चेक करें और Resume डाउनलोड करें (Right Panel)
- **ATS Match Score Analysis:**
  - **Before vs. After %:** दिखाता है कि आपके बेस रिज़्यूमे के मुकाबले नया टेलर्ड रिज़्यूमे JD से कितना मैच करता है।
  - **Matched Keywords (हरा रंग):** वे स्किल्स जो JD और आपके नए रिज़्यूमे दोनों में हैं।
  - **Missing / Recommended (पीला रंग):** वे कीवर्ड्स जो JD में थे लेकिन आपके प्रोफ़ाइल में नहीं मिले।
  - **Selected Projects:** बताता है कि `master_profile.json` के 17 प्रोजेक्ट्स में से कौन से **टॉप 3 प्रोजेक्ट** चुने गए (ताकि रिज़्यूमे строго 1 पेज में फिट रहे)।
- **Live 1-Page PDF Preview & Export:**
  - स्क्रीन के अंदर ही तुरंत **PDF Preview** दिख जाएगा।
  - **`Download PDF`** से 1-पेज PDF डाउनलोड करें।
  - **`View LaTeX` / `Copy .tex` / `.tex`** बटन से पूरा LaTeX कोड देखें, कॉपी करें, या `.tex` फ़ाइल डाउनलोड करें।
- **Saved History Drawer:**
  - ऊपर **`History`** बटन पर क्लिक करके आप पहले बनाए गए सभी रिज़्यूमे (Company, Role, ATS Score, Date के साथ) दोबारा देख और डाउनलोड कर सकते हैं। यह डेटा `ATS_Resume_Forge/data/history.db` में सेव रहता है।

---

## 3. फ्री में कहाँ और कैसे Deploy करें (Free Cloud Deployment)

चूँकि इस ऐप में `Dockerfile` पहले से बना हुआ है (जिसमें Python + Tectonic LaTeX Compiler दोनों शामिल हैं), आप इसे **बिल्कुल फ्री** में नीचे दिए गए दो प्लेटफॉर्म्स पर होस्ट कर सकते हैं:

---

### विकल्प 1: Hugging Face Spaces (सबसे बेस्ट — Docker Free Tier)
Hugging Face Spaces पर आपको फ्री में 16GB RAM और Docker सपोर्ट मिलता है, जिससे LaTeX से PDF बनाना बहुत तेज़ चलता है।

1. [huggingface.co](https://huggingface.co/) पर लॉगिन करें।
2. ऊपर **New** → **Space** पर क्लिक करें।
3. **Space name** डालें (जैसे `ats-resume-forge`)।
4. **Select the Space SDK** में **`Docker`** चुनें → Template में **Blank** चुनें → **Create Space** दबाएं।
5. अब अपने `ATS_Resume_Forge/` फ़ोल्डर की **सारी फ़ाइलें** (`backend/`, `frontend/`, `templates/`, `data/master_profile.json`, `Dockerfile`, `requirements.txt`, `README.md`) इस Space की Git रिपॉज़िटरी में पुश या अपलोड करें:
   ```bash
   git clone https://huggingface.co/spaces/<YOUR_USERNAME>/ats-resume-forge
   # ATS_Resume_Forge के अंदर की सभी फ़ाइलें यहाँ कॉपी करें (bin/ और data/history.db को छोड़कर)
   git add .
   git commit -m "Deploy ATS Resume Forge"
   git push
   ```
6. *(Optional)* Space के **Settings → Variables and secrets** में जाकर `GEMINI_API_KEY` या `GROQ_API_KEY` को Secret के रूप में जोड़ दें (या आप लाइव साइट पर UI के `API Keys` बटन से भी डाल सकते हैं)।
7. कुछ मिनटों में Docker बिल्ड पूरा होगा और आपका ऐप लाइव URL (`https://<YOUR_USERNAME>-ats-resume-forge.hf.space`) पर चलने लगेगा! *(Dockerfile पहले से पोर्ट `7860` के लिए सेट है।)*

---

### विकल्प 2: Render.com (Docker Web Service — Free Tier)
1. सबसे पहले `ATS_Resume_Forge/` फ़ोल्डर को अपने **GitHub** अकाउंट में एक नए Repository (जैसे `ats-resume-forge`) में पुश करें।
2. [render.com](https://render.com/) पर लॉगिन करें और **New +** → **Web Service** चुनें।
3. अपना GitHub Repository कनेक्ट करें।
4. सेटिंग्स में:
   - **Language / Runtime:** `Docker` चुनें।
   - **Instance Type:** `Free` चुनें।
   - *(Optional)* **Environment Variables** में `GEMINI_API_KEY` या `GROQ_API_KEY` जोड़ें।
5. **Deploy Web Service** पर क्लिक करें। Render अपने आप `Dockerfile` से बिल्ड करके आपको एक लाइव `https://...onrender.com` लिंक दे देगा।

---

## 4. ज़रूरी सावधानियाँ (Troubleshooting)
- **Port 8000 पहले से इस्तेमाल में हो तो:** टर्मिनल में `--port 8080` या `--port 8001` देकर चलाएं:
  `python -m uvicorn backend.main:app --host 0.0.0.0 --port 8080`
- **GitHub / Hugging Face पर पुश करते समय:** `.env` फ़ाइल, `bin/tectonic.exe`, और `data/pdfs/` को पुश न करें — सिर्फ़ कोड, `templates/`, `frontend/`, `data/master_profile.json`, `requirements.txt`, और `Dockerfile` पुश करें।
- **Naukri Campus Young Turks & Skills Guardrail:** ऐप हमेशा `master_profile.json` से ही असली डेटा लेता है, `C++` जैसी अनलर्न्ड भाषाएं कभी नहीं जोड़ता, और Young Turks को **Top 1% (99+ percentile)** के रूप में दिखाता है।
