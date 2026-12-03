import os

from flask import (
    Flask,
    render_template,
    request,
    jsonify
)

from rag_engine import rag_engine


app = Flask(__name__)

UPLOAD_FOLDER = "uploads"

ALLOWED_EXTENSIONS = {"pdf"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):

    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in ALLOWED_EXTENSIONS
    )


@app.route("/")
def index():

    return render_template(
        "index.html",
        documents=rag_engine.documents
    )


@app.route("/upload", methods=["POST"])
def upload():

    if "file" not in request.files:

        return jsonify({
            "success": False,
            "message": "No file uploaded."
        }), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({
            "success": False,
            "message": "Please select a PDF file."
        }), 400

    if not allowed_file(file.filename):

        return jsonify({
            "success": False,
            "message": "Only PDF files are supported."
        }), 400

    filepath = os.path.join(
        app.config["UPLOAD_FOLDER"],
        file.filename
    )

    file.save(filepath)

    try:

        result = rag_engine.add_document(filepath)

        return jsonify({
            "success": True,
            "message": "Document successfully indexed.",
            "document": result
        })

    except Exception as error:

        return jsonify({
            "success": False,
            "message": f"Could not process document: {error}"
        }), 500


@app.route("/ask", methods=["POST"])
def ask():

    data = request.get_json()

    question = data.get("question", "").strip()

    if not question:

        return jsonify({
            "success": False,
            "message": "Please enter a question."
        }), 400

    contexts = rag_engine.search(
        question,
        top_k=4
    )

    answer = rag_engine.generate_answer(
        question,
        contexts
    )

    sources = []

    for context in contexts:

        sources.append({
            "filename": context["filename"],
            "page": context["page"],
            "score": context["score"]
        })

    return jsonify({
        "success": True,
        "answer": answer,
        "sources": sources
    })


@app.route("/documents")
def documents():

    return jsonify({
        "documents": rag_engine.documents
    })


if __name__ == "__main__":

    app.run(
        debug=True,
        port=5000
    )