import os
import html
import gradio as gr

from preprocess import clean_text
from matcher import get_match_score
from keyword_extractor import extract_keywords
from resume_parser import extract_resume_text


MAX_FILE_SIZE_MB = 5


SAMPLE_RESUME = """
I am a Computer Science student with knowledge of Python, Machine Learning, SQL, Flask, Data Analysis, Git, HTML, CSS, and JavaScript.
I have built projects using Python and Flask. I also have basic experience with data preprocessing and model training.
"""

SAMPLE_JD = """
We are looking for a Python Developer with skills in Machine Learning, SQL, Flask, REST API, Docker, AWS, Git, and Data Analysis.
The candidate should have experience in building web applications and working with backend development.
"""


def get_theme_css(theme_mode):
    if theme_mode == "Dark":
        return """
        <style>
            body, .gradio-container {
                background-color: #0f172a !important;
                color: #f8fafc !important;
            }

            .gradio-container {
                font-family: Arial, sans-serif !important;
            }

            textarea, input {
                background-color: #111827 !important;
                color: #f8fafc !important;
                border: 1px solid #64748b !important;
            }

            textarea::placeholder, input::placeholder {
                color: #cbd5e1 !important;
            }

            label, span, p, h1, h2, h3, h4, div {
                color: #f8fafc !important;
            }

            button {
                background-color: #2563eb !important;
                color: #ffffff !important;
                border: 1px solid #60a5fa !important;
                border-radius: 10px !important;
                font-weight: 600 !important;
            }

            button span {
                color: #ffffff !important;
            }

            button:hover {
                background-color: #1d4ed8 !important;
            }

            .file-preview, .file-preview *, .file-preview a, .file-preview span {
                background-color: #111827 !important;
                color: #93c5fd !important;
                border-color: #64748b !important;
            }

            a {
                color: #93c5fd !important;
            }

            .section-card {
                background: #1e293b !important;
                border: 1px solid #475569 !important;
                border-radius: 16px !important;
                padding: 18px !important;
                margin-bottom: 18px !important;
            }

            .hero-card {
                background: linear-gradient(135deg, #1e293b, #0f172a) !important;
                border: 1px solid #475569 !important;
                border-radius: 18px !important;
                padding: 24px !important;
                margin-bottom: 18px !important;
            }
        </style>
        """

    return """
    <style>
        body, .gradio-container {
            background-color: #f8fafc !important;
            color: #111827 !important;
        }

        .gradio-container {
            font-family: Arial, sans-serif !important;
        }

        textarea, input {
            background-color: #ffffff !important;
            color: #111827 !important;
            border: 1px solid #d1d5db !important;
        }

        textarea::placeholder, input::placeholder {
            color: #6b7280 !important;
        }

        label, span, p, h1, h2, h3, h4, div {
            color: #111827 !important;
        }

        button {
            background-color: #2563eb !important;
            color: #ffffff !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
        }

        button span {
            color: #ffffff !important;
        }

        button:hover {
            background-color: #1d4ed8 !important;
        }

        .section-card {
            background: #ffffff !important;
            border: 1px solid #e5e7eb !important;
            border-radius: 16px !important;
            padding: 18px !important;
            margin-bottom: 18px !important;
            box-shadow: 0 8px 20px rgba(15, 23, 42, 0.06) !important;
        }

        .hero-card {
            background: linear-gradient(135deg, #eff6ff, #ffffff) !important;
            border: 1px solid #dbeafe !important;
            border-radius: 18px !important;
            padding: 24px !important;
            margin-bottom: 18px !important;
            box-shadow: 0 8px 20px rgba(15, 23, 42, 0.06) !important;
        }

        .file-preview, .file-preview *, .file-preview a, .file-preview span {
            color: #2563eb !important;
        }
    </style>
    """


