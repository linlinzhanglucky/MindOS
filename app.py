import os
import base64
import json
import requests
import urllib.parse
import random
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
import google.generativeai as genai
from elevenlabs.client import ElevenLabs
from elevenlabs import VoiceSettings
import replicate

# Try importing OpenAI (may not be installed)
try:
    from openai import OpenAI
except ImportError:
    OpenAI = None
    print("OpenAI not installed. Image generation will use fallback.")

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Configuration
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
REPLICATE_API_TOKEN = os.getenv("REPLICATE_API_TOKEN")
POLLINATIONS_API_KEY = os.getenv("POLLINATIONS_API_KEY")
SUNO_API_KEY = os.getenv("SUNO_API_KEY")

# Initialize Gemini
model = None
if GOOGLE_API_KEY:
    try:
        genai.configure(api_key=GOOGLE_API_KEY)
        # switching to 'gemini-flash-latest' which aliases to the current stable Flash model (likely 1.5)
        # and usually has better free tier availability than the 2.0 preview.
        model = genai.GenerativeModel('gemini-flash-latest')
    except Exception as e:
        print(f"Error initializing Gemini: {e}")
        try:
            print("Available models:")
            for m in genai.list_models():
                if 'generateContent' in m.supported_generation_methods:
                    print(m.name)
        except Exception as list_e:
            print(f"Could not list models: {list_e}")

# Initialize ElevenLabs
eleven_client = None
if ELEVENLABS_API_KEY:
    try:
        eleven_client = ElevenLabs(api_key=ELEVENLABS_API_KEY)
    except Exception as e:
        print(f"Error initializing ElevenLabs: {e}")

@app.route('/')
def index():
    return render_template('index.html')

@app.errorhandler(Exception)
def handle_exception(e):
    """Global error handler to ensure JSON response for all API errors."""
    app.logger.error(f"Unhandled exception: {e}", exc_info=True)
    # If the request wants JSON, return JSON
    if request.path.startswith('/api/'):
        return jsonify({"error": str(e) or "Internal Server Error"}), 500
    # Otherwise propagate (e.g. for HTML templates)
    return e

