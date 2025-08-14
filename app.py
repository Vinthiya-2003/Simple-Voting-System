# app.py
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.sql import func

app = Flask(__name__)
app.secret_key = "secret"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///voting.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# Models
class Candidate(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    party = db.Column(db.String(100), nullable=False)

class Vote(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    voter_name = db.Column(db.String(100), unique=True, nullable=False)
    candidate_id = db.Column(db.Integer, db.ForeignKey("candidate.id"), nullable=False)
    candidate = db.relationship("Candidate", backref="votes")

# Routes
@app.route("/")
def index():
    candidates = Candidate.query.all()
    return render_template("index.html", candidates=candidates)

@app.route("/vote", methods=["POST"])
def vote():
    voter_name = request.form["voter_name"].strip()
    candidate_id = request.form["candidate_id"]

    if Vote.query.filter_by(voter_name=voter_name).first():
        flash("You have already voted!", "danger")
    else:
        new_vote = Vote(voter_name=voter_name, candidate_id=candidate_id)
        db.session.add(new_vote)
        db.session.commit()
        flash("Vote cast successfully!", "success")

    return redirect(url_for("index"))

@app.route("/results")
def results():
    results = (
        db.session.query(
            Candidate.name, Candidate.party, func.count(Vote.id).label("vote_count")
        )
        .outerjoin(Vote)
        .group_by(Candidate.id)
        .all()
    )
    return render_template("results.html", results=results)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        # Add candidates if not present
        if Candidate.query.count() == 0:
            db.session.add_all([
                Candidate(name="Alice", party="Party A"),
                Candidate(name="Bob", party="Party B"),
                Candidate(name="Charlie", party="Party C"),
            ])
            db.session.commit()
    app.run(debug=True)
