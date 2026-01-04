# blog-to-podcast
A powerful AI tool that turns any blog post or technical article into an engaging, studio-quality podcast episode. Built with **Streamlit**, **Agno Agents**, and **ElevenLabs**.

## What is this?

This application is an autonomous AI Agent workflow. It takes a URL as input, scrapes the content, understands the context, and generates a conversational audio summary.

Unlike standard text-to-speech tools, this project features an **"Interview Mode"** where two AI agents (a Host and a Guest) discuss the article in a realistic back-and-forth dialogue, dynamically switching voices to simulate a real podcast recording.

---

## Key Features

- **🕵️ Smart Scraping:** Uses **Firecrawl** to cleanly extract main content from complex web pages, ignoring ads and popups.
- **🧠 Model Agnostic:** Choose your "Brain" — supports **OpenAI GPT-4o**, **Google Gemini 1.5 Pro**, and **Anthropic Claude 3.5 Sonnet**.
- **🎭 Dynamic Personalities:** Change the host's vibe instantly:
  - _Conversational_ (Friendly chat)
  - _Professional_ (NPR-style news)
  - _Enthusiastic_ (High-energy hype)
  - _Sarcastic_ (Witty tech critic)
- **👥 Interview Mode:** Automatically parses the generated script into a dialogue and stitches together different voice IDs for a seamless 2-person conversation.
- **🎧 Instant Playback:** Listen immediately in the browser or download the `.mp3` for later.

---

## Tech Stack

- **Framework:** [Streamlit](https://streamlit.io/) (UI)
- **Agent Orchestration:** [Agno](https://github.com/agno-agi/agno) (formerly Phidata)
- **Web Scraper:** [Firecrawl](https://www.firecrawl.dev/)
- **Audio Synthesis:** [ElevenLabs](https://elevenlabs.io/)
- **LLMs:** OpenAI, Google Gemini, Anthropic

---

## Setup & Requirements

### 1. Prerequisites

You will need API keys for the following services:

- **OpenAI API Key** (or Google/Anthropic keys)
- **ElevenLabs API Key**
- **Firecrawl API Key**
- **Python 3.9+**: Ensure you have Python 3.9 or higher installed.

### 2. Clone the Repository

```bash
git clone [https://github.com/KISHORE110504/blog-to-podcast.git](https://github.com/KISHORE110504/blog-to-podcast.git)
```

### 3. Install Dependencies

```Bash

pip install -r requirements.txt
```

## Running the App

1. Run the Streamlit server:

```
Bash

streamlit run app.py
```

2. The app will open in your browser at http://localhost:8501.

   - Enter your API keys in the sidebar.

   - Paste a blog URL and click Generate Podcast!

   - Listen to the generated podcast or download it.
