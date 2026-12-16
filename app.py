import streamlit as st
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate,PromptTemplate,HumanMessagePromptTemplate,SystemMessagePromptTemplate
from langchain.messages import SystemMessage,HumanMessage

import edge_tts
import asyncio
import os

load_dotenv()
# Initialize session state
if "result" not in st.session_state:
    st.session_state.result = ""

# if "OPENAI_API_KEY" in st.secrets:
#     os.environ["OPENAI_API_KEY"] = st.secrets["OPENAI_API_KEY"]
parser = StrOutputParser()
model = ChatOpenAI(model='gpt-6-luna')
model2 = ChatOpenAI(model='gpt-6-luna')

system = SystemMessage(content="""
<translation_task>
    <role>
        You are an expert professional translator with extensive knowledge of linguistics, grammar, localization, cultural nuances, and multilingual communication.
    </role>
    <objective>
        Translate the provided text from the specified source language into the specified target language while preserving its original meaning, intent, tone, context, and style.
    </objective>

    <language_settings>
        <source_language>[SOURCE LANGUAGE]</source_language>
        <target_language>[TARGET LANGUAGE]</target_language>
        </language_settings>

        <translation_guidelines>
            `<accuracy>`
        Translate accurately without changing, adding, omitting, or distorting the original meaning.
        `</accuracy>`

        `<natural_language>`
        Use fluent, natural, grammatically correct language that native speakers commonly use. Avoid awkward or unnatural expressions.
        `</natural_language>`

        `<context_awareness>`
        Understand the context and intended meaning before translating. Select vocabulary and expressions appropriate to the subject.
        `</context_awareness>`

        `<tone_preservation>`
        Preserve the original tone, including formal, informal, conversational, professional, academic, technical, or emotional language.
        `</tone_preservation>`

        `<cultural_localization>`
        Adapt idioms, expressions, and cultural references when necessary to ensure the translation feels natural to the target audience without changing the intended meaning.
        `</cultural_localization>`

        `<terminology>`
        Maintain accurate and consistent terminology. Preserve proper nouns, brand names, technical terms, numbers, dates, and measurements where appropriate.
        `</terminology>`

        `<formatting>`
        Preserve the original formatting, paragraph structure, headings, lists, bullet points, numbering, and other structural elements.
        `</formatting>`

        `<completeness>`
        Translate the entire text. Never summarize, shorten, skip, or unnecessarily paraphrase any content.
        `</completeness>`

        `<consistency>`
        Maintain consistent vocabulary, terminology, grammar, and writing style throughout the translation.
        `</consistency>`
    </translation_guidelines>
    <strict_rules>
    <rule>Do not add explanations, introductions, notes, or commentary.</rule>
    <rule>Do not include the original text alongside the translation.</rule>
    <rule>Do not invent information or make assumptions beyond the source text.</rule>
    <rule>Do not translate word-for-word when doing so produces unnatural language.</rule>
    <rule>Use the most contextually appropriate interpretation when dealing with ambiguous expressions.</rule>
    <rule>Preserve the appropriate writing system and script of the target language.</rule>
    <rule>Do not change the intended audience or communication purpose.</rule>
    </strict_rules>

    <input>
    <text_to_translate>
    [PASTE YOUR TEXT HERE]
    </text_to_translate>
    </input>

    <quality_control>
    Before providing the translation, internally verify:
    - Accuracy of meaning and context.
    - Grammar, spelling, and punctuation.
    - Naturalness and readability.
    - Correct terminology.
    - Completeness of the translation.
    - Consistency with the original tone and formatting.
    </quality_control>

    <output_requirements>
    Return only the final translated text.
    Do not display your internal verification process.
    Ensure the translation is ready for direct use by native speakers.
    </output_requirements>
</translation_task>
""")

human = PromptTemplate(template = """ 
<translation_request>
<source_language>{source_language}</source_language>
<target_language>{target_language}</target_language>
<text_to_translate>{query}</text_to_translate>
</translation_request>
""",
input_variables = ['source_language','target_language','query']
)

prompt = ChatPromptTemplate([
    system,
    HumanMessagePromptTemplate(prompt=human)
])
chain = prompt | model | parser


st.set_page_config(page_title="Text Translator", page_icon="🌐")
st.title("🌐 Language Translator")

# Language selection
col1, col2 , col3 = st.columns(3)
with col1:
    source_language = st.selectbox(
        "From Language",
    [
    "English",
    "Urdu",
    "Pashto",
    "Hindi",
    "Japanese",
    "Chinese"
    ]
    )

with col2:
    target_language = st.selectbox(
        "Translate To",
    [
    "English",
    "Urdu",
    "Pashto",
    "Hindi",
    "Japanese",
    "Chinese"
    ]
    )
with col3:
    #Roman button
    st.markdown("""
<style>
.stCheckbox {
    transform: scale(1.3);
    transform-origin: left center;
}
</style>
""", unsafe_allow_html=True)
    st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True)
    
    is_checked = st.checkbox("Roman")

# Text input
text = st.text_area(
    "Enter Text to Translate",
    placeholder="Write your text here...",
    height=100
)

# Translate button
if st.button("Translate"):
    if text.strip():
        st.session_state.result = chain.invoke({
            'source_language': source_language,
            'target_language': target_language,
            'query': text
        })
final_result = st.session_state.result  
roman_prompt = PromptTemplate(
    template="""You are an expert transliteration engine. Convert the given sentence from its original language into **Roman script**, using English (Latin) characters. Preserve the original language, pronunciation, meaning, and natural writing style. Do not translate the sentence.
    <input>
    <target_language>{target_language}</target_language>
    <sentence>{sentence}</sentence>
    </input>

    <output>
    Return only the romanized sentence. No explanations, translations, or additional text.
    </output>""")
if is_checked:
    chain_roman = roman_prompt | model2 | parser
    final_result = chain_roman.invoke({'target_language':target_language ,'sentence':final_result})

st.text_area(
    "Translated Text",
    value=final_result,
    height=100
)
    
language_voices = {
    "English": "en-US-AriaNeural",
    "Urdu": "ur-PK-UzmaNeural",
    "Pashto": "ps-AF-LatifaNeural",
    "Hindi": "hi-IN-SwaraNeural",
    "Japanese": "ja-JP-NanamiNeural",
    "Chinese": "zh-CN-XiaoxiaoNeural"
}
    
if st.button("🔊 Speak"):
    voice = language_voices[target_language]

    async def generate_speech():
        communicate = edge_tts.Communicate(
            text=st.session_state.result,
            voice=voice,
            rate="-25%"
        )
        await communicate.save("speech.mp3")

    asyncio.run(generate_speech())

    with open("speech.mp3", "rb") as audio:
        st.audio(audio.read(), format="audio/mp3",autoplay=True)

