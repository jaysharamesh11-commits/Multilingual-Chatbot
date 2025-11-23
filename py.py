import streamlit as st
import re
from datetime import datetime
import json

# Page configuration
st.set_page_config(
    page_title="Multilingual AI Chatbot",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main {
        background-color: #f8f9fa;
    }
    
    /* Chat message styling */
    .stChatMessage {
        border-radius: 15px;
        padding: 15px;
        margin: 10px 0;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
    }
    
    /* User messages - blue gradient with white text */
    [data-testid="stChatMessageContent"] {
        background-color: white;
        color: #1f2937;
        padding: 15px;
        border-radius: 12px;
        border: 1px solid #e5e7eb;
    }
    
    /* User message container */
    .stChatMessage[data-testid="user-message"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
    }
    
    section[data-testid="stSidebar"] > div {
        background: transparent;
    }
    
    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
        color: white !important;
    }
    
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] h4,
    section[data-testid="stSidebar"] p:not(.stButton p):not(.stDownloadButton p),
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] li {
        color: white !important;
    }
    
    section[data-testid="stSidebar"] .stButton button {
        background-color: white;
        color: #667eea !important;
        border: none;
        font-weight: 600;
        width: 100%;
    }
    
    section[data-testid="stSidebar"] .stButton button:hover {
        background-color: #f0f2f6;
        border: none;
        color: #667eea !important;
    }
    
    section[data-testid="stSidebar"] .stButton button p {
        color: #667eea !important;
    }
    
    section[data-testid="stSidebar"] .stDownloadButton button {
        background-color: white;
        color: #667eea !important;
        border: none;
        font-weight: 600;
    }
    
    section[data-testid="stSidebar"] .stDownloadButton button:hover {
        background-color: #f0f2f6;
        color: #667eea !important;
    }
    
    section[data-testid="stSidebar"] hr {
        border-color: rgba(255, 255, 255, 0.3);
    }
    
    /* Make sure all text is visible */
    .stMarkdown, .stText {
        color: #1f2937;
    }
    
    /* Caption text */
    .stCaptionContainer {
        color: #6b7280 !important;
        font-size: 0.75rem;
    }
    
    /* Metric styling in sidebar */
    section[data-testid="stSidebar"] [data-testid="stMetricValue"] {
        color: white !important;
    }
    
    section[data-testid="stSidebar"] [data-testid="stMetricLabel"] {
        color: rgba(255, 255, 255, 0.9) !important;
    }
    
    section[data-testid="stSidebar"] [data-testid="stMetricDelta"] {
        color: rgba(255, 255, 255, 0.8) !important;
    }
