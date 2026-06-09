# Political Reel Analyzer (PRA) 🧠⚖️

An AI-powered discourse auditor designed to analyze political content for rhetorical manipulation and factual accuracy. This tool uses **Gemini 3 Flash** and **WhisperX** to provide real-time audits of short-form reels and long-form documentaries.

## 🚀 Features

- **Recursive Transcript Chunking**: Efficiently processes videos over 20 minutes by splitting content into logical segments for deep analysis.
- **Logical Fallacy Audit**: Detects and categorizes manipulative rhetoric such as *Strawman*, *Ad Hominem*, and *Whataboutism* with precise timestamps.
- **Fact-Check Log & Evidence**: Identifies factual claims, provides "Whole Truth" context for partial truths, and includes direct links to external verification sources.
- **Intensity Meters**: Qualitative data is converted into quantitative 0.0 - 1.0 meters for **Emotional Manipulation** and **Political Bias**.
- **Malayalam Discourse Support**: Optimized to handle the linguistic nuances and sharp rhetoric found in Malayalam political debates.
- **Instant Playback**: Video player populates immediately upon audit request for a seamless user experience.

## 🛠️ Tech Stack

- **Frontend**: React.js, Tailwind CSS, Lucide Icons.
- **Backend**: FastAPI (Python), Uvicorn.
- **AI/ML**: Google Generative AI (Gemini), WhisperX for transcription.
- **Tools**: yt-dlp for media handling.

## 📦 Installation & Setup

1. **Clone the repository**:
   ```bash
   git clone [https://github.com/your-username/political-reel-analyzer.git](https://github.com/ajzalc2004/political-reel-analyzer.git)