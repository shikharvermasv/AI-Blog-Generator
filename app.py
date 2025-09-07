import os
import json
import gradio as gr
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

        return topic, blog_groq, blog_gemini, f"🏆 Winner: {winner_model}", final_blog
        
    except Exception as e:
        error_msg = f"Error: {str(e)}"
        return error_msg, error_msg, error_msg, "Error occurred", error_msg

# Gradio Interface
with gr.Blocks() as demo:
    gr.Markdown("# 📝 AI Blog Generator & Judge (Groq + Gemini)")
    user_input = gr.Textbox(label="Enter a blog idea or leave blank for auto-topic")
    generate_btn = gr.Button("Generate Blogs")

    topic_out = gr.Textbox(label="Suggested Topic")
    blog1_out = gr.Textbox(label="Groq Blog")
    blog2_out = gr.Textbox(label="Gemini Blog")
    judge_out = gr.Textbox(label="Judge Decision")
    winner_out = gr.Textbox(label="Winning Blog")

    generate_btn.click(
        generate_blogs,
        inputs=[user_input],
        outputs=[topic_out, blog1_out, blog2_out, judge_out, winner_out]
    )

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)