@app.route('/api/neuro-potion', methods=['POST'])
def neuro_potion():
    if not model:
        return jsonify({"error": "AI not configured"}), 500
    
    data = request.json
    potion_type = data.get('type') or "Dopamine"
    language = data.get('language', 'en')
    
    try:
        lang_instruction = "Output the response in Chinese (Simplified)." if language == 'zh' else ""
        
        prompt = (
            f"The user needs a boost of '{potion_type}'. "
            "You are a 'Neuro-Pharmacologist'. "
            "1. Explain simply what this neurotransmitter does (1 sentence). "
            "2. Give a 'Neuro-Hack': A specific, physical micro-action to boost it RIGHT NOW (e.g., 'Cold splash on face', 'High-five yourself'). "
            f"{lang_instruction} "
            "Output in Markdown. Keep it punchy and energetic."
        )
        response = model.generate_content(prompt)
        return jsonify({"message": response.text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/neuro-library', methods=['POST'])
def neuro_library():
    if not model:
        return jsonify({"error": "AI not configured"}), 500
        
    data = request.json
    topic = data.get('topic') or "random"
    language = data.get('language', 'en')
    
    try:
        lang_instruction = "Output the response in Chinese (Simplified)." if language == 'zh' else ""
        
        prompt = (
            f"Explain a fascinating, lesser-known neuroscience concept related to '{topic}' (or random if topic is random). "
            "Explain it simply but scientifically. Focus on how it applies to personal growth or mental health. "
            f"{lang_instruction} "
            "Output in Markdown."
        )
        response = model.generate_content(prompt)
        return jsonify({"fact": response.text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/user-stats', methods=['GET'])
def user_stats():
    """Get user statistics from local storage (frontend will send data)"""
    # This endpoint can be used to store stats if needed
    # For now, stats are stored in localStorage on frontend
    return jsonify({"message": "Stats endpoint ready"})

@app.route('/api/export-report', methods=['POST'])
def export_report():
    """Generate a PDF report of user's journey"""
    data = request.json
    goals = data.get('goals', [])
    achievements = data.get('achievements', [])
    stats = data.get('stats', {})
    
    # For now, return JSON that frontend can format
    # In production, use libraries like reportlab or weasyprint
    report = {
        "title": "NeuroManifest Growth Report",
        "goals_completed": len([g for g in goals if g.get('completed')]),
        "total_goals": len(goals),
        "achievements": achievements,
        "stats": stats,
        "message": "Report generation - use frontend to create PDF"
    }
    return jsonify(report)

@app.route('/api/achievements', methods=['POST'])
def check_achievements():
    """Check and award achievements based on user activity"""
    data = request.json
    goals_count = data.get('goals_count', 0)
    chat_sessions = data.get('chat_sessions', 0)
    energy_used = data.get('energy_used', 0)
    knowledge_read = data.get('knowledge_read', 0)
    
    achievements = []
    
    # Define achievement criteria
    if goals_count >= 1:
        achievements.append({"id": "first_goal", "name": "First Step", "icon": "🎯"})
    if goals_count >= 5:
        achievements.append({"id": "goal_master", "name": "Goal Master", "icon": "⭐"})
    if chat_sessions >= 10:
        achievements.append({"id": "conversationalist", "name": "Conversationalist", "icon": "💬"})
    if energy_used >= 20:
        achievements.append({"id": "energy_expert", "name": "Energy Expert", "icon": "⚡"})
    if knowledge_read >= 10:
        achievements.append({"id": "knowledge_seeker", "name": "Knowledge Seeker", "icon": "📚"})
    if goals_count >= 10 and chat_sessions >= 20:
        achievements.append({"id": "neuro_champion", "name": "Neuro Champion", "icon": "🏆"})
    
    return jsonify({"achievements": achievements})

@app.route('/api/multi-agent', methods=['POST'])
def multi_agent():
    """Multi-Agent System: Different AI agents for different tasks"""
    if not model:
        return jsonify({"error": "AI not configured"}), 500
    
    data = request.json
    task_type = data.get('task_type', 'general')
    user_input = data.get('input', '')
    language = data.get('language', 'en')
    
    # Define different agents with specialized roles
    agents = {
        'goal_coach': {
            'name': 'Goal Coach Agent',
            'persona': 'You are a specialized goal-setting coach. Focus on breaking down goals into actionable micro-steps using RAS principles.',
            'expertise': 'Goal setting, RAS activation, micro-step planning'
        },
        'anxiety_therapist': {
            'name': 'Anxiety Therapist Agent',
            'persona': 'You are a CBT-trained therapist specializing in anxiety management. Use cognitive reframing techniques.',
            'expertise': 'Anxiety management, CBT, cognitive reframing'
        },
        'motivation_coach': {
            'name': 'Motivation Coach Agent',
            'persona': 'You are an energetic motivation coach. Provide short, punchy, dopamine-triggering affirmations.',
            'expertise': 'Motivation, dopamine triggers, positive psychology'
        },
        'knowledge_teacher': {
            'name': 'Neuroscience Teacher Agent',
            'persona': 'You are a neuroscience educator. Explain complex concepts simply with real-world applications.',
            'expertise': 'Neuroscience education, brain science, learning'
        },
        'general': {
            'name': 'General Neuro-Coach',
            'persona': 'You are a versatile neuro-coach helping with various mental wellness topics.',
            'expertise': 'General mental wellness'
        }
    }
    
    # Select agent based on task
    agent = agents.get(task_type, agents['general'])
    
    lang_instruction = "Output the response in Chinese (Simplified)." if language == 'zh' else ""
    
    prompt = f"""
    {agent['persona']}
    
    Your expertise: {agent['expertise']}
    
    User input: {user_input}
    
    {lang_instruction}
    
    Provide a helpful, personalized response.
    """
    
    try:
        response = model.generate_content(prompt)
        return jsonify({
            "response": response.text,
            "agent": agent['name'],
            "agent_type": task_type
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/multi-model', methods=['POST'])
def multi_model():
    """Multi-Model System: Use different AI models for different tasks"""
    if not model:
        return jsonify({"error": "AI not configured"}), 500
    
    data = request.json
    task_type = data.get('task_type', 'text')
    user_input = data.get('input', '')
    language = data.get('language', 'en')
    
    lang_instruction = "Output the response in Chinese (Simplified)." if language == 'zh' else ""
    
    # Different models for different tasks
    model_strategies = {
        'text_generation': {
            'model': 'gemini-flash-latest',
            'description': 'Fast text generation for conversations'
        },
        'analysis': {
            'model': 'gemini-flash-latest',
            'description': 'Deep analysis and reasoning'
        },
        'creative': {
            'model': 'gemini-flash-latest',
            'description': 'Creative content generation'
        }
    }
    
    strategy = model_strategies.get(task_type, model_strategies['text_generation'])
    
    # For now, we use the same model but with different prompts
    # In production, you could switch between different model instances
    prompts = {
        'text_generation': f"Generate a helpful response to: {user_input}. {lang_instruction}",
        'analysis': f"Analyze the following deeply and provide insights: {user_input}. {lang_instruction}",
        'creative': f"Create creative, engaging content about: {user_input}. {lang_instruction}"
    }
    
    prompt = prompts.get(task_type, prompts['text_generation'])
    
    try:
        response = model.generate_content(prompt)
        return jsonify({
            "response": response.text,
            "model_used": strategy['model'],
            "model_description": strategy['description'],
            "task_type": task_type
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/mindfulness', methods=['POST'])
def mindfulness():
    """Mindfulness meditation guide based on neuroscience"""
    if not model:
        return jsonify({"error": "AI not configured"}), 500
    
    data = request.json
    duration = data.get('duration', 5)  # minutes
    focus_area = data.get('focus_area', 'breathing')
    language = data.get('language', 'en')
    
    lang_instruction = "Output the response in Chinese (Simplified)." if language == 'zh' else ""
    
    # Based on neuroscience: Mindfulness activates prefrontal cortex, reduces amygdala activity
    prompt = f"""
    You are a neuroscience-based mindfulness guide. Create a {duration}-minute guided meditation session.
    
    Focus area: {focus_area}
    
    Include:
    1. Brief neuroscience explanation (how mindfulness affects the brain - prefrontal cortex activation, amygdala regulation)
    2. Step-by-step guided meditation instructions
    3. Attention anchoring techniques
    4. Body scan or breathing exercises
    5. Closing reflection
    
    {lang_instruction}
    
    Format in Markdown with clear sections.
    """
    
    try:
        response = model.generate_content(prompt)
        return jsonify({
            "guide": response.text,
            "duration": duration,
            "focus_area": focus_area
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/thought-visualization', methods=['POST'])
def thought_visualization():
    """Visualize thought processes using mathematical/logical frameworks"""
    if not model:
        return jsonify({"error": "AI not configured"}), 500
    
    data = request.json
    problem = data.get('problem', '')
    visualization_type = data.get('type', 'flowchart')  # flowchart, decision_tree, process_map
    language = data.get('language', 'en')
    
    lang_instruction = "Output the response in Chinese (Simplified)." if language == 'zh' else ""
    
    prompt = f"""
    Analyze this problem and create a {visualization_type} to visualize the thought process:
    
    Problem: {problem}
    
    Create a structured visualization that shows:
    1. Problem breakdown into components
    2. Decision points and options
    3. Logical flow or process steps
    4. Potential outcomes
    
    Use a clear, mathematical/logical framework. Output in a format that can be visualized (describe the structure clearly).
    
    {lang_instruction}
    """
    
    try:
        response = model.generate_content(prompt)
        return jsonify({
            "visualization": response.text,
            "type": visualization_type,
            "structure": "flowchart"  # Can be parsed to create visual diagram
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/habit-design', methods=['POST'])
def habit_design():
    """Design habits using behavior change science (BJ Fogg's model, Atomic Habits principles)"""
    if not model:
        return jsonify({"error": "AI not configured"}), 500
    
    data = request.json
    desired_habit = data.get('habit', '')
    current_behavior = data.get('current_behavior', '')
    language = data.get('language', 'en')
    
    lang_instruction = "Output the response in Chinese (Simplified)." if language == 'zh' else ""
    
    # Based on: BJ Fogg's Behavior Model (B = MAT: Motivation + Ability + Trigger)
    # and James Clear's Atomic Habits (Cue, Craving, Response, Reward)
    prompt = f"""
    Design a habit formation plan using behavior change science.
    
    Desired habit: {desired_habit}
    Current behavior: {current_behavior}
    
    Apply these frameworks:
    1. BJ Fogg's Behavior Model (B = MAT):
       - Motivation: How to increase motivation
       - Ability: How to make it easier
       - Trigger: What will prompt the behavior
    
    2. Atomic Habits (Cue-Craving-Response-Reward loop):
       - Cue: Make it obvious
       - Craving: Make it attractive
       - Response: Make it easy
       - Reward: Make it satisfying
    
    3. Neuroscience: How to create new neural pathways through repetition
    
    Create a 7-day action plan with:
    - Daily micro-actions (2 minutes max)
    - Environmental design changes
    - Habit stacking suggestions
    - Reward mechanisms
    
    {lang_instruction}
    
    Format in Markdown.
    """
    
    try:
        response = model.generate_content(prompt)
        return jsonify({
            "plan": response.text,
            "habit": desired_habit
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/action-hypothesis', methods=['POST'])
def action_hypothesis():
    """Create action hypothesis and feedback loop for behavior change"""
    if not model:
        return jsonify({"error": "AI not configured"}), 500
    
    data = request.json
    goal = data.get('goal', '')
    current_situation = data.get('current_situation', '')
    language = data.get('language', 'en')
    
    lang_instruction = "Output the response in Chinese (Simplified)." if language == 'zh' else ""
    
    # Based on: Action Hypothesis + Feedback Loop (from behavior change science)
    prompt = f"""
    Create an action hypothesis and feedback loop for behavior change.
    
    Goal: {goal}
    Current situation: {current_situation}
    
    Design:
    1. ACTION HYPOTHESIS:
       - "If I do [specific action], then [expected outcome] will happen"
       - Make it testable and measurable
    
    2. ACTION FLOW:
       - Step 1: [Specific action]
       - Step 2: [Next action]
       - Step 3: [Final action]
       - Each step should be concrete and actionable
    
    3. FEEDBACK LOOP:
       - How to measure progress (metrics)
       - When to check feedback (timing)
       - How to adjust based on feedback (iteration)
       - What success looks like (criteria)
    
    4. NEUROSCIENCE CONNECTION:
       - How this action creates new neural pathways
       - What brain regions are activated
       - How repetition strengthens the pathway
    
    {lang_instruction}
    
    Format in Markdown with clear sections.
    """
    
    try:
        response = model.generate_content(prompt)
        return jsonify({
            "hypothesis": response.text,
            "goal": goal
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/habit-track', methods=['POST'])
def habit_track():
    """Track habit completion (stores in frontend, this is just for validation)"""
    data = request.json
    habit_id = data.get('habit_id')
    completed = data.get('completed', True)
    date = data.get('date', '')
    
    # In production, this would store in database
    # For now, frontend uses localStorage
    return jsonify({
        "success": True,
        "message": "Habit tracked",
        "habit_id": habit_id,
        "completed": completed,
        "date": date
    })

@app.route('/api/behavior-analysis', methods=['POST'])
def behavior_analysis():
    """Analyze behavior patterns using psychology and neuroscience"""
    if not model:
        return jsonify({"error": "AI not configured"}), 500
    
    data = request.json
    behavior_pattern = data.get('pattern', '')
    context = data.get('context', '')
    language = data.get('language', 'en')
    
    lang_instruction = "Output the response in Chinese (Simplified)." if language == 'zh' else ""
    
    prompt = f"""
    Analyze this behavior pattern using psychology and neuroscience:
    
    Behavior: {behavior_pattern}
    Context: {context}
    
    Provide analysis covering:
    1. PSYCHOLOGICAL PERSPECTIVE:
       - What psychological principles explain this behavior?
       - What cognitive biases or patterns are involved?
       - What emotional drivers are present?
    
    2. NEUROSCIENCE PERSPECTIVE:
       - Which brain regions are involved?
       - What neurotransmitters are active?
       - What neural pathways are being used?
    
    3. BEHAVIOR CHANGE INSIGHTS:
       - Why is this pattern happening?
       - What triggers maintain it?
       - How can it be modified using behavior change science?
    
    4. ACTIONABLE RECOMMENDATIONS:
       - Specific steps to change the pattern
       - Environmental modifications
       - Cognitive reframing techniques
    
    {lang_instruction}
    
    Format in Markdown.
    """
    
    try:
        response = model.generate_content(prompt)
        return jsonify({
            "analysis": response.text
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/generate-video', methods=['POST'])
def generate_video():
    """Generate video from text or image using AI"""
    data = request.json
    prompt = data.get('prompt', '')
    image_url = data.get('image_url', '')
    
    if not REPLICATE_API_TOKEN:
        return jsonify({"error": "Replicate API not configured"}), 500
    
    try:
        import replicate
        
        if image_url:
            # Image-to-Video using Stable Video Diffusion
            output = replicate.run(
                "stability-ai/stable-video-diffusion:3f0457e4619daac51203dedb472816fd2668f6742f26cefe988297806655b8a3",
                input={
                    "image": image_url,
                    "motion_bucket_id": 127,
                    "cond_aug": 0.02
                }
            )
        else:
            # Text-to-Video (if available)
            return jsonify({"error": "Please provide an image URL for video generation"}), 400
        
        video_url = output if isinstance(output, str) else output[0] if isinstance(output, list) else str(output)
        return jsonify({"video_url": video_url})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/cognitive-training', methods=['POST'])
def cognitive_training():
    """Cognitive training exercises for attention, memory, reaction, logic"""
    if not model:
        return jsonify({"error": "AI not configured"}), 500
    
    data = request.json
    training_type = data.get('type', 'attention')  # attention, memory, reaction, logic
    difficulty = data.get('difficulty', 'beginner')
    language = data.get('language', 'en')
    
    lang_instruction = "Output the response in Chinese (Simplified)." if language == 'zh' else ""
    
    training_prompts = {
        'attention': f"""
        Create a focused attention training exercise for {difficulty} level.
        
        Include:
        1. Neuroscience: How attention works (prefrontal cortex, attention networks)
        2. Exercise description: A specific attention training task
        3. Instructions: Step-by-step guide
        4. Duration: Recommended practice time
        5. Progress tracking: How to measure improvement
        
        {lang_instruction}
        Format in Markdown.
        """,
        'memory': f"""
        Create a memory training exercise for {difficulty} level.
        
        Include:
        1. Neuroscience: How memory works (hippocampus, working memory, long-term memory)
        2. Exercise: A specific memory training task (e.g., memory palace, chunking)
        3. Instructions: Detailed steps
        4. Practice schedule: Daily/weekly recommendations
        5. Progress metrics: How to track memory improvement
        
        {lang_instruction}
        Format in Markdown.
        """,
        'reaction': f"""
        Create a reaction time training exercise for {difficulty} level.
        
        Include:
        1. Neuroscience: Reaction time and brain processing speed
        2. Exercise: A reaction time training task
        3. Instructions: How to practice
        4. Measurement: How to track reaction time
        5. Improvement tips: Ways to enhance reaction speed
        
        {lang_instruction}
        Format in Markdown.
        """,
        'logic': f"""
        Create a logical thinking training exercise for {difficulty} level.
        
        Include:
        1. Neuroscience: Logical reasoning and brain regions involved
        2. Exercise: A logic puzzle or reasoning task
        3. Instructions: How to approach it
        4. Problem-solving framework: Step-by-step method
        5. Practice recommendations: How to improve logical thinking
        
        {lang_instruction}
        Format in Markdown.
        """
    }
    
    prompt = training_prompts.get(training_type, training_prompts['attention'])
    
    try:
        response = model.generate_content(prompt)
        return jsonify({
            "exercise": response.text,
            "type": training_type,
            "difficulty": difficulty
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/health-tracker', methods=['POST'])
def health_tracker():
    """Generate health insights for sleep, exercise, diet, mental health"""
    if not model:
        return jsonify({"error": "AI not configured"}), 500
    
    data = request.json
    category = data.get('category', 'sleep')  # sleep, exercise, diet, mental
    user_data = data.get('data', {})
    language = data.get('language', 'en')
    
    lang_instruction = "Output the response in Chinese (Simplified)." if language == 'zh' else ""
    
    category_prompts = {
        'sleep': f"""
        Analyze sleep data and provide neuroscience-based recommendations.
        
        User data: {user_data}
        
        Include:
        1. Sleep quality analysis
        2. Neuroscience: How sleep affects brain (memory consolidation, neural cleanup)
        3. Recommendations: Evidence-based sleep improvement strategies
        4. Circadian rhythm optimization
        5. Sleep hygiene tips
        
        {lang_instruction}
        Format in Markdown.
        """,
        'exercise': f"""
        Analyze exercise data and provide neuroscience-based recommendations.
        
        User data: {user_data}
        
        Include:
        1. Exercise pattern analysis
        2. Neuroscience: How exercise affects brain (BDNF, neurogenesis, cognitive function)
        3. Recommendations: Optimal exercise for brain health
        4. Exercise-brain connection explanation
        5. Motivation strategies
        
        {lang_instruction}
        Format in Markdown.
        """,
        'diet': f"""
        Analyze diet data and provide neuroscience-based recommendations.
        
        User data: {user_data}
        
        Include:
        1. Diet pattern analysis
        2. Neuroscience: How nutrition affects brain (neurotransmitters, brain energy)
        3. Recommendations: Brain-healthy foods
        4. Meal timing for cognitive performance
        5. Nutritional neuroscience insights
        
        {lang_instruction}
        Format in Markdown.
        """,
        'mental': f"""
        Analyze mental health data and provide comprehensive insights.
        
        User data: {user_data}
        
        Include:
        1. Mental health pattern analysis
        2. Neuroscience: Brain health indicators
        3. Recommendations: Evidence-based mental wellness strategies
        4. Stress management techniques
        5. Cognitive resilience building
        
        {lang_instruction}
        Format in Markdown.
        """
    }
    
    prompt = category_prompts.get(category, category_prompts['sleep'])
    
    try:
        response = model.generate_content(prompt)
        return jsonify({
            "insights": response.text,
            "category": category
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/skill-learning', methods=['POST'])
def skill_learning():
    """Create personalized learning plan for new skills (language, instrument, etc.)"""
    if not model:
        return jsonify({"error": "AI not configured"}), 500
    
    data = request.json
    skill_type = data.get('skill_type', 'language')  # language, instrument, other
    skill_name = data.get('skill_name', '')
    current_level = data.get('current_level', 'beginner')
    time_available = data.get('time_available', '30 minutes daily')
    language = data.get('language', 'en')
    
    lang_instruction = "Output the response in Chinese (Simplified)." if language == 'zh' else ""
    
    prompt = f"""
    Create a personalized learning plan for: {skill_name} ({skill_type})
    
    Current level: {current_level}
    Time available: {time_available}
    
    Apply neuroscience of learning principles:
    1. NEUROPLASTICITY: How the brain learns new skills
    2. SPACED REPETITION: Optimal practice schedule
    3. DELIBERATE PRACTICE: Focused, goal-oriented practice
    4. CHUNKING: Breaking down complex skills
    5. INTERLEAVING: Mixing different practice types
    
    Create a 30-day learning plan with:
    - Daily micro-lessons (15-30 minutes)
    - Progressive difficulty
    - Practice exercises
    - Progress checkpoints
    - Neuro-science explanations of learning
    
    {lang_instruction}
    Format in Markdown.
    """
    
    try:
        response = model.generate_content(prompt)
        return jsonify({
            "learning_plan": response.text,
            "skill": skill_name,
            "type": skill_type
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/goal', methods=['POST'])
def goal():
    if not model:
        return jsonify({"error": "Gemini API key not configured"}), 500
    
    # Handle both JSON and FormData (for image uploads)
    if request.is_json:
        data = request.json
        user_goal = data.get('goal')
        language = data.get('language', 'en')
    else:
        # FormData from multipart/form-data
        user_goal = request.form.get('goal')
        language = request.form.get('language', 'en')
        # Handle optional photo upload
        photo = request.files.get('photo')
        if photo:
            # TODO: Process uploaded photo if needed (e.g., image-to-image transformation)
            pass
    
    if not user_goal:
        return jsonify({"error": "No goal provided"}), 400

    try:
        # Prompt adaptation based on language
        if language == 'zh':
            prompt = (
                f"You are a Neuro-Coach. The user's goal is: '{user_goal}'. "
                "1. Explain specifically how the Reticular Activating System (RAS) will filter the user's reality to help them notice opportunities. "
                "2. Break the goal into 3 extremely small, dopamine-rewarding micro-steps (tasks taking < 15 mins). "
                "3. Include a fascinating '🧠 Neuro-Fact'. "
                "Output the response in Chinese (Simplified) Markdown format."
            )
        else:
            prompt = (
                f"You are a Neuro-Coach. The user's goal is: '{user_goal}'. "
                "1. Explain specifically how the Reticular Activating System (RAS) will filter the user's reality to help them notice opportunities. "
                "2. Break the goal into 3 extremely small, dopamine-rewarding micro-steps (tasks taking < 15 mins). "
                "3. Include a fascinating '🧠 Neuro-Fact'. "
                "Output the response in Markdown format."
            )
        
        response = model.generate_content(prompt)
        
        # Step 2: Image Prompt Generation (Visualization)
        # We ask Gemini to create a short, artistic image prompt for the goal
        image_prompt_query = (
            f"Create a vivid, artistic, futuristic image prompt (max 15 words) to visualize the goal: '{user_goal}'. "
            "Style: Synthwave, Cyberpunk, Dreamy, Purple and Blue Neon. "
            "Output ONLY the prompt text, no prefixes."
        )
        image_prompt_resp = model.generate_content(image_prompt_query)
        image_prompt = image_prompt_resp.text.strip().replace('"', '').replace("Prompt:", "").strip()
        
        image_url = ""

        # Option A: OpenAI DALL-E 3 (If Key Exists and installed)
        if OPENAI_API_KEY and OpenAI:
            try:
                client = OpenAI(api_key=OPENAI_API_KEY)
                dalle_response = client.images.generate(
                    model="dall-e-3",
                    prompt=f"Futuristic abstract visualization of: {image_prompt}. Synthwave style, high quality, 4k.",
                    size="1024x1024",
                    quality="standard",
                    n=1,
                )
                image_url = dalle_response.data[0].url
            except Exception as e:
                print(f"DALL-E Error: {e}")
                pass
        
        # Option B: Pollinations.ai (Fallback / Free)
        if not image_url:
            encoded_prompt = urllib.parse.quote(image_prompt)
            seed = random.randint(0, 9999)
            image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=512&seed={seed}&nologo=true"

        return jsonify({
            "response": response.text,
            "image_url": image_url
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/vision-board', methods=['POST'])
def vision_board():
    if not OPENAI_API_KEY:
        # Fallback to Pollinations if no OpenAI key
        # But for 'Vision Board' specifically, let's try to be smart.
        pass

    data = request.json
    goals = data.get('goals') or []
    
    # Create a rich prompt for a collage
    collage_prompt = (
        f"A high-resolution, photorealistic aesthetic vision board collage pinned on a corkboard. "
        f"Featuring photos representing: {', '.join(goals)}. "
        "Style: Dreamy, Pinterest aesthetic, soft lighting, polaroid style photos, inspiring text snippets."
    )
    
    image_url = ""
    
    # Try DALL-E 3 first
    if OPENAI_API_KEY and OpenAI:
        try:
            client = OpenAI(api_key=OPENAI_API_KEY)
            dalle_response = client.images.generate(
                model="dall-e-3",
                prompt=collage_prompt,
                size="1024x1024",
                quality="hd",
                n=1,
            )
            image_url = dalle_response.data[0].url
        except Exception as e:
            print(f"DALL-E Error: {e}")
            pass

    # Try Replicate (Flux) Second
    if not image_url and REPLICATE_API_TOKEN:
        try:
            output = replicate.run(
                "black-forest-labs/flux-schnell",
                input={
                    "prompt": collage_prompt,
                    "aspect_ratio": "1:1"
                }
            )
            image_url = output[0]
        except Exception as e:
            print(f"Replicate Error: {e}")
            pass

    # Fallback to Pollinations
    if not image_url:
        encoded_prompt = urllib.parse.quote(collage_prompt)
        seed = random.randint(0, 9999)
        image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=1024&seed={seed}&nologo=true"

    return jsonify({"image_url": image_url})

@app.route('/api/visualize-upload', methods=['POST'])
def visualize_upload():
    if not REPLICATE_API_TOKEN:
        return jsonify({"error": "Replicate API Token not configured"}), 500

    if 'image' not in request.files:
        return jsonify({"error": "No image file provided"}), 400
        
    file = request.files['image']
    prompt = request.form.get('prompt') or "A futuristic cyberpunk version of this person, high quality, 8k"

    try:
        # 1. Instruct-Pix2Pix (Good for edits) or Flux (Good for style transfer)
        # Using Instruct-Pix2Pix for clear instructions
        output = replicate.run(
            "timothybrooks/instruct-pix2pix:30c1d0b916a6f8efce20493f5d61ee27491ab2a60437c13c588468b9810ec23f",
            input={
                "image": file,
                "prompt": prompt,
                "image_guidance_scale": 1.5
            }
        )
        # Output is a list of URLs
        return jsonify({"image_url": output[0]})
        
    except Exception as e:
        print(f"Upload Visualization Error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/suno-music', methods=['POST'])
def suno_music():
    if not SUNO_API_KEY:
        return jsonify({"error": "Suno API Key not configured"}), 500
        
    data = request.json
    prompt = data.get('prompt') or "A calm, inspiring song about success"
    is_instrumental = data.get('is_instrumental', False)
    
    url = "https://api.sunoapi.org/api/v1/gateway/generate/music"
    headers = {
        "Authorization": f"Bearer {SUNO_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "prompt": prompt,
        "tags": "pop, inspiring, cinematic" if not is_instrumental else "lo-fi, ambient, study",
        "mv": "model_v5", # Using V5 as per docs
        "title": "NeuroManifest Anthem",
        "make_instrumental": is_instrumental
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload)
        if response.status_code == 200:
            return jsonify(response.json())
        else:
            return jsonify({"error": f"Suno API Error: {response.text}"}), response.status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/generate-anthem', methods=['POST'])
def generate_anthem():
    if not REPLICATE_API_TOKEN:
        return jsonify({"error": "Replicate API Token not configured"}), 500
        
    data = request.json
    emotion = data.get('emotion') or "inspiring"
    
    try:
        # MusicGen by Meta via Replicate
        # Model: meta/musicgen
        output = replicate.run(
            "meta/musicgen:b05b1dff1d8c6dc63d14b0cdb42135378dcb87f6373b0d3d341ede46e59e2b38",
            input={
                "prompt": f"A lo-fi synthwave track that feels {emotion}, cinematic, deep focus, study music",
                "model_version": "stereo-large",
                "output_format": "mp3",
                "duration": 30
            }
        )
        # Replicate returns a URL
        return jsonify({"music_url": output})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/animate-vision', methods=['POST'])
def animate_vision():
    if not REPLICATE_API_TOKEN:
        return jsonify({"error": "Replicate API Token not configured"}), 500
        
    data = request.json
    image_url = data.get('image_url')
    
    try:
        # Stable Video Diffusion via Replicate
        output = replicate.run(
            "stability-ai/stable-video-diffusion:39ed52f2a78e934b3ba6e2a89f5b1c712de7dfea535525255b1aa35c5565e08b",
            input={
                "input_image": image_url,
                "video_length": "14_frames_with_svd",
                "sizing_strategy": "maintain_aspect_ratio",
                "frames_per_second": 6
            }
        )
        return jsonify({"video_url": output})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/imposter-shield', methods=['POST'])
def imposter_shield():
    if not model:
        return jsonify({"error": "AI not configured"}), 500
    
    data = request.json
    text = data.get('text')
    language = data.get('language', 'en')
    
    try:
        lang_instruction = "Output the rewritten text in Chinese (Simplified)." if language == 'zh' else "Output ONLY the rewritten text."
        
        prompt = (
            f"Original text: '{text}'\n"
            "This text uses weak, apologetic, or 'imposter syndrome' language (e.g., 'Just wondering', 'Sorry if I'm wrong').\n"
            "Rewrite it to be confident, professional, and authoritative, like a CEO (e.g., Sheryl Sandberg or Lisa Su).\n"
            "Maintain the core message but shift the power dynamic.\n"
            f"{lang_instruction}"
        )
        response = model.generate_content(prompt)
        return jsonify({"rewritten": response.text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/board-of-directors', methods=['POST'])
def board_of_directors():
    if not model:
        return jsonify({"error": "AI not configured"}), 500
        
    data = request.json
    problem = data.get('problem')
    language = data.get('language', 'en')
    
    try:
        lang_instruction = "Output in JSON format with values in Chinese." if language == 'zh' else "Output in JSON format."
        
        prompt = (
            f"The user has a problem: '{problem}'.\n"
            "Act as their 'Personal AI Board of Directors'. Provide specific, 1-sentence advice from each of these 3 personas:\n"
            "1. Lisa Su (AMD CEO): Focus on technical execution, resilience, and breaking barriers.\n"
            "2. Brené Brown (Psychologist): Focus on vulnerability, courage, and overcoming shame.\n"
            "3. Steve Jobs (Visionary): Focus on design, simplicity, and ignoring the status quo.\n"
            f"{lang_instruction}: {{ 'lisa': '...', 'brene': '...', 'steve': '...' }}"
        )
        response = model.generate_content(prompt)
        # Clean response to ensure valid JSON
        import json
        text = response.text.replace('```json', '').replace('```', '').strip()
        advice = json.loads(text)
        return jsonify(advice)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Collective Resonance Mock Data (Since we don't have a real vector DB yet)
@app.route('/api/collective-resonance', methods=['GET'])
def collective_resonance():
    import random
    # Simulated connections
    connections = [
        {"city": "London", "action": "just finished her resume", "feeling": "anxious but hopeful"},
        {"city": "New York", "action": "is meditating", "feeling": "overwhelmed"},
        {"city": "Singapore", "action": "is preparing for an interview", "feeling": "nervous"},
        {"city": "Berlin", "action": "is taking a walk", "feeling": "stuck"}
    ]
    match = random.choice(connections)
    return jsonify({
        "match": match, 
        "message": f"Someone in {match['city']} feels exactly like you. She {match['action']} right now. You are resonating."
    })

@app.route('/api/future-letter', methods=['POST'])
def future_letter():
    if not model:
        return jsonify({"error": "AI not configured"}), 500
        
    data = request.json
    language = data.get('language', 'en')
    
    try:
        lang_instruction = "Output the letter in Chinese (Simplified)." if language == 'zh' else ""
        
        # Prompt for Future Self Letter
        prompt = (
            "You are the user's 'Future Self' from 5 years in the future. "
            "The user is currently participating in a hackathon or working on a big project and feels stressed. "
            "In your timeline, you have already achieved massive success, happiness, and inner peace. "
            "Write a short, heartwarming letter (max 150 words) to your 'past self' (the user). "
            "Tell them that the stress they feel right now was worth it. "
            "Mention one specific (imaginary) massive success you have achieved (e.g., 'The startup we built is thriving' or 'We finally mastered AI'). "
            "Tone: Loving, nostalgic, and incredibly confident. "
            f"{lang_instruction} "
            "Output in Markdown."
        )
        response = model.generate_content(prompt)
        return jsonify({"letter": response.text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/fear-setting', methods=['POST'])
def fear_setting():
    if not model:
        return jsonify({"error": "AI not configured"}), 500
        
    data = request.json
    fear = data.get('fear')
    language = data.get('language', 'en')
    
    if not fear:
        return jsonify({"error": "No fear provided"}), 400
        
    try:
        lang_instruction = "Output the response in Chinese (Simplified)." if language == 'zh' else ""
        
        # Prompt for Stoic Fear Setting
        prompt = (
            f"The user has a fear: '{fear}'. "
            "Use Stoicism and CBT (Cognitive Behavioral Therapy) to dismantle this fear. "
            f"{lang_instruction} "
            "Provide a response in exactly 3 Markdown sections: "
            "1. **Worst-Case Definition**: Concretely describe the absolute worst thing that could happen (and why it's survivable). "
            "2. **Survival Analysis**: A short, punchy reality check (e.g., 'Will this kill you? No.'). "
            "3. **Action Reversal**: One small 10-minute action the user can take RIGHT NOW to prevent this. "
        )
        response = model.generate_content(prompt)
        return jsonify({"analysis": response.text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/soothe', methods=['POST'])
def soothe():
    if not model:
        return jsonify({"error": "AI service not configured"}), 500

    data = request.json
    user_input = data.get('message') or data.get('emotion')
    language = data.get('language', 'en')
    
    if not user_input:
        return jsonify({"error": "No input provided"}), 400

    try:
        # Step 1: Gemini Chat Persona - Enhanced Neuro-Coach
        lang_instruction = "Reply in Chinese (Simplified)." if language == 'zh' else "Reply in English."
        
        prompt = (
            f"User Input: '{user_input}'. "
            "You are 'Neuro-Coach', an advanced AI designed to help users regulate their nervous system. "
            "You blend empathy with hard neuroscience and CBT (Cognitive Behavioral Therapy). "
            "1. **Validate**: Briefly validate their feeling (amygdala soothing). "
            "2. **Reframe**: Offer a specific neuroscience-based reframe or a 'cognitive shift'. "
            "3. **Micro-Action**: Suggest ONE tiny, physical action they can do right now (e.g., 'box breathing', 'look at distance', 'unclench jaw'). "
            "Tone: Calm, scientific yet warm, professional. "
            f"{lang_instruction} "
            "Format: Use **Markdown** for bolding key concepts. Keep it under 100 words."
            "Separate the text to be spoken with '|||' if you want to add non-spoken context (optional)."
        )
        
        gemini_response = model.generate_content(prompt)
        full_text = gemini_response.text
        
        # Heuristic to separate text for speech
        if "|||" in full_text:
            parts = full_text.split("|||")
            speech_text = parts[0].strip() if len(parts) > 1 else full_text
            display_text = full_text.replace("|||", "\n\n")
        else:
            speech_text = full_text
            display_text = full_text
            
        # Clean markdown from speech text for better audio
        speech_text_clean = speech_text.replace("*", "").replace("#", "")

        # Step 2: ElevenLabs Audio (Optional)
        audio_base64 = None
        if ELEVENLABS_API_KEY and eleven_client:
            try:
                audio_generator = eleven_client.text_to_speech.convert(
                    text=speech_text_clean,
                    voice_id="21m00Tcm4TlvDq8ikWAM", # Rachel
                    model_id="eleven_flash_v2_5"
                )
                audio_bytes = b"".join(audio_generator)
                audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
            except Exception as e:
                print(f"ElevenLabs Error: {e}")
                # Don't fail the whole request if audio fails
                pass

        return jsonify({
            "text": display_text,
            "audio_base64": audio_base64
        })

    except Exception as e:
        print(f"Error in soothe route: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