CUSTOM_CSS = """
.result-container {
    border-radius: 18px;
    padding: 22px;
    border: 1px solid #e5e7eb;
    background: #ffffff;
    box-shadow: 0 8px 24px rgba(15, 23, 42, 0.08);
}

#theme-toggle {
    width: 42px !important;
    min-width: 42px !important;
    max-width: 42px !important;
    height: 42px !important;
    min-height: 42px !important;
    border-radius: 50% !important;
    padding: 0 !important;
    font-size: 18px !important;
    font-weight: 700 !important;
    position: absolute !important;
    top: 18px !important;
    right: 24px !important;
    z-index: 10 !important;
    box-shadow: 0 5px 12px rgba(37, 99, 235, 0.30) !important;
}

.result-grid {
    display: grid;
    grid-template-columns: 220px 1fr;
    gap: 18px;
    align-items: stretch;
}

.score-card {
    border-radius: 18px;
    padding: 22px;
    text-align: center;
    color: white;
}

.score-number {
    font-size: 42px;
    font-weight: 800;
    margin-bottom: 8px;
}

.score-label {
    font-size: 14px;
    font-weight: 600;
    opacity: 0.95;
}

.verdict-card {
    border-radius: 18px;
    padding: 22px;
    background: #f8fafc;
    border: 1px solid #e5e7eb;
}

.verdict-title {
    font-size: 22px;
    font-weight: 800;
    margin-bottom: 8px;
    color: #111827;
}

.verdict-text {
    font-size: 15px;
    color: #374151;
    line-height: 1.6;
}

.score-red {
    background: linear-gradient(135deg, #ef4444, #991b1b);
}

.score-yellow {
    background: linear-gradient(135deg, #f59e0b, #b45309);
}

.score-green {
    background: linear-gradient(135deg, #22c55e, #15803d);
}

.chips-box {
    border-radius: 18px;
    padding: 18px;
    margin-top: 14px;
    background: #ffffff;
    border: 1px solid #e5e7eb;
}

.chips-title {
    font-weight: 800;
    font-size: 18px;
    margin-bottom: 12px;
    color: #111827;
}

.chip {
    display: inline-block;
    padding: 8px 12px;
    border-radius: 999px;
    margin: 5px;
    font-weight: 600;
    font-size: 14px;
}

.chip-green {
    background: #dcfce7;
    color: #166534;
    border: 1px solid #86efac;
}

.chip-orange {
    background: #ffedd5;
    color: #9a3412;
    border: 1px solid #fdba74;
}

.empty-result {
    border: 2px dashed #cbd5e1;
    border-radius: 18px;
    padding: 28px;
    text-align: center;
    color: #64748b;
    background: #f8fafc;
}

@media screen and (max-width: 768px) {
    .result-grid {
        grid-template-columns: 1fr;
    }
}
"""


def apply_theme(theme_mode):
    return get_theme_css(theme_mode)

def toggle_theme(current_theme):
    if current_theme == "Light":
        new_theme = "Dark"
        button_text = "☀️"
    else:
        new_theme = "Light"
        button_text = "🌙"

    return new_theme, get_theme_css(new_theme), gr.update(value=button_text)

def chip_html(items, chip_class):
    if not items:
        return "<p>No items found.</p>"

    chips = ""
    for item in items:
        safe_item = html.escape(item)
        chips += f"<span class='chip {chip_class}'>{safe_item}</span>"

    return chips


def build_result_html(match_score, suggestion, matched_keywords, missing_keywords):
    if match_score < 40:
        score_class = "score-red"
        verdict_title = "Low Match"
    elif match_score < 70:
        score_class = "score-yellow"
        verdict_title = "Moderate Match"
    else:
        score_class = "score-green"
        verdict_title = "Good Match"

    missing_preview = ", ".join(missing_keywords[:5]) if missing_keywords else "No major missing skills"

    return f"""
    <div class="result-container">
        <div class="result-grid">
            <div class="score-card {score_class}">
                <div class="score-number">{match_score}%</div>
                <div class="score-label">Resume Match Score</div>
            </div>

            <div class="verdict-card">
                <div class="verdict-title">{verdict_title}</div>
                <div class="verdict-text">
                    {html.escape(suggestion)}
                    <br><br>
                    <b>Quick tip:</b> Consider adding or improving these skills:
                    {html.escape(missing_preview)}
                </div>
            </div>
        </div>

        <div class="chips-box">
            <div class="chips-title">Matched Keywords</div>
            {chip_html(matched_keywords, "chip-green")}
        </div>

        <div class="chips-box">
            <div class="chips-title">Missing Keywords</div>
            {chip_html(missing_keywords, "chip-orange")}
        </div>
    </div>
    """


def empty_result_html():
    return """
    <div class="empty-result">
        Upload or paste your resume, add a job description, and click <b>Analyze Resume</b>.
        Your match score and keyword gap will appear here.
    </div>
    """


