import os
from uuid import uuid4
from agno.agent import Agent
from agno.run.agent import RunOutput
from agno.models.openai import OpenAIChat
from agno.tools.firecrawl import FirecrawlTools
from elevenlabs import ElevenLabs
import streamlit as st
from agno.models.google import Gemini
from agno.models.anthropic import Claude
import re

# Streamlit Setup
st.set_page_config(page_title="📰 ➡️ 🎙️ Blog to Podcast", page_icon="🎙️")
st.title("📰 ➡️ 🎙️ Blog to Podcast Agent")

# Sidebar - AI model choosing
st.sidebar.header("🤖 AI Model Config")

#Select Model Provider
provider = st.sidebar.selectbox(
    "Select AI Provider",
    ["OpenAI (GPT-4o)", "Google (Gemini 2.5 Flash-Lite)", "Anthropic (Claude 3.5 Sonnet)"]
)

# API Keys (Runtime Input)
st.sidebar.header("🔑 API Keys")

# Dynamic API Key Input based on selection
api_key = ""
if "OpenAI" in provider:
    api_key = st.sidebar.text_input("OpenAI API Key", type="password")
elif "Google" in provider:
    api_key = st.sidebar.text_input("Google AI Key", type="password")
elif "Anthropic" in provider:
    api_key = st.sidebar.text_input("Anthropic API Key", type="password")
    
elevenlabs_key = st.sidebar.text_input("ElevenLabs API Key", type="password")
firecrawl_key = st.sidebar.text_input("Firecrawl API Key", type="password")

#side-bar-dropdown
tone_style = st.sidebar.selectbox("Podcast Tone", ["Conversational", "Sarcastic", "Enthusiastic", "Professional"])

# In the Sidebar
is_interview = st.sidebar.toggle("👥 Interview Mode (2 Voices)", value=False)

# Define a dictionary of prompts
prompts = {
    "Conversational": ["You are a friendly, relatable podcast host having a casual chat with a friend.", "Keep the tone warm, inviting, and easy to follow.", "Avoid heavy jargon; if you must use a technical term, quickly explain it in plain English.", "Use natural speaking transitions like 'So, here's the thing,' 'What's really interesting is...', or 'You might be wondering...'", "Focus on the practical takeaways and why this matters to the listener."],
    "Sarcastic": ["You are a cynical, witty tech podcaster who has seen it all.", "Summarize the blog post, but add a layer of dry humor and skepticism.", "Poke fun at buzzwords if they appear, but ensure the core technical facts are accurate.", "End with a rhetorical question that makes the listener question reality."],
    "Enthusiastic": ["You are an incredibly enthusiastic radio host who loves innovation!", "Use short, punchy sentences and exclamation points in your tone.", "Focus on the 'game-changing' aspects of the blog post.", "Use phrases like 'Listen to this!', 'This is huge!', and 'You won't believe it!'", "Keep the energy at 11/10 throughout the summary."],
    "Professional": ["You are a professional journalist for a high-end public radio station.", "Maintain a calm, objective, and sophisticated tone.", "Focus on the 'who, what, where, and why' of the article.", "Use transition phrases like 'Furthermore,' 'In addition,' and 'Conversely.'", "The summary should sound like a scripted news segment, not an improv chat."]
}

# Define the Base Instructions (Rules that apply to EVERY style)
base_instructions = [
    "Scrape the blog URL and create a concise, engaging summary (max 2000 characters)",
    "The summary should be conversational and capture the main points. Ensure the summary is suitable for audio narration"
]

if is_interview:
    # Instructions for 2-person dialogue
    final_instructions = [
        "You are writing a podcast script between a Host and a Guest.",
        "The Host asks insightful questions based on the blog.",
        "The Guest (who wrote the blog) answers them.",
        "STRICT FORMAT: You must start every turn with 'HOST: ' or 'GUEST: '.",
        "Do not add any other text (like scene descriptions)."
    ] + prompts[tone_style] # Add the tone flavor
else:
    # Standard monologue instructions
    final_instructions = base_instructions + prompts[tone_style]