</style>
""", unsafe_allow_html=True)

# Language configurations
LANGUAGES = {
    'en': {
        'name': 'English',
        'flag': '🇬🇧',
        'greeting': 'Hello! How can I help you today?',
        'placeholder': 'Type your message...',
        'send': 'Send',
        'clear': 'Clear Chat',
        'export': 'Export Chat',
        'settings': 'Language Settings'
    },
    'es': {
        'name': 'Español',
        'flag': '🇪🇸',
        'greeting': '¡Hola! ¿Cómo puedo ayudarte hoy?',
        'placeholder': 'Escribe tu mensaje...',
        'send': 'Enviar',
        'clear': 'Limpiar Chat',
        'export': 'Exportar Chat',
        'settings': 'Configuración de Idioma'
    },
    'fr': {
        'name': 'Français',
        'flag': '🇫🇷',
        'greeting': 'Bonjour! Comment puis-je vous aider aujourd\'hui?',
        'placeholder': 'Tapez votre message...',
        'send': 'Envoyer',
        'clear': 'Effacer le Chat',
        'export': 'Exporter le Chat',
        'settings': 'Paramètres de Langue'
    },
    'de': {
        'name': 'Deutsch',
        'flag': '🇩🇪',
        'greeting': 'Hallo! Wie kann ich Ihnen heute helfen?',
        'placeholder': 'Geben Sie Ihre Nachricht ein...',
        'send': 'Senden',
        'clear': 'Chat Löschen',
        'export': 'Chat Exportieren',
        'settings': 'Spracheinstellungen'
    },
    'hi': {
        'name': 'हिन्दी',
        'flag': '🇮🇳',
        'greeting': 'नमस्ते! मैं आज आपकी कैसे मदद कर सकता हूं?',
        'placeholder': 'अपना संदेश टाइप करें...',
        'send': 'भेजें',
        'clear': 'चैट साफ़ करें',
        'export': 'चैट निर्यात करें',
        'settings': 'भाषा सेटिंग्स'
    }
}

# Cultural responses
CULTURAL_RESPONSES = {
    'en': {
        'thanks': ['You\'re welcome!', 'My pleasure!', 'Glad I could help!'],
        'goodbye': ['Goodbye! Have a great day!', 'See you later!', 'Take care!'],
        'greeting': ['Hello!', 'Hi there!', 'Hey! How can I help?'],
        'help': ['I\'m here to assist you with any questions. Try asking me about the time, weather, or just chat!'],
        'time': 'The current time is ',
        'weather': 'I don\'t have real-time weather data, but I can help with other questions!',
        'capabilities': 'I can understand and respond in 5 languages: English, Spanish, French, German, and Hindi. I automatically detect which language you\'re using!',
        'how_are_you': 'I\'m doing great, thank you for asking! How can I assist you today?',
        'name': 'I\'m your multilingual AI assistant! I can communicate in English, Spanish, French, German, and Hindi.',
        'default': 'I understand you\'re talking about "{input}". I\'m a demo chatbot, so my responses are limited. Try asking about time, saying hello, or changing languages!'
    },
    'es': {
        'thanks': ['¡De nada!', '¡Con mucho gusto!', '¡Un placer ayudarte!'],
        'goodbye': ['¡Adiós! ¡Que tengas un excelente día!', '¡Hasta luego!', '¡Cuídate!'],
        'greeting': ['¡Hola!', '¡Hola! ¿Qué tal?', '¡Hey! ¿En qué puedo ayudarte?'],
        'help': ['Estoy aquí para ayudarte con cualquier pregunta. ¡Prueba preguntarme sobre la hora, el clima o simplemente charlemos!'],
        'time': 'La hora actual es ',
        'weather': 'No tengo datos meteorológicos en tiempo real, ¡pero puedo ayudarte con otras preguntas!',
        'capabilities': 'Puedo entender y responder en 5 idiomas: inglés, español, francés, alemán e hindi. ¡Detecto automáticamente qué idioma estás usando!',
        'how_are_you': '¡Estoy muy bien, gracias por preguntar! ¿En qué puedo ayudarte hoy?',
        'name': '¡Soy tu asistente de IA multilingüe! Puedo comunicarme en inglés, español, francés, alemán e hindi.',
        'default': 'Entiendo que hablas sobre "{input}". Soy un chatbot de demostración, así que mis respuestas son limitadas. ¡Prueba preguntar la hora, saludar o cambiar de idioma!'
    },
    'fr': {
        'thanks': ['De rien!', 'Avec plaisir!', 'Je suis ravi de vous aider!'],
        'goodbye': ['Au revoir! Passez une excellente journée!', 'À bientôt!', 'Prenez soin de vous!'],
        'greeting': ['Bonjour!', 'Salut!', 'Bonjour! Comment puis-je vous aider?'],
        'help': ['Je suis là pour vous aider avec toutes vos questions. Essayez de me demander l\'heure, la météo ou discutons simplement!'],
        'time': 'L\'heure actuelle est ',
        'weather': 'Je n\'ai pas de données météo en temps réel, mais je peux vous aider avec d\'autres questions!',
        'capabilities': 'Je peux comprendre et répondre en 5 langues: anglais, espagnol, français, allemand et hindi. Je détecte automatiquement la langue que vous utilisez!',
        'how_are_you': 'Je vais très bien, merci de demander! Comment puis-je vous aider aujourd\'hui?',
        'name': 'Je suis votre assistant IA multilingue! Je peux communiquer en anglais, espagnol, français, allemand et hindi.',
        'default': 'Je comprends que vous parlez de "{input}". Je suis un chatbot de démonstration, donc mes réponses sont limitées. Essayez de demander l\'heure, de saluer ou de changer de langue!'
    },
    'de': {
        'thanks': ['Gern geschehen!', 'Sehr gerne!', 'Es war mir ein Vergnügen!'],
        'goodbye': ['Auf Wiedersehen! Einen schönen Tag noch!', 'Bis später!', 'Mach\'s gut!'],
        'greeting': ['Hallo!', 'Grüß dich!', 'Hey! Wie kann ich helfen?'],
        'help': ['Ich bin hier, um Ihnen bei Ihren Fragen zu helfen. Fragen Sie mich nach der Uhrzeit, dem Wetter oder plaudern Sie einfach!'],
        'time': 'Die aktuelle Zeit ist ',
        'weather': 'Ich habe keine Echtzeit-Wetterdaten, aber ich kann bei anderen Fragen helfen!',
        'capabilities': 'Ich kann 5 Sprachen verstehen und beantworten: Englisch, Spanisch, Französisch, Deutsch und Hindi. Ich erkenne automatisch, welche Sprache Sie verwenden!',
        'how_are_you': 'Mir geht es großartig, danke der Nachfrage! Wie kann ich Ihnen heute helfen?',
        'name': 'Ich bin Ihr mehrsprachiger KI-Assistent! Ich kann auf Englisch, Spanisch, Französisch, Deutsch und Hindi kommunizieren.',
        'default': 'Ich verstehe, dass Sie über "{input}" sprechen. Ich bin ein Demo-Chatbot, daher sind meine Antworten begrenzt. Versuchen Sie, nach der Zeit zu fragen, zu grüßen oder die Sprache zu wechseln!'
    },
    'hi': {
        'thanks': ['स्वागत है!', 'खुशी हुई मदद करके!', 'कोई बात नहीं!'],
        'goodbye': ['अलविदा! आपका दिन शुभ हो!', 'फिर मिलेंगे!', 'ध्यान रखें!'],
        'greeting': ['नमस्ते!', 'नमस्कार!', 'हेलो! मैं कैसे मदद कर सकता हूं?'],
        'help': ['मैं आपके सभी सवालों में मदद के लिए यहां हूं। समय, मौसम के बारे में पूछें या बस बात करें!'],
        'time': 'वर्तमान समय है ',
        'weather': 'मेरे पास रियल-टाइम मौसम डेटा नहीं है, लेकिन मैं अन्य सवालों में मदद कर सकता हूं!',
        'capabilities': 'मैं 5 भाषाओं में समझ और जवाब दे सकता हूं: अंग्रेजी, स्पेनिश, फ्रेंच, जर्मन और हिंदी। मैं स्वचालित रूप से पता लगाता हूं कि आप कौन सी भाषा उपयोग कर रहे हैं!',
        'how_are_you': 'मैं बहुत अच्छा हूं, पूछने के लिए धन्यवाद! मैं आज कैसे मदद कर सकता हूं?',
        'name': 'मैं आपका बहुभाषी AI सहायक हूं! मैं अंग्रेजी, स्पेनिश, फ्रेंच, जर्मन और हिंदी में संवाद कर सकता हूं।',
        'default': 'मैं समझता हूं कि आप "{input}" के बारे में बात कर रहे हैं। मैं एक डेमो चैटबॉट हूं, इसलिए मेरे उत्तर सीमित हैं। समय पूछने, नमस्ते कहने या भाषा बदलने का प्रयास करें!'
    }
}

# Language patterns for detection
LANGUAGE_PATTERNS = {
    'en': r'\b(hello|hi|hey|thanks|thank you|bye|goodbye|help|time|weather|how are you|what can you do)\b',
    'es': r'\b(hola|gracias|adiós|ayuda|hora|tiempo|cómo estás|buenos días|qué puedes hacer)\b',
    'fr': r'\b(bonjour|merci|au revoir|aide|heure|temps|comment allez-vous|salut|que peux-tu faire)\b',
    'de': r'\b(hallo|danke|auf wiedersehen|hilfe|zeit|wetter|wie geht es dir|guten tag|was kannst du)\b',
    'hi': r'\b(नमस्ते|धन्यवाद|अलविदा|मदद|समय|मौसम|कैसे हो|क्या कर सकते हो)\b'
}

CHAR_PATTERNS = {
    'hi': r'[\u0900-\u097F]',
    'es': r'[áéíóúñ¿¡]',
    'fr': r'[àâçéèêëîïôùûü]',
    'de': r'[äöüß]'
}

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'current_lang' not in st.session_state:
    st.session_state.current_lang = 'en'
if 'chat_started' not in st.session_state:
    st.session_state.chat_started = False

def detect_language(text):
    """Detect language from user input"""
    text_lower = text.lower()
    
    # Check keyword patterns
    for lang, pattern in LANGUAGE_PATTERNS.items():
        if re.search(pattern, text_lower, re.IGNORECASE):
            return lang
    
    # Check character patterns
    for lang, pattern in CHAR_PATTERNS.items():
        if re.search(pattern, text, re.IGNORECASE):
            return lang
    
    return st.session_state.current_lang

def get_response(user_input, lang):
    """Generate response based on user input and language"""
    import random
    
    input_lower = user_input.lower()
    responses = CULTURAL_RESPONSES[lang]
    
    # Thanks
    if re.search(r'thank|gracias|merci|danke|धन्यवाद', input_lower, re.IGNORECASE):
        return random.choice(responses['thanks'])
    
    # Goodbye
    if re.search(r'bye|goodbye|adiós|au revoir|auf wiedersehen|अलविदा', input_lower, re.IGNORECASE):
        return random.choice(responses['goodbye'])
    
    # Greeting
    if re.search(r'^(hello|hi|hey|hola|bonjour|hallo|नमस्ते)$', input_lower.strip(), re.IGNORECASE):
        return random.choice(responses['greeting'])
    
    # Help
    if re.search(r'help|ayuda|aide|hilfe|मदद', input_lower, re.IGNORECASE):
        return responses['help'][0]
    
    # Time
    if re.search(r'time|hora|heure|zeit|समय', input_lower, re.IGNORECASE):
        current_time = datetime.now().strftime('%H:%M:%S')
        return responses['time'] + current_time
    
    # Weather
    if re.search(r'weather|tiempo|météo|wetter|मौसम', input_lower, re.IGNORECASE):
        return responses['weather']
    
    # How are you
    if re.search(r'how are you|cómo estás|comment allez-vous|wie geht es dir|कैसे हो', input_lower, re.IGNORECASE):
        return responses['how_are_you']
    
    # Capabilities
    if re.search(r'what can you do|qué puedes hacer|que peux-tu faire|was kannst du|क्या कर सकते हो', input_lower, re.IGNORECASE):
        return responses['capabilities']
    
    # Name
    if re.search(r'name|nombre|nom|name|नाम', input_lower, re.IGNORECASE):
        return responses['name']
    
    # Default
    return responses['default'].format(input=user_input)

def export_chat():
    """Export chat history to text file"""
    chat_text = ""
    for msg in st.session_state.messages:
        timestamp = msg['timestamp'].strftime('%Y-%m-%d %H:%M:%S')
        sender = "You" if msg['role'] == 'user' else "Bot"
        lang_name = LANGUAGES[msg['lang']]['name']
        chat_text += f"[{timestamp}] {sender} ({lang_name}): {msg['content']}\n\n"
    
    return chat_text

# Sidebar
with st.sidebar:
    st.markdown('<h1 style="color: white;">🌐 Language Settings</h1>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Current language display
    current_lang_info = LANGUAGES[st.session_state.current_lang]
    st.markdown(f'<h3 style="color: white;">Current Language</h3>', unsafe_allow_html=True)
    st.markdown(f'<h2 style="color: white;">{current_lang_info["flag"]} {current_lang_info["name"]}</h2>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Language selector
    st.markdown('<h3 style="color: white;">Select Language</h3>', unsafe_allow_html=True)
    cols = st.columns(1)
    for code, lang_info in LANGUAGES.items():
        if st.button(
            f"{lang_info['flag']} {lang_info['name']}", 
            key=f"lang_{code}",
            use_container_width=True,
            type="primary" if code == st.session_state.current_lang else "secondary"
        ):
            st.session_state.current_lang = code
            # Add language switch message
            st.session_state.messages.append({
                'role': 'assistant',
                'content': lang_info['greeting'],
                'lang': code,
                'timestamp': datetime.now()
            })
            st.rerun()
    
    st.markdown("---")
    
    # Chat controls
    st.markdown('<h3 style="color: white;">Chat Controls</h3>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑️ Clear", use_container_width=True, type="secondary"):
            st.session_state.messages = []
            st.session_state.chat_started = False
            st.rerun()
    
    with col2:
        if st.session_state.messages:
            chat_export = export_chat()
            st.download_button(
                label="📥 Export",
                data=chat_export,
                file_name=f"chat_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain",
                use_container_width=True,
                type="secondary"
            )
    
    st.markdown("---")
    
    # Statistics
    if st.session_state.messages:
        st.markdown('<h3 style="color: white;">📊 Chat Statistics</h3>', unsafe_allow_html=True)
        user_msgs = len([m for m in st.session_state.messages if m['role'] == 'user'])
        bot_msgs = len([m for m in st.session_state.messages if m['role'] == 'assistant'])
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Your Messages", user_msgs)
        with col2:
            st.metric("Bot Responses", bot_msgs)
        
        # Language usage
        lang_usage = {}
        for msg in st.session_state.messages:
            lang = msg['lang']
            lang_usage[lang] = lang_usage.get(lang, 0) + 1
        
        st.markdown('<h4 style="color: white;">Languages Used</h4>', unsafe_allow_html=True)
        for lang, count in lang_usage.items():
            st.markdown(f'<p style="color: white;"><strong>{LANGUAGES[lang]["flag"]} {LANGUAGES[lang]["name"]}:</strong> {count}</p>', unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown('<h3 style="color: white;">ℹ️ Features</h3>', unsafe_allow_html=True)
    st.markdown("""
    <ul style="color: white;">
        <li>✅ Auto language detection</li>
        <li>✅ 5 languages support</li>
        <li>✅ Cultural responses</li>
        <li>✅ Chat export</li>
        <li>✅ Real-time translation</li>
    </ul>
    """, unsafe_allow_html=True)

# Main chat interface
st.title("🌐 Multilingual AI Chatbot")
st.markdown(f"**Current Language:** {LANGUAGES[st.session_state.current_lang]['flag']} {LANGUAGES[st.session_state.current_lang]['name']}")
st.markdown("---")

# Initialize chat with greeting
if not st.session_state.chat_started:
    st.session_state.messages.append({
        'role': 'assistant',
        'content': LANGUAGES[st.session_state.current_lang]['greeting'],
        'lang': st.session_state.current_lang,
        'timestamp': datetime.now()
    })
    st.session_state.chat_started = True

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"], avatar="🤖" if message["role"] == "assistant" else "👤"):
        st.markdown(f"**{message['content']}**")
        st.caption(f"{LANGUAGES[message['lang']]['flag']} {LANGUAGES[message['lang']]['name']} • {message['timestamp'].strftime('%H:%M:%S')}")

# Chat input
if prompt := st.chat_input(LANGUAGES[st.session_state.current_lang]['placeholder']):
    # Detect language
    detected_lang = detect_language(prompt)
    
    # Update current language if different
    if detected_lang != st.session_state.current_lang:
        st.session_state.current_lang = detected_lang
    
    # Add user message
    st.session_state.messages.append({
        'role': 'user',
        'content': prompt,
        'lang': detected_lang,
        'timestamp': datetime.now()
    })
    
    # Display user message
    with st.chat_message("user", avatar="👤"):
        st.markdown(f"**{prompt}**")
        st.caption(f"{LANGUAGES[detected_lang]['flag']} {LANGUAGES[detected_lang]['name']} • {datetime.now().strftime('%H:%M:%S')}")
    
    # Generate and display bot response
    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("Typing..."):
            import time
            time.sleep(0.5)  # Simulate typing delay
            
            response = get_response(prompt, detected_lang)
            st.markdown(f"**{response}**")
            st.caption(f"{LANGUAGES[detected_lang]['flag']} {LANGUAGES[detected_lang]['name']} • {datetime.now().strftime('%H:%M:%S')}")
            
            # Add bot message
            st.session_state.messages.append({
                'role': 'assistant',
                'content': response,
                'lang': detected_lang,
                'timestamp': datetime.now()
            })

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 20px;'>
    <p>🚀 Powered by Streamlit | 🌐 Supports: English, Spanish, French, German, Hindi</p>
    <p>Ready for deployment • No backend required • Works on Streamlit Cloud</p>
</div>
""", unsafe_allow_html=True)