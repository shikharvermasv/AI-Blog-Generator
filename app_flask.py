import os
import json
from flask import Flask, render_template_string, request, jsonify
from groq import Groq
from openai import OpenAI
from dotenv import load_dotenv

# Load API keys
load_dotenv(override=True)

groq_api_key = os.getenv("GROQ_API_KEY")
gemini_api_key = os.getenv("GEMINI_API_KEY")

groq = Groq(api_key=groq_api_key)
gemini = OpenAI(
    api_key=gemini_api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

app = Flask(__name__)

def generate_blogs(user_prompt):
    try:
        # Step 1: Topic Suggestion
        if not user_prompt.strip():
            user_prompt = "Give me a topic to generate a blog post on for my website named Blogger Labs which explores advancements in AI and machine learning."

        query = [{"role": "user", "content": user_prompt}]
        
        # Generate topic with Groq
        response = groq.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=query
        )
        topic = response.choices[0].message.content

        # Step 2: Blog Generation
        responses, models = [], []

        # Groq Blog
        groq_resp = groq.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": f"Write a blog on: {topic}"}]
        )
        blog_groq = groq_resp.choices[0].message.content
        responses.append(blog_groq)
        models.append("Groq - LLaMA 3.3 70B")

        # Gemini Blog
        gemini_resp = gemini.chat.completions.create(
            model="gemini-2.5-flash",
            messages=[{"role": "user", "content": f"Write a blog on: {topic}"}]
        )
        blog_gemini = gemini_resp.choices[0].message.content
        responses.append(blog_gemini)
        models.append("Gemini 2.5 Flash")

        # Step 3: Judge
        together = ""
        for idx, (resp, model) in enumerate(zip(responses, models)):
            together += f"Model {idx+1}: {model}\nBlog Response: {resp}\n\n"

        judge_prompt = f"""
        You are judging a competition between {len(models)} models.
        Each model has been given this question:

        {query}

        Your job is to evaluate each response for clarity and strength of blog that has the most pinpoint information and engaging factor for the reader, and rank them in order of best to worst.
        Respond with JSON only:
        {{"results": ["best competitor number", "second best competitor number"]}}

        Here are the responses from each competitor:

        {together}
        """

        judge_message = [{"role": "user", "content": judge_prompt}]

        judge_resp = gemini.chat.completions.create(
            model="gemini-2.5-flash",
            messages=judge_message
        )
        results = judge_resp.choices[0].message.content
        
        # Clean up the JSON response
        results = results.strip()
        if results.startswith("```json"):
            results = results[7:]
        if results.endswith("```"):
            results = results[:-3]
        results = results.strip()
        
        results_dict = json.loads(results)
        ranks = results_dict["results"]

        # Final Winner
        winner_idx = int(ranks[0]) - 1
        final_blog = responses[winner_idx]
        winner_model = models[winner_idx]

        return {
            "topic": topic,
            "blog_groq": blog_groq,
            "blog_gemini": blog_gemini,
            "winner": f"🏆 Winner: {winner_model}",
            "final_blog": final_blog
        }
        
    except Exception as e:
        error_msg = f"Error: {str(e)}"
        return {
            "topic": error_msg,
            "blog_groq": error_msg,
            "blog_gemini": error_msg,
            "winner": "Error occurred",
            "final_blog": error_msg
        }

# HTML Template
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>AI Blog Generator & Judge</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 1200px; margin: 0 auto; padding: 20px; }
        .container { background: #f5f5f5; padding: 20px; border-radius: 10px; margin: 10px 0; }
        .input-group { margin: 20px 0; }
        input[type="text"] { width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 5px; }
        button { background: #007bff; color: white; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; }
        button:hover { background: #0056b3; }
        .result { background: white; padding: 15px; margin: 10px 0; border-radius: 5px; border-left: 4px solid #007bff; }
        .winner { border-left-color: #28a745; background: #f8f9fa; }
        h1 { color: #333; text-align: center; }
        h2 { color: #666; }
        .loading { text-align: center; color: #666; }
    </style>
</head>
<body>
    <h1>📝 AI Blog Generator & Judge (Groq + Gemini)</h1>
    
    <div class="container">
        <div class="input-group">
            <label for="prompt">Enter a blog idea or leave blank for auto-topic:</label>
            <input type="text" id="prompt" placeholder="e.g., 'Write about AI in healthcare'">
        </div>
        <button onclick="generateBlogs()">Generate Blogs</button>
    </div>

    <div id="results" style="display: none;">
        <div class="container">
            <h2>Suggested Topic</h2>
            <div class="result" id="topic"></div>
        </div>

        <div class="container">
            <h2>Groq Blog</h2>
            <div class="result" id="blog1"></div>
        </div>

        <div class="container">
            <h2>Gemini Blog</h2>
            <div class="result" id="blog2"></div>
        </div>

        <div class="container">
            <h2>Judge Decision</h2>
            <div class="result" id="judge"></div>
        </div>

        <div class="container">
            <h2>Winning Blog</h2>
            <div class="result winner" id="winner"></div>
        </div>
    </div>

    <script>
        async function generateBlogs() {
            const prompt = document.getElementById('prompt').value;
            const resultsDiv = document.getElementById('results');
            
            // Show loading
            resultsDiv.style.display = 'block';
            resultsDiv.innerHTML = '<div class="loading">Generating blogs... This may take a moment.</div>';
            
            try {
                const response = await fetch('/generate', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ prompt: prompt })
                });
                
                const data = await response.json();
                
                // Display results
                resultsDiv.innerHTML = `
                    <div class="container">
                        <h2>Suggested Topic</h2>
                        <div class="result">${data.topic}</div>
                    </div>
                    <div class="container">
                        <h2>Groq Blog</h2>
                        <div class="result">${data.blog_groq}</div>
                    </div>
                    <div class="container">
                        <h2>Gemini Blog</h2>
                        <div class="result">${data.blog_gemini}</div>
                    </div>
                    <div class="container">
                        <h2>Judge Decision</h2>
                        <div class="result">${data.winner}</div>
                    </div>
                    <div class="container">
                        <h2>Winning Blog</h2>
                        <div class="result winner">${data.final_blog}</div>
                    </div>
                `;
            } catch (error) {
                resultsDiv.innerHTML = `<div class="result">Error: ${error.message}</div>`;
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/generate', methods=['POST'])
def generate():
    data = request.get_json()
    prompt = data.get('prompt', '')
    result = generate_blogs(prompt)
    return jsonify(result)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=7860, debug=True)