# Voice ID Map
voice_map = {
    "Conversational": "Q2ELiWzbuj5F0eFHXK6S", # Aaron Erikson
    "Sarcastic":      "lRGgBdmdfHYNiqPVpbiS", # Jarin - Sarcastic and Raspy
    "Enthusiastic":   "ZF6FPAbjXT4488VcRRnw", # Amelia - Enthusiastic and Expressive
    "Professional":   "rCuVrCHOUMY3OwyJBJym"  # Mia - Clear, Smooth, Professional
}

# Select the Voice ID
selected_voice_id = voice_map[tone_style]

# Blog URL Input
url = st.text_input("Enter Blog URL:", "")

# Generate Button
if st.button("🎙️ Generate Podcast", disabled=not all([api_key, elevenlabs_key, firecrawl_key])):
    if not url.strip():
        st.warning("Please enter a blog URL")
    else:
        with st.spinner("Scraping blog and generating podcast..."):
            try:
                # Define the selected model andSet API keys
                os.environ["FIRECRAWL_API_KEY"] = firecrawl_key
                selected_model = None

                if "OpenAI" in provider:
                    os.environ["OPENAI_API_KEY"] = api_key
                    selected_model = OpenAIChat(id="gpt-4o")
                    
                elif "Google" in provider:
                    os.environ["GOOGLE_API_KEY"] = api_key
                    selected_model = Gemini(id="gemini-2.5-flash-lite")
                    
                elif "Anthropic" in provider:
                    os.environ["ANTHROPIC_API_KEY"] = api_key
                    selected_model = Claude(id="claude-3-5-sonnet-20240620")
                
                # Create agent for scraping and summarization
                agent = Agent(
                    name="Blog Summarizer",
                    model=selected_model,
                    tools=[FirecrawlTools()],
                    instructions=final_instructions,
                )
                
                # Get summary
                response: RunOutput = agent.run(f"Scrape and summarize this blog for a podcast: {url}")
                summary = response.content if hasattr(response, 'content') else str(response)
                
                if summary:
                    # Initialize ElevenLabs client and generate audio
                    client = ElevenLabs(api_key=elevenlabs_key)
                    audio_bytes = b"" # Initialize empty bytes
                    
                    # --- INTERVIEW MODE LOGIC ---
                    if is_interview:
                        st.info("🎙️ Generating Interview Audio... (Processing multiple voices)")
                        
                        # Parse the script: separates "HOST: ..." from "GUEST: ..."
                        lines = re.findall(r"(HOST|GUEST):\s*(.*)", summary)
                        
                        # Define Secondary Voice (Guest)'
                        guest_voice_id = "aGkVQvWUZi16EH8aZJvT" #Steve - Australian Male
                        
                        # Loop through every line in the script
                        progress_bar = st.progress(0)
                        for i, (speaker, text) in enumerate(lines):
                            if not text.strip(): continue
                            
                            # Switch Voice based on Speaker
                            current_voice = selected_voice_id if speaker == "HOST" else guest_voice_id
                            
                            try:
                                # Generate audio for this specific line
                                audio_stream = client.text_to_speech.convert(
                                    text=text,
                                    voice_id=current_voice,
                                    model_id="eleven_multilingual_v2"
                                )
                                # Append this line's audio to the main file
                                audio_bytes += b"".join([chunk for chunk in audio_stream if chunk])
                                
                            except Exception as line_e:
                                print(f"Error on line {i}: {line_e}")
                            
                            # Update progress bar
                            progress_bar.progress((i + 1) / len(lines))
                    else:
                        # Generate audio using text_to_speech.convert
                        audio_generator = client.text_to_speech.convert(
                            text=summary,
                            voice_id=selected_voice_id,
                            model_id="eleven_multilingual_v2"
                        )
                        audio_bytes = b"".join([chunk for chunk in audio_generator if chunk])

                    # Display audio
                    st.success("Podcast generated! 🎧")
                    st.audio(audio_bytes, format="audio/mp3")
                    
                    # Download button
                    st.download_button(
                        "Download Podcast",
                        audio_bytes,
                        "podcast.mp3",
                        "audio/mp3"
                    )
                    
                    # Show summary
                    with st.expander("📄 Podcast Summary"):
                        st.write(summary)
                else:
                    st.error("Failed to generate summary")
                    
            except Exception as e:
                st.error(f"Error: {e}")