def validate_file(resume_file):
    if resume_file is None:
        return True, ""

    file_path = str(resume_file)
    allowed_extensions = [".pdf", ".docx", ".txt"]

    if not any(file_path.lower().endswith(ext) for ext in allowed_extensions):
        return False, "Only PDF, DOCX, or TXT files are supported."

    file_size_mb = os.path.getsize(file_path) / (1024 * 1024)

    if file_size_mb > MAX_FILE_SIZE_MB:
        return False, "File size should be less than 5MB."

    return True, ""


def analyze_resume(resume_file, resume_text, jd_text, progress=gr.Progress()):
    progress(0.1, desc="Checking inputs...")

    is_valid, message = validate_file(resume_file)
    if not is_valid:
        return f"<div class='empty-result'>{message}</div>"

    uploaded_resume_text = ""

    if resume_file is not None:
        progress(0.3, desc="Reading resume file...")
        uploaded_resume_text = extract_resume_text(resume_file)

    if uploaded_resume_text.strip():
        final_resume_text = uploaded_resume_text
    else:
        final_resume_text = resume_text

    if not final_resume_text.strip():
        return "<div class='empty-result'>Please upload a resume file or paste resume text.</div>"

    if not jd_text.strip():
        return "<div class='empty-result'>Please enter a job description.</div>"

    progress(0.5, desc="Cleaning text...")

    cleaned_resume = clean_text(final_resume_text)
    cleaned_jd = clean_text(jd_text)

    progress(0.7, desc="Calculating match score...")

    match_score = get_match_score(cleaned_resume, cleaned_jd)
    keywords = extract_keywords(cleaned_resume, cleaned_jd)

    matched_keywords = keywords["matched_keywords"]
    missing_keywords = keywords["missing_keywords"]

    if match_score >= 70:
        suggestion = "Your resume matches the job description well."
    elif match_score >= 40:
        suggestion = "Your resume has a moderate match. Add more missing skills and project keywords from the job description."
    else:
        suggestion = "Your resume has a low match. Add relevant skills, tools, and project experience based on the job description."

    progress(1.0, desc="Done")

    return build_result_html(
        match_score,
        suggestion,
        matched_keywords,
        missing_keywords
    )


def load_sample():
    return SAMPLE_RESUME.strip(), SAMPLE_JD.strip()


def clear_all():
    return None, "", "", empty_result_html()


with gr.Blocks(
    title="Resume Matcher",
    css=CUSTOM_CSS,
    theme=gr.themes.Soft(primary_hue="blue")
) as demo:
    theme_css = gr.HTML(value=get_theme_css("Light"))

    with gr.Row():
     with gr.Column(scale=4):
        gr.HTML(
            """
            <div class="hero-card">
                <h1>📄 Resume Matcher</h1>
                <p>
                    Compare your resume with a job description and instantly find your match score,
                    matched skills, and missing skills.
                </p>
            </div>
            """
        )

    with gr.Column(scale=1):
        theme_state = gr.State("Light")
        theme_button = gr.Button("🌙", elem_id="theme-toggle")

    theme_button.click(
    fn=toggle_theme,
    inputs=theme_state,
    outputs=[theme_state, theme_css, theme_button]
    )
    gr.HTML("<div class='section-card'><h2>1. Add Resume and Job Description</h2></div>")

    resume_file = gr.File(
        label="Upload Resume File",
        file_types=[".pdf", ".docx", ".txt"],
        type="filepath"
    )

    with gr.Row():
        resume_input = gr.Textbox(
            label="Paste Resume Text",
            lines=10,
            placeholder="Paste resume text here if you do not upload a file..."
        )

        jd_input = gr.Textbox(
            label="Paste Job Description",
            lines=10,
            placeholder="Paste job description here..."
        )

    with gr.Row():
        sample_button = gr.Button("Try Sample")
        analyze_button = gr.Button("Analyze Resume", variant="primary")
        clear_button = gr.Button("Clear / Reset")

    gr.HTML("<div class='section-card'><h2>2. Results</h2></div>")

    result_output = gr.HTML(value=empty_result_html())

    analyze_button.click(
        fn=analyze_resume,
        inputs=[resume_file, resume_input, jd_input],
        outputs=result_output
    )

    sample_button.click(
        fn=load_sample,
        inputs=[],
        outputs=[resume_input, jd_input]
    )

    clear_button.click(
        fn=clear_all,
        inputs=[],
        outputs=[resume_file, resume_input, jd_input, result_output]
    )


demo.launch